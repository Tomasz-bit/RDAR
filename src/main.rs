use axum::{
    extract::{
        ws::{Message, WebSocket, WebSocketUpgrade},
        State,
    },
    response::Html,
    routing::get,
    Router,
};
use futures::{sink::SinkExt, stream::StreamExt};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashMap,
    net::SocketAddr,
    sync::{Arc, Mutex},
};
use tokio::sync::broadcast;

const INDEX_HTML: &str = include_str!("../static/index.html");

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(tag = "type")]
enum ClientEvent {
    #[serde(rename = "chat")]
    Chat {
        user: String,
        text: String,
        zone: Option<String>,
    },
    #[serde(rename = "zone_update")]
    ZoneUpdate {
        user: String,
        zone: String,
        lat: f64,
        lng: f64,
    },
}

struct AppState {
    tx: broadcast::Sender<String>,
    zones: Mutex<HashMap<String, serde_json::Value>>,
}

#[tokio::main]
async fn main() {
    let (tx, _rx) = broadcast::channel(100);
    let state = Arc::new(AppState {
        tx,
        zones: Mutex::new(HashMap::new()),
    });

    let app = Router::new()
        .route("/", get(serve_index))
        .route("/ws", get(ws_handler))
        .with_state(state);

    let addr = SocketAddr::from(([0, 0, 0, 0], std::env::var("PORT").ok().and_then(|p| p.parse().ok()).unwrap_or(3000)));
    println!("=========================================");
    println!("  RADAR CHAT v0.1 activo en http://{}", addr);
    println!("  Cierra esta ventana para salir.");
    println!("=========================================");

    let _ = open::that(format!("http://{}", addr));

    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}

async fn serve_index() -> Html<&'static str> {
    Html(INDEX_HTML)
}

async fn ws_handler(
    ws: WebSocketUpgrade,
    State(state): State<Arc<AppState>>,
) -> impl axum::response::IntoResponse {
    ws.on_upgrade(|socket| handle_socket(socket, state))
}

async fn handle_socket(socket: WebSocket, state: Arc<AppState>) {
    let (mut sender, mut receiver) = socket.split();
    let mut rx = state.tx.subscribe();

    let initial_zones: Vec<serde_json::Value> = {
        let map = state.zones.lock().unwrap();
        map.values().cloned().collect()
    };
    for z in initial_zones {
        if let Ok(json) = serde_json::to_string(&z) {
            let _ = sender.send(Message::Text(json)).await;
        }
    }

    let mut send_task = tokio::spawn(async move {
        while let Ok(msg) = rx.recv().await {
            if sender.send(Message::Text(msg)).await.is_err() {
                break;
            }
        }
    });

    let tx = state.tx.clone();
    let state_clone = state.clone();
    let mut recv_task = tokio::spawn(async move {
        while let Some(Ok(Message::Text(text))) = receiver.next().await {
            if let Ok(event) = serde_json::from_str::<ClientEvent>(&text) {
                match event {
                    ClientEvent::ZoneUpdate { ref user, .. } => {
                        let val: serde_json::Value = serde_json::from_str(&text).unwrap();
                        state_clone.zones.lock().unwrap().insert(user.clone(), val);
                        let _ = tx.send(text);
                    }
                    ClientEvent::Chat { .. } => {
                        let _ = tx.send(text);
                    }
                }
            }
        }
    });

    tokio::select! {
        _ = (&mut send_task) => recv_task.abort(),
        _ = (&mut recv_task) => send_task.abort(),
    };
}


