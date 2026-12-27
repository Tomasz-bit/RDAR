from pathlib import Path
import re
import shutil

# 1. Parchear frontend (static/index.html)
html_path = Path("static/index.html")
html_orig = html_path.read_text(encoding="utf-8")
shutil.copy2(html_path, html_path.with_suffix(".html.bak"))

new_script = """<script>
(() => {
  const API_BASE = window.location.protocol === 'file:'
    ? 'http://127.0.0.1:3000'
    : window.location.origin;

  const overlay = document.getElementById('rdarAuthOverlay');
  const form = document.getElementById('raForm');
  const emailWrap = document.getElementById('raEmailWrap');
  const emailInput = document.getElementById('raEmail');
  const userInput = document.getElementById('raUser');
  const passInput = document.getElementById('raPass');
  const togglePass = document.getElementById('raTogglePass');
  const eyeSvg = document.getElementById('raEyeSvg');
  const submitBtn = document.getElementById('raSubmit');
  const errBox = document.getElementById('raErrorBox');
  const switchBtn = document.getElementById('raSwitchBtn');
  const closeBtn = document.getElementById('raCloseBtn');
  const title = document.getElementById('raTitle');
  const sub = document.getElementById('raSub');
  const rowLogin = document.getElementById('raRowLogin');
  const strength = document.getElementById('raStrength');
  const terms = document.getElementById('raTerms');
  const footer = document.getElementById('raFooter');

  let mode = 'login';
  let inflight = false;

  const showError = (msg) => {
    if (!errBox) return;
    errBox.textContent = msg || '';
    errBox.style.display = msg ? 'block' : 'none';
  };

  const finishAuth = (data, fallbackUser, fallbackEmail) => {
    const token = data?.token || '';
    const username = data?.username || fallbackUser;
    const email = data?.email || fallbackEmail || '';
    if (token) localStorage.setItem('rdar_token', token);
    localStorage.setItem('rdar_user', JSON.stringify({ username, email }));
    overlay?.classList.add('hidden');
    window.dispatchEvent(new CustomEvent('rdar:auth', { detail: { username, email, token } }));
  };

  if (localStorage.getItem('rdar_token')) {
    overlay?.classList.add('hidden');
  }

  function bindSwitch() {
    const btn = document.getElementById('raSwitchBtn');
    if (!btn) return;
    btn.onclick = () => {
      mode = mode === 'login' ? 'register' : 'login';
      showError('');
      const isReg = mode === 'register';
      if (title) title.textContent = isReg ? 'Crea tu cuenta' : 'Bienvenido de nuevo';
      if (sub) sub.textContent = isReg ? 'Empieza en menos de un minuto.' : 'Inicia sesión para entrar en tu cuenta.';
      if (emailWrap) emailWrap.style.display = isReg ? 'block' : 'none';
      if (userInput) userInput.placeholder = isReg ? '@usuario' : 'Usuario o correo';
      if (strength) strength.classList.toggle('show', isReg);
      if (rowLogin) rowLogin.style.display = isReg ? 'none' : 'flex';
      if (terms) terms.style.display = isReg ? 'block' : 'none';
      if (submitBtn) submitBtn.textContent = isReg ? 'Crear cuenta' : 'Entrar';
      if (footer) {
        footer.innerHTML = isReg
          ? '¿Ya tienes cuenta? <button type="button" id="raSwitchBtn">Entrar</button>'
          : '¿No tienes cuenta? <button type="button" id="raSwitchBtn">Crear cuenta</button>';
        bindSwitch();
      }
    };
  }
  bindSwitch();

  if (togglePass && passInput && eyeSvg) {
    togglePass.onclick = () => {
      const show = passInput.type === 'password';
      passInput.type = show ? 'text' : 'password';
      eyeSvg.innerHTML = show
        ? '<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line>'
        : '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle>';
    };
  }

  closeBtn?.addEventListener('click', () => overlay?.classList.add('hidden'));

  document.getElementById('raGoogleBtnTop')?.addEventListener('click', () => {
    showError('Google Auth aún no está conectado al backend.');
  });

  form?.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (inflight) return;
    showError('');

    const identifier = (userInput?.value || '').trim().replace(/^@/, '');
    const email = (emailInput?.value || '').trim();
    const password = passInput?.value || '';

    if (!identifier || !password) return showError('Rellena usuario/correo y contraseña.');
    if (mode === 'register' && !email) return showError('Introduce tu correo electrónico.');

    const endpoint = mode === 'register' ? '/api/register' : '/api/login';
    const body = mode === 'register'
      ? { username: identifier, email, password }
      : { identifier, password };

    inflight = true;
    const prevText = submitBtn?.textContent || 'Entrar';
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = mode === 'register' ? 'Creando...' : 'Entrando...';
    }

    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });

      const raw = await res.text();
      let data = {};
      try { data = raw ? JSON.parse(raw) : {}; } catch {}

      if (!res.ok) {
        showError(data.error || data.message || `Error ${res.status}`);
        return;
      }

      finishAuth(data, identifier, email);
    } catch {
      showError(`Sin respuesta del servidor (${API_BASE}).`);
    } finally {
      inflight = false;
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = prevText;
      }
    }
  });
})();
</script>"""

block_match = re.search(
    r"(<!-- ===== RDAR AUTH UI ===== -->.*?<!-- ===== END RDAR AUTH UI ===== -->)",
    html_orig,
    flags=re.DOTALL,
)
if not block_match:
    raise RuntimeError("No se encontró el bloque RDAR AUTH UI en static/index.html")

block = block_match.group(1)
block_updated, n_scripts = re.subn(r"<script>.*?</script>", new_script, block, count=1, flags=re.DOTALL)
if n_scripts != 1:
    raise RuntimeError("No se pudo reemplazar el <script> dentro de RDAR AUTH UI")

html_path.write_text(html_orig.replace(block, block_updated, 1), encoding="utf-8")
print("OK: static/index.html parcheado (backup en static/index.html.bak)")

# 2. Parchear backend (src/main.rs)
rs_path = Path("src/main.rs")
rs_orig = rs_path.read_text(encoding="utf-8")
shutil.copy2(rs_path, rs_path.with_suffix(".rs.bak"))

new_login = """async fn login_handler(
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
}"""

rs_updated, n_rs = re.subn(
    r"async fn login_handler\(.*?^async fn ws_handler\(",
    new_login + "\n\nasync fn ws_handler(",
    rs_orig,
    count=1,
    flags=re.DOTALL | re.MULTILINE,
)
if n_rs != 1:
    raise RuntimeError("No se pudo reemplazar login_handler en src/main.rs")

rs_path.write_text(rs_updated, encoding="utf-8")
print("OK: src/main.rs parcheado (backup en src/main.rs.bak)")