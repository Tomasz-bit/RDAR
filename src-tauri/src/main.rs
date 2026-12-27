#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use std::process::{Child, Command};
use std::sync::Mutex;
use tauri::{Manager, RunEvent};

struct BackendProcess(Mutex<Option<Child>>);

#[cfg(target_os = "windows")]
fn spawn_radar_backend(exe_path: &std::path::Path) -> std::io::Result<Child> {
    use std::os::windows::process::CommandExt;
    const CREATE_NO_WINDOW: u32 = 0x08000000;

    let mut cmd = Command::new(exe_path);
    if let Some(parent) = exe_path.parent() {
        if parent.exists() {
            cmd.current_dir(parent);
        }
    }
    cmd.creation_flags(CREATE_NO_WINDOW).spawn()
}

#[cfg(not(target_os = "windows"))]
fn spawn_radar_backend(exe_path: &std::path::Path) -> std::io::Result<Child> {
    Command::new(exe_path).spawn()
}

fn resolve_backend_exe() -> Option<std::path::PathBuf> {
    let mut candidates = Vec::new();
    if let Ok(current_exe) = std::env::current_exe() {
        if let Some(dir) = current_exe.parent() {
            candidates.push(dir.join("radar-chat.exe"));
        }
    }
    candidates.push(std::path::PathBuf::from("radar-chat.exe"));
    candidates.push(std::path::PathBuf::from("../target/release/radar-chat.exe"));
    candidates.push(std::path::PathBuf::from("target/release/radar-chat.exe"));
    candidates.into_iter().find(|p| p.exists())
}

fn main() {
    let app = tauri::Builder::default()
        .manage(BackendProcess(Mutex::new(None)))
        .setup(|app| {
            if let Some(exe_path) = resolve_backend_exe() {
                if let Ok(child) = spawn_radar_backend(&exe_path) {
                    let state = app.state::<BackendProcess>();
                    if let Ok(mut guard) = state.0.lock() {
                        *guard = Some(child);
                    }
                }
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building tauri application");

    app.run(|app_handle, event| {
        if let RunEvent::ExitRequested { .. } | RunEvent::Exit = event {
            let state = app_handle.state::<BackendProcess>();
            if let Ok(mut guard) = state.0.lock() {
                if let Some(mut child) = guard.take() {
                    let _ = child.kill();
                    let _ = child.wait();
                }
            }
        }
    });
}

