use axum::{
    extract::{
        ws::{Message, WebSocket, WebSocketUpgrade},
        State,
    },
    http::StatusCode,
    response::{Html, IntoResponse},
    routing::{get, post},
    Json, Router,
};
use argon2::{
    password_hash::{phc::PasswordHash, PasswordHasher, PasswordVerifier},
    Argon2,
};
use futures::{sink::SinkExt, stream::StreamExt};
use jsonwebtoken::{encode, EncodingKey, Header};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashMap,
    fs,
    net::SocketAddr,
    sync::{Arc, Mutex},
    time::{SystemTime, UNIX_EPOCH},
};
use sqlx::{postgres::PgPoolOptions, PgPool, Row};
use tokio::sync::broadcast;

const INDEX_HTML: &str = include_str!("../static/index.html");
const USERS_FILE: &str = "users.json";

const BLOCKED_WORDS: &[&str] = &[
    "admin", "administrador", "staff", "mod", "moderador", "rdar", "radar", "oficial", "system",
    "puta", "puto", "mierda", "gilipollas", "subnormal", "nazi", "hitler", "franco",
    "psoe", "pp", "vox", "podemos", "sumar", "trump", "biden", "putin",
];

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

#[derive(Clone, Debug, Serialize, Deserialize)]
struct UserRecord {
    username: String,
    email: String,
    password_hash: String,
}

#[derive(Debug, Deserialize)]
struct RegisterReq {
    username: String,
    email: String,
    password: String,
}

#[derive(Debug, Deserialize)]
struct LoginReq {
    identifier: String, // usuario o correo
    password: String,
}

#[derive(Debug, Serialize)]
struct AuthRes {
    token: String,
    username: String,
    email: String,
}

#[derive(Debug, Serialize)]
struct ErrorRes {
    error: String,
}

#[derive(Debug, Serialize, Deserialize)]
struct Claims {
    sub: String,
    exp: usize,
}

struct AppState {
    tx: broadcast::Sender<String>,
    zones: Mutex<HashMap<String, serde_json::Value>>,
    users: Mutex<HashMap<String, UserRecord>>, // key: username en minusculas
    jwt_secret: String,
    db: Option<PgPool>,
}

fn load_users() -> HashMap<String, UserRecord> {
    if let Ok(data) = fs::read_to_string(USERS_FILE) {
        if let Ok(map) = serde_json::from_str::<HashMap<String, UserRecord>>(&data) {
            return map;
        }
    }
    HashMap::new()
}

fn save_users(users: &HashMap<String, UserRecord>) {
    if let Ok(json) = serde_json::to_string_pretty(users) {
        let _ = fs::write(USERS_FILE, json);
    }
}

fn is_valid_username(u: &str) -> Result<(), String> {
    let len = u.len();
    if !(3..=16).contains(&len) {
        return Err("El usuario debe tener entre 3 y 16 caracteres.".into());
    }
    if !u.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
        return Err("Solo letras, números y guión bajo (_).".into());
    }
    let lower = u.to_lowercase();
    for bad in BLOCKED_WORDS {
        if lower.contains(bad) {
            return Err("Ese nombre de usuario no está permitido.".into());
        }
    }
    Ok(())
}

fn is_valid_password(p: &str) -> Result<(), String> {
    if p.len() < 8 {
        return Err("La contraseña debe tener al menos 8 caracteres.".into());
    }
    let has_letter = p.chars().any(|c| c.is_ascii_alphabetic());
    let has_digit = p.chars().any(|c| c.is_ascii_digit());
    if !has_letter || !has_digit {
        return Err("La contraseña debe incluir al menos una letra y un número.".into());
    }
    Ok(())
}

fn is_valid_email(e: &str) -> bool {
    let parts: Vec<&str> = e.split('@').collect();
    parts.len() == 2 && !parts[0].is_empty() && parts[1].contains('.') && !e.contains(' ')
}

fn make_token(username: &str, secret: &str) -> String {
    let exp = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_secs() as usize
        + 60 * 60 * 24 * 30; // 30 dias
    let claims = Claims {
        sub: username.to_string(),
        exp,
    };
    encode(
        &Header::default(),
        &claims,
        &EncodingKey::from_secret(secret.as_bytes()).unwrap(),
    )
    .unwrap_or_default()
}

async fn serve_index() -> Html<&'static str> {
    Html(INDEX_HTML)
}

async fn register_handler(
    State(state): State<Arc<AppState>>,
    Json(req): Json<RegisterReq>,
) -> impl IntoResponse {
    let username = req.username.trim();
    let email = req.email.trim().to_lowercase();

    if let Err(msg) = is_valid_username(username) {
        return (StatusCode::BAD_REQUEST, Json(serde_json::json!({ "error": msg }))).into_response();
    }
    if !is_valid_email(&email) {
        return (StatusCode::BAD_REQUEST, Json(serde_json::json!({ "error": "Correo no válido." }))).into_response();
    }
    if let Err(msg) = is_valid_password(&req.password) {
        return (StatusCode::BAD_REQUEST, Json(serde_json::json!({ "error": msg }))).into_response();
    }

    let key = username.to_lowercase();
    {
        let users = state.users.lock().unwrap();
        if users.contains_key(&key) {
            return (StatusCode::CONFLICT, Json(serde_json::json!({ "error": "Ese usuario ya existe." }))).into_response();
        }
        if users.values().any(|u| u.email == email) {
            return (StatusCode::CONFLICT, Json(serde_json::json!({ "error": "Ese correo ya está registrado." }))).into_response();
        }
    }
    let argon2 = Argon2::default();
    let password_hash = match argon2.hash_password(req.password.as_bytes()) {
        Ok(h) => h.to_string(),
        Err(_) => return (StatusCode::INTERNAL_SERVER_ERROR, Json(serde_json::json!({ "error": "Error al procesar la contraseña." }))).into_response(),
    };

    {
        let mut users = state.users.lock().unwrap();
        users.insert(
            key,
            UserRecord {
                username: username.to_string(),
                email: email.clone(),
                password_hash,
            },
        );
        save_users(&users);
    }

    let token = make_token(username, &state.jwt_secret);
    (
        StatusCode::OK,
        Json(AuthRes {
            token,
            username: username.to_string(),
            email,
        }),
    )
        .into_response()
}

async fn login_handler(
    State(state): State<Arc<AppState>>,
    Json(req): Json<LoginReq>,
) -> impl IntoResponse {
    let ident = req.identifier.trim().to_lowercase();
    let user_opt = {
        let users = state.users.lock().unwrap_or_else(|e| e.into_inner());
        users
            .get(&ident)
            .cloned()
            .or_else(|| users.values().find(|u| u.email.to_lowercase() == ident).cloned())
    };

    let Some(user) = user_opt else {
        return (
            StatusCode::UNAUTHORIZED,
            Json(ErrorRes { error: "Usuario o contraseña incorrectos.".into() }),
        )
            .into_response();
    };

    let parsed_hash = match PasswordHash::new(&user.password_hash) {
        Ok(h) => h,
        Err(_) => {
            return (
                StatusCode::INTERNAL_SERVER_ERROR,
                Json(ErrorRes { error: "Error interno.".into() }),
            )
                .into_response();
        }
    };

    if Argon2::default()
        .verify_password(req.password.as_bytes(), &parsed_hash)
        .is_err()
    {
        return (
            StatusCode::UNAUTHORIZED,
            Json(ErrorRes { error: "Usuario o contraseña incorrectos.".into() }),
        )
            .into_response();
    }

    let token = make_token(&user.username, &state.jwt_secret);
    (
        StatusCode::OK,
        Json(AuthRes {
            token,
            username: user.username,
            email: user.email,
        }),
    )
        .into_response()
}

async fn ws_handler(
    ws: WebSocketUpgrade,
    State(state): State<Arc<AppState>>,
) -> impl IntoResponse {
    ws.on_upgrade(|socket| handle_socket(socket, state))
}

async fn handle_socket(socket: WebSocket, state: Arc<AppState>) {
    let (mut sender, mut receiver) = socket.split();
    let mut rx = state.tx.subscribe();

    let existing: Vec<String> = {
        let zones = state.zones.lock().unwrap();
        zones.values().map(|v| v.to_string()).collect()
    };
    for z in existing {
        if sender.send(Message::Text(z)).await.is_err() {
            return;
        }
    }

    if let Some(pool) = &state.db {
        if let Ok(rows) = sqlx::query(
            "SELECT user_name, text, zone FROM messages ORDER BY id DESC LIMIT 50"
        )
        .fetch_all(pool)
        .await
        {
            for row in rows.into_iter().rev() {
                let user: String = row.get("user_name");
                let text: String = row.get("text");
                let zone: Option<String> = row.get("zone");
                let payload = serde_json::json!({
                    "type": "chat",
                    "user": user,
                    "text": text,
                    "zone": zone
                }).to_string();
                if sender.send(Message::Text(payload)).await.is_err() {
                    return;
                }
            }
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
                        if let Ok(val) = serde_json::from_str::<serde_json::Value>(&text) {
                            state_clone.zones.lock().unwrap().insert(user.clone(), val);
                            let _ = tx.send(text);
                        }
                    }
                    ClientEvent::Chat { ref user, text: ref msg_text, ref zone } => {
                        let is_rtc = msg_text.contains("\"__r10\"") && msg_text.contains("\"rtc\"");
                        if !is_rtc {
                            if let Some(pool) = state_clone.db.clone() {
                                let u = user.clone();
                                let t = msg_text.clone();
                                let z = zone.clone();
                                tokio::spawn(async move {
                                    let _ = sqlx::query(
                                        "INSERT INTO messages (server_id, channel, user_name, text, zone) VALUES ('general', 'general', $1, $2, $3)"
                                    )
                                    .bind(u)
                                    .bind(t)
                                    .bind(z)
                                    .execute(&pool)
                                    .await;
                                });
                            }
                        }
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

#[tokio::main]
async fn main() {
    let (tx, _rx) = broadcast::channel(100);
    let jwt_secret = std::env::var("JWT_SECRET").unwrap_or_else(|_| "rdar-dev-secret-change-in-render".into());
    let db = match std::env::var("DATABASE_URL") {
        Ok(url) if !url.trim().is_empty() => {
            match PgPoolOptions::new().max_connections(5).connect(&url).await {
                Ok(pool) => {
                    println!("[RDAR] Conectado a Neon Postgres.");
                    Some(pool)
                }
                Err(e) => {
                    eprintln!("[RDAR] Error conectando a Neon: {e}");
                    None
                }
            }
        }
        _ => {
            println!("[RDAR] DATABASE_URL no definida; modo sin persistencia.");
            None
        }
    };
    let state = Arc::new(AppState {
        tx,
        zones: Mutex::new(HashMap::new()),
        users: Mutex::new(load_users()),
        jwt_secret,
        db,
    });

    let app = Router::new()
        .route("/", get(serve_index))
        .route("/ws", get(ws_handler))
        .route("/api/register", post(register_handler))
        .route("/api/login", post(login_handler))
        .with_state(state);

    let port: u16 = std::env::var("PORT")
        .ok()
        .and_then(|p| p.parse().ok())
        .unwrap_or(3000);
    let addr = SocketAddr::from(([0, 0, 0, 0], port));
    println!("RDAR server escuchando en http://{}", addr);

    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
