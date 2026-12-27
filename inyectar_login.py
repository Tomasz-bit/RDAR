from pathlib import Path
import re

path = Path("static/index.html")
html = path.read_text(encoding="utf-8")

# Borrar cualquier bloque RDAR AUTH anterior
html = re.sub(
    r"<!-- ===== RDAR AUTH (?:& DM|UI|OVERLAY) ===== -->.*?<!-- ===== END RDAR AUTH (?:& DM|UI|OVERLAY) ===== -->\s*",
    "",
    html,
    flags=re.DOTALL,
)

auth_block = """<!-- ===== RDAR AUTH UI ===== -->
<style>
  #rdarAuthOverlay {
    position: fixed; inset: 0; z-index: 99999;
    background: rgba(10, 10, 11, 0.86);
    backdrop-filter: blur(8px);
    display: flex; align-items: center; justify-content: center;
    padding: 24px;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    color: #E0E0E0;
  }
  #rdarAuthOverlay.hidden { display: none; }

  .ra-card {
    position: relative;
    width: 100%; max-width: 390px;
    background: #161618;
    border: 1px solid #2c2c31;
    border-radius: 22px;
    padding: 28px 26px 24px;
    display: flex; flex-direction: column;
    box-shadow: 0 28px 70px rgba(0, 0, 0, 0.8);
  }

  .ra-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 22px; }
  .ra-brand { font-size: 13px; font-weight: 800; letter-spacing: 0.14em; color: #E0E0E0; }
  .ra-close {
    width: 30px; height: 30px; border-radius: 8px;
    background: transparent; border: none; color: #9a9aa0;
    font-size: 16px; cursor: pointer; display: flex; align-items: center; justify-content: center;
  }
  .ra-close:hover { background: #232327; color: #fff; }

  .ra-heading { margin-bottom: 20px; }
  .ra-title { font-size: 22px; font-weight: 700; color: #f4f4f5; margin: 0 0 4px; letter-spacing: -0.02em; }
  .ra-sub { font-size: 12.5px; color: #9a9aa0; margin: 0; }

  .ra-google {
    width: 100%; height: 42px;
    border-radius: 12px; border: 1px solid #303036;
    background: #1f1f23; color: #f4f4f5;
    font-size: 13px; font-weight: 600; cursor: pointer;
    display: flex; align-items: center; justify-content: center; gap: 9px;
    transition: border-color 0.15s, background 0.15s;
  }
  .ra-google:hover { border-color: #52525b; background: #26262b; }

  .ra-divider {
    display: flex; align-items: center; gap: 10px;
    margin: 14px 0; color: #63636a; font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em;
  }
  .ra-divider::before, .ra-divider::after { content: ""; flex: 1; height: 1px; background: #26262b; }

  .ra-fields { display: flex; flex-direction: column; gap: 12px; }
  .ra-input-wrap { position: relative; display: flex; align-items: center; }

  .ra-input {
    width: 100%; height: 44px;
    background: #0e0e10;
    border: 1px solid #2b2b30;
    border-radius: 12px;
    padding: 0 14px;
    color: #f4f4f5; font-size: 13.5px; outline: none;
    transition: border-color 0.15s, box-shadow 0.15s;
  }
  .ra-input::placeholder { color: #6b6b73; }
  .ra-input:focus { border-color: #702A3A; box-shadow: 0 0 0 3px rgba(112, 42, 58, 0.22); }
  .ra-input.has-right { padding-right: 42px; }
  .ra-input:-webkit-autofill,
  .ra-input:-webkit-autofill:hover,
  .ra-input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px #0e0e10 inset !important;
    -webkit-text-fill-color: #f4f4f5 !important;
    caret-color: #f4f4f5;
  }

  .ra-right-ico {
    position: absolute; right: 12px;
    background: transparent; border: none; color: #8e8e93;
    cursor: pointer; display: flex; align-items: center; justify-content: center; padding: 2px;
  }
  .ra-right-ico:hover { color: #f4f4f5; }

  .ra-user-status {
    font-size: 11px; margin-top: 5px; padding-left: 4px;
    display: none; align-items: center; gap: 5px;
  }
  .ra-user-status.ok { display: flex; color: #4ade80; }
  .ra-user-status.bad { display: flex; color: #f87171; }

  .ra-strength { display: none; gap: 5px; margin-top: 6px; padding: 0 2px; }
  .ra-strength.show { display: flex; }
  .ra-bar { flex: 1; height: 3px; border-radius: 3px; background: #27272a; transition: background 0.2s; }
  .ra-bar.weak { background: #ef4444; }
  .ra-bar.med { background: #f59e0b; }
  .ra-bar.strong { background: #22c55e; }

  .ra-row {
    display: flex; align-items: center; justify-content: space-between;
    font-size: 11.5px; color: #9a9aa0; margin-top: 10px;
  }
  .ra-check { display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }
  .ra-check input { accent-color: #E0E0E0; cursor: pointer; }
  .ra-link { background: transparent; border: none; color: #9a9aa0; font-size: 11.5px; cursor: pointer; padding: 0; }
  .ra-link:hover { color: #f4f4f5; text-decoration: underline; }

  #raErrorBox {
    display: none; margin-top: 12px; padding: 8px 12px;
    border-radius: 10px; background: rgba(239,68,68,0.12);
    border: 1px solid rgba(239,68,68,0.35);
    color: #fca5a5; font-size: 12px; text-align: center;
  }

  .ra-submit {
    width: 100%; height: 44px; margin-top: 16px;
    border-radius: 12px; border: none;
    background: #E0E0E0; color: #121214;
    font-size: 13.5px; font-weight: 700; cursor: pointer;
    transition: background 0.15s, transform 0.1s;
  }
  .ra-submit:hover { background: #ffffff; }
  .ra-submit:active { transform: scale(0.99); }
  .ra-submit:disabled { opacity: 0.6; cursor: not-allowed; }

  .ra-terms {
    display: none; margin-top: 10px;
    font-size: 11px; color: #71717a; text-align: center; line-height: 1.4;
  }
  .ra-terms a { color: #a1a1aa; text-decoration: underline; cursor: pointer; transition: color 0.15s; }
  .ra-terms a:hover { color: #ffffff; }

  .ra-footer {
    margin-top: 18px; padding-top: 14px; border-top: 1px solid #232327;
    font-size: 12px; color: #9a9aa0; text-align: center;
  }
  .ra-footer button {
    background: transparent; border: none; color: #f4f4f5;
    font-weight: 700; font-size: 12px; cursor: pointer; padding: 0; margin-left: 3px;
  }
  .ra-footer button:hover { text-decoration: underline; }
</style>

<div id="rdarAuthOverlay">
  <div class="ra-card">
    <div class="ra-top">
      <div class="ra-brand">RDAR.</div>
      <button type="button" class="ra-close" id="raCloseBtn" title="Cerrar">✕</button>
    </div>

    <div class="ra-heading">
      <h1 class="ra-title" id="raTitle">Bienvenido de nuevo</h1>
      <p class="ra-sub" id="raSub">Inicia sesión para entrar en tu cuenta.</p>
    </div>

    <div id="raGoogleTop">
      <button type="button" class="ra-google" id="raGoogleBtnTop">
        <svg width="17" height="17" viewBox="0 0 24 24" aria-hidden="true">
          <path fill="#EA4335" d="M12 5.04c1.66 0 3.15.57 4.32 1.69l3.24-3.24C17.6 1.66 15.04.6 12 .6 7.36.6 3.35 3.26 1.4 7.13l3.77 2.93C6.06 7.2 8.79 5.04 12 5.04z"/>
          <path fill="#4285F4" d="M23.49 12.27c0-.79-.07-1.54-.2-2.27H12v4.51h6.47c-.29 1.48-1.14 2.73-2.4 3.58l3.71 2.88c2.17-2 3.71-4.94 3.71-8.7z"/>
          <path fill="#FBBC05" d="M5.17 14.94a7.02 7.02 0 0 1 0-4.88L1.4 7.13a11.39 11.39 0 0 0 0 9.74l3.77-2.93z"/>
          <path fill="#34A853" d="M12 23.4c3.24 0 5.95-1.08 7.93-2.91l-3.71-2.88c-1.08.72-2.45 1.15-4.22 1.15-3.21 0-5.94-2.16-6.83-5.02L1.4 16.67C3.35 20.54 7.36 23.4 12 23.4z"/>
        </svg>
        Continuar con Google
      </button>
      <div class="ra-divider">o</div>
    </div>

    <form id="raForm" onsubmit="return false;">
      <div class="ra-fields">
        <div id="raEmailWrap" style="display:none;">
          <input class="ra-input" id="raEmail" type="email" placeholder="Correo electrónico" autocomplete="email" />
        </div>

        <div>
          <div class="ra-input-wrap">
            <input class="ra-input has-right" id="raUser" type="text" placeholder="Usuario o correo" autocomplete="username" />
            <span class="ra-right-ico" id="raUserIcon" style="display:none;"></span>
          </div>
          <div class="ra-user-status" id="raUserStatus"></div>
        </div>

        <div>
          <div class="ra-input-wrap">
            <input class="ra-input has-right" id="raPass" type="password" placeholder="Contraseña" autocomplete="current-password" />
            <button type="button" class="ra-right-ico" id="raTogglePass" title="Mostrar u ocultar contraseña" aria-label="Mostrar u ocultar contraseña">
              <svg id="raEyeSvg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                <circle cx="12" cy="12" r="3"></circle>
              </svg>
            </button>
          </div>
          <div class="ra-strength" id="raStrength">
            <div class="ra-bar" id="raB1"></div>
            <div class="ra-bar" id="raB2"></div>
            <div class="ra-bar" id="raB3"></div>
          </div>
        </div>
      </div>

      <div class="ra-row" id="raRowLogin">
        <label class="ra-check"><input type="checkbox" checked /> Recordarme</label>
        <button type="button" class="ra-link">¿Olvidaste tu contraseña?</button>
      </div>

      <div id="raErrorBox"></div>

      <button type="submit" class="ra-submit" id="raSubmit">Entrar</button>

      <p class="ra-terms" id="raTerms">
        Al crear tu cuenta, aceptas los <a>Términos</a> y la <a>Política de privacidad</a>.
      </p>
    </form>

    <div class="ra-footer" id="raFooter">
      ¿No tienes cuenta? <button type="button" id="raSwitchBtn">Crear cuenta</button>
    </div>
  </div>
</div>

<script>
(() => {
  const API_BASE = window.location.protocol === 'file:'
    ? 'http://127.0.0.1:3000'
    : window.location.origin;

  const overlay = document.getElementById('rdarAuthOverlay');
  const title = document.getElementById('raTitle');
  const sub = document.getElementById('raSub');
  const emailWrap = document.getElementById('raEmailWrap');
  const emailInput = document.getElementById('raEmail');
  const userInput = document.getElementById('raUser');
  const userIcon = document.getElementById('raUserIcon');
  const userStatus = document.getElementById('raUserStatus');
  const passInput = document.getElementById('raPass');
  const togglePass = document.getElementById('raTogglePass');
  const eyeSvg = document.getElementById('raEyeSvg');
  const strength = document.getElementById('raStrength');
  const bars = [document.getElementById('raB1'), document.getElementById('raB2'), document.getElementById('raB3')];
  const rowLogin = document.getElementById('raRowLogin');
  const errBox = document.getElementById('raErrorBox');
  const submitBtn = document.getElementById('raSubmit');
  const terms = document.getElementById('raTerms');
  const footer = document.getElementById('raFooter');
  const form = document.getElementById('raForm');

  let mode = 'login';

  function showError(msg) {
    if (!msg) { errBox.style.display = 'none'; errBox.textContent = ''; return; }
    errBox.textContent = msg;
    errBox.style.display = 'block';
  }

  if (localStorage.getItem('rdar_token')) {
    overlay.classList.add('hidden');
  }

  function setMode(m) {
    mode = m;
    showError('');
    const isReg = m === 'register';
    title.textContent = isReg ? 'Crea tu cuenta' : 'Bienvenido de nuevo';
    sub.textContent = isReg ? 'Empieza en menos de un minuto.' : 'Inicia sesión para entrar en tu cuenta.';
    emailWrap.style.display = isReg ? 'block' : 'none';
    userInput.placeholder = isReg ? '@usuario' : 'Usuario o correo';
    userIcon.style.display = isReg ? 'flex' : 'none';
    strength.classList.toggle('show', isReg);
    rowLogin.style.display = isReg ? 'none' : 'flex';
    terms.style.display = isReg ? 'block' : 'none';
    submitBtn.textContent = isReg ? 'Crear cuenta' : 'Entrar';
    footer.innerHTML = isReg
      ? '¿Ya tienes cuenta? <button type="button" id="raSwitchBtn">Entrar</button>'
      : '¿No tienes cuenta? <button type="button" id="raSwitchBtn">Crear cuenta</button>';
    document.getElementById('raSwitchBtn').onclick = () => setMode(isReg ? 'login' : 'register');
    validateUser();
  }

  function validateUser() {
    if (mode !== 'register') {
      userStatus.className = 'ra-user-status';
      userStatus.textContent = '';
      return;
    }
    const v = userInput.value.trim().replace(/^@/, '').toLowerCase();
    if (!v) {
      userStatus.textContent = '';
      userStatus.className = 'ra-user-status';
      userIcon.innerHTML = '';
      return;
    }
    if (v.length < 3 || !/^[a-z0-9_]+$/.test(v)) {
      userStatus.textContent = 'Mín. 3 caracteres (a-z, 0-9, _)';
      userStatus.className = 'ra-user-status bad';
      userIcon.innerHTML = '';
    } else {
      userStatus.textContent = 'Formato válido';
      userStatus.className = 'ra-user-status ok';
      userIcon.innerHTML = '<span style="color:#4ade80;font-weight:700;">✓</span>';
    }
  }

  function updateStrength() {
    const p = passInput.value;
    let score = 0;
    if (p.length >= 6) score++;
    if (p.length >= 8 && /[A-Za-z]/.test(p) && /\\d/.test(p)) score++;
    if (p.length >= 10 && /[^A-Za-z0-9]/.test(p)) score++;
    const cls = score === 1 ? 'weak' : score === 2 ? 'med' : score === 3 ? 'strong' : '';
    bars.forEach((b, i) => {
      b.className = 'ra-bar' + (i < score ? ' ' + cls : '');
    });
  }

  userInput.addEventListener('input', validateUser);
  passInput.addEventListener('input', updateStrength);

  document.getElementById('raSwitchBtn').onclick = () => setMode('register');

  togglePass.onclick = () => {
    const show = passInput.type === 'password';
    passInput.type = show ? 'text' : 'password';
    eyeSvg.innerHTML = show
      ? '<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"></path><line x1="1" y1="1" x2="23" y2="23"></line>'
      : '<path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle>';
  };

  document.getElementById('raCloseBtn').onclick = () => overlay.classList.add('hidden');

  document.getElementById('raGoogleBtnTop').onclick = () => {
    showError('Google Auth aún no está conectado al backend.');
  };

  form.onsubmit = async (e) => {
    e.preventDefault();
    showError('');

    const rawUser = userInput.value.trim().replace(/^@/, '');
    const email = emailInput.value.trim();
    const password = passInput.value;

    if (!rawUser || !password) {
      showError('Rellena usuario/correo y contraseña.');
      return;
    }
    if (mode === 'register' && !email) {
      showError('Introduce tu correo electrónico.');
      return;
    }

    const endpoint = mode === 'register' ? '/api/register' : '/api/login';
    const payload = mode === 'register'
      ? { username: rawUser, email, password }
      : { identifier: rawUser, password };

    const originalText = submitBtn.textContent;
    submitBtn.disabled = true;
    submitBtn.textContent = mode === 'register' ? 'Creando...' : 'Entrando...';

    try {
      const res = await fetch(API_BASE + endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json().catch(() => ({}));

      if (!res.ok) {
        showError(data.error || data.message || `Error ${res.status} al autenticar.`);
        return;
      }

      const finalUser = data.username || rawUser;
      const finalEmail = data.email || email || '';
      if (data.token) localStorage.setItem('rdar_token', data.token);
      localStorage.setItem('rdar_user', JSON.stringify({ username: finalUser, email: finalEmail }));

      overlay.classList.add('hidden');
      window.dispatchEvent(new CustomEvent('rdar:auth', {
        detail: { username: finalUser, email: finalEmail, token: data.token }
      }));
    } catch (err) {
      showError('No se pudo conectar con el servidor (' + API_BASE + ').');
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = originalText;
    }
  };
})();
</script>
<!-- ===== END RDAR AUTH UI ===== -->
"""

if "</body>" in html:
    html = html.replace("</body>", auth_block + "\n</body>", 1)
    path.write_text(html, encoding="utf-8")
    print("OK: Login actualizado con identifier en UTF-8 puro")
else:
    print("ERROR: No se encontro </body> en static/index.html")