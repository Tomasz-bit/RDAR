from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_callmodal.bak").write_text(text, encoding="utf-8")

patch_css = """
    /* --- PARCHE: TOASTS A MITAD DE ALTURA + VENTANA DE LLAMADA ESTILO DISCORD --- */
    #rdar-toasts {
      top: 50% !important;
      bottom: auto !important;
      right: 18px !important;
      transform: translateY(-50%) !important;
    }

    #rdar-call-modal {
      position: fixed; inset: 0; z-index: 8500;
      display: none; align-items: center; justify-content: center;
      background: rgba(0, 0, 0, 0.55); backdrop-filter: blur(6px);
    }
    #rdar-call-modal.open {
      display: flex;
      animation: rdarPopIn 0.18s cubic-bezier(0.2, 0.8, 0.2, 1) both;
    }
    .call-card {
      width: min(440px, 92vw);
      background: var(--bg-sidebar); border: 1px solid var(--border-strong);
      border-radius: 18px; padding: 26px 24px 20px;
      display: flex; flex-direction: column; align-items: center; gap: 18px;
      box-shadow: 0 18px 48px rgba(0, 0, 0, 0.35);
    }
    .call-status-line {
      font-size: 12px; font-weight: 600; color: var(--muted);
      letter-spacing: 0.02em;
    }
    .call-avatars-row {
      display: flex; align-items: center; justify-content: center; gap: 22px;
      width: 100%;
    }
    .call-user-col {
      display: flex; flex-direction: column; align-items: center; gap: 8px;
      width: 110px;
    }
    .call-avatar-lg {
      width: 68px; height: 68px; border-radius: 50%;
      background: var(--surface-3); border: 2px solid var(--border-strong);
      display: flex; align-items: center; justify-content: center;
      font-size: 24px; font-weight: 700; color: var(--text);
      background-size: cover; background-position: center; overflow: hidden;
    }
    .call-user-name {
      font-size: 13px; font-weight: 700; color: var(--text);
      max-width: 110px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    }
    .call-bridge {
      display: flex; align-items: center; gap: 6px; color: var(--muted);
    }
    .call-arrow-dash {
      width: 18px; height: 2px; border-radius: 2px; background: var(--border-strong);
    }
    .call-phone-badge {
      width: 40px; height: 40px; border-radius: 50%;
      background: var(--surface-3); border: 1px solid var(--border-strong);
      color: var(--text); display: flex; align-items: center; justify-content: center;
      animation: rdarCallPulse 1.6s infinite;
    }
    .call-controls {
      display: flex; align-items: center; gap: 10px; margin-top: 4px;
    }
    .call-ctrl-btn {
      width: 42px; height: 42px; border-radius: 50%;
      border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
      display: flex; align-items: center; justify-content: center; cursor: pointer;
      transition: background 0.14s ease, transform 0.1s ease;
    }
    .call-ctrl-btn:hover { background: var(--surface-3); border-color: var(--border-strong); }
    .call-ctrl-btn.off { color: #f87171; background: rgba(248,113,113,0.14); border-color: rgba(248,113,113,0.3); }
    .call-ctrl-btn.hang {
      background: #dc2626; border-color: #dc2626; color: #fff;
    }
    .call-ctrl-btn.hang:hover { background: #b91c1c; }
"""

if "/* --- PARCHE: TOASTS A MITAD DE ALTURA" not in text:
    text = text.replace("</style>", patch_css + "\n  </style>", 1)

modal_html_js = """
  <div id="rdar-call-modal">
    <div class="call-card">
      <div class="call-status-line" id="callModalStatus">Llamando... · 00:00</div>
      <div class="call-avatars-row">
        <div class="call-user-col">
          <div class="call-avatar-lg" id="callMeAvatar">T</div>
          <div class="call-user-name" id="callMeName">Tú</div>
        </div>
        <div class="call-bridge">
          <span class="call-arrow-dash"></span>
          <div class="call-phone-badge">
            <svg class="rdar-ico rdar-ringing" viewBox="0 0 24 24" fill="currentColor"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2a1 1 0 0 1 1.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.46.57 3.58a1 1 0 0 1-.25 1.01l-2.2 2.2z"/></svg>
          </div>
          <span class="call-arrow-dash"></span>
        </div>
        <div class="call-user-col">
          <div class="call-avatar-lg" id="callPeerAvatar">?</div>
          <div class="call-user-name" id="callPeerName">Usuario</div>
        </div>
      </div>
      <div class="call-controls">
        <button type="button" class="call-ctrl-btn" id="modalMicBtn" title="Silenciar mic">
          <svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>
        </button>
        <button type="button" class="call-ctrl-btn" id="modalDeafBtn" title="Ensordecer audio">
          <svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>
        </button>
        <button type="button" class="call-ctrl-btn" id="modalCamBtn" title="Cámara">
          <svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>
        </button>
        <button type="button" class="call-ctrl-btn hang" id="modalHangBtn" title="Colgar">
          <svg class="rdar-ico" viewBox="0 0 24 24" fill="currentColor"><path d="M12 9c-1.6 0-3.15.25-4.6.72v3.1c0 .39-.23.74-.56.9-.98.49-1.87 1.12-2.66 1.85-.18.18-.43.28-.7.28-.28 0-.53-.11-.71-.29L.29 13.08a.996.996 0 0 1 0-1.41C3.31 8.76 7.45 7 12 7s8.69 1.76 11.71 4.67c.39.39.39 1.02 0 1.41l-2.48 2.48c-.18.18-.43.29-.71.29-.27 0-.52-.1-.7-.28a11.27 11.27 0 0 0-2.66-1.85.996.996 0 0 1-.56-.9v-3.1C15.15 9.25 13.6 9 12 9z"/></svg>
        </button>
      </div>
    </div>
  </div>
  <script>
    (() => {
      const modal = document.getElementById('rdar-call-modal');
      const statusEl = document.getElementById('callModalStatus');
      let sec = 0, timer = null;

      window.rdarOpenCall = (peerName = 'Usuario') => {
        const cleanPeer = String(peerName).replace(/^@/, '');
        const me = (typeof profile !== 'undefined' && profile) ? profile : { name: 'Tú', avatarUrl: '' };
        const meAv = document.getElementById('callMeAvatar');
        document.getElementById('callMeName').textContent = me.name || 'Tú';
        if (me.avatarUrl) {
          meAv.style.backgroundImage = `url(${me.avatarUrl})`;
          meAv.textContent = '';
        } else {
          meAv.style.backgroundImage = '';
          meAv.textContent = (me.name || 'T')[0].toUpperCase();
        }

        const pInfo = (typeof knownProfiles !== 'undefined' && knownProfiles[cleanPeer]) ? knownProfiles[cleanPeer] : {};
        const pAv = document.getElementById('callPeerAvatar');
        document.getElementById('callPeerName').textContent = cleanPeer;
        if (pInfo.avatarUrl) {
          pAv.style.backgroundImage = `url(${pInfo.avatarUrl})`;
          pAv.textContent = '';
        } else {
          pAv.style.backgroundImage = '';
          pAv.textContent = cleanPeer[0].toUpperCase();
        }

        clearInterval(timer);
        sec = 0;
        statusEl.textContent = `Llamando a @${cleanPeer}... · 00:00`;
        timer = setInterval(() => {
          sec++;
          const m = String(Math.floor(sec / 60)).padStart(2, '0');
          const s = String(sec % 60).padStart(2, '0');
          statusEl.textContent = sec < 3 ? `Llamando a @${cleanPeer}... · ${m}:${s}` : `En llamada con @${cleanPeer} · ${m}:${s}`;
        }, 1000);

        modal.classList.add('open');
      };

      const closeCall = () => {
        modal.classList.remove('open');
        clearInterval(timer);
        document.getElementById('stripHangBtn')?.click();
      };

      document.getElementById('modalHangBtn').onclick = closeCall;
      document.getElementById('modalMicBtn').onclick = (e) => {
        e.currentTarget.classList.toggle('off');
        document.getElementById('miniMicBtn')?.click();
      };
      document.getElementById('modalDeafBtn').onclick = (e) => {
        e.currentTarget.classList.toggle('off');
        document.getElementById('miniDeafBtn')?.click();
      };
      document.getElementById('modalCamBtn').onclick = (e) => {
        e.currentTarget.classList.toggle('off');
      };

      // Conectar el botón de llamar de la lista de amigos con el modal
      document.addEventListener('click', (e) => {
        const callBtn = e.target.closest('.fr-actions button[title="Llamar"]');
        if (!callBtn) return;
        const row = callBtn.closest('.fr-row');
        const name = row?.querySelector('div[style*="font-weight:700"]')?.textContent || 'Usuario';
        window.rdarOpenCall(name);
      });
    })();
  </script>
"""

if 'id="rdar-call-modal"' not in text:
    text = text.replace("</body>", modal_html_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Toasts movidos a mitad de altura + Ventana de llamada estilo Discord lista.")
