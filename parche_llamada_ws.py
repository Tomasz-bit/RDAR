from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_callws.bak").write_text(text, encoding="utf-8")

# 1. CSS para el botón verde de Aceptar llamada entrante
call_ws_css = """
    /* --- LLAMADAS REALES POR WEBSOCKET --- */
    .call-ctrl-btn.accept {
      background: #16a34a; border-color: #16a34a; color: #fff; display: none;
    }
    .call-ctrl-btn.accept:hover { background: #15803d; }
    #rdar-call-modal.incoming .call-ctrl-btn.accept { display: flex; }
    #rdar-call-modal.incoming #modalMicBtn,
    #rdar-call-modal.incoming #modalDeafBtn,
    #rdar-call-modal.incoming #modalCamBtn { display: none; }
"""
if "/* --- LLAMADAS REALES POR WEBSOCKET --- */" not in text:
    text = text.replace("</style>", call_ws_css + "\n  </style>", 1)

# 2. Botón Aceptar dentro de .call-controls
if 'id="modalAcceptBtn"' not in text:
    target = '<button type="button" class="call-ctrl-btn hang" id="modalHangBtn"'
    accept_btn = """<button type="button" class="call-ctrl-btn accept" id="modalAcceptBtn" title="Aceptar llamada">
          <svg class="rdar-ico" viewBox="0 0 24 24" fill="currentColor"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2a1 1 0 0 1 1.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.46.57 3.58a1 1 0 0 1-.25 1.01l-2.2 2.2z"/></svg>
        </button>
        """ + target
    text = text.replace(target, accept_btn, 1)

# 3. Script que sustituye el auto-aceptar por señalización real vía WebSocket
call_ws_js = """
  <script>
    (() => {
      const modal = document.getElementById('rdar-call-modal');
      const statusEl = document.getElementById('callModalStatus');
      const acceptBtn = document.getElementById('modalAcceptBtn');
      const hangBtn = document.getElementById('modalHangBtn');
      let currentPeer = '';
      let isIncoming = false;
      let sec = 0, callTimer = null;

      const getMyName = () => (typeof profile !== 'undefined' && profile.name ? profile.name : '').trim();

      const emitCall = (kind, to) => {
        if (typeof ws === 'undefined' || ws.readyState !== 1 || !to) return;
        const me = getMyName();
        ws.send(JSON.stringify({
          type: 'chat',
          user: me,
          text: JSON.stringify({
            __r10: true,
            kind,
            clientId: typeof clientId !== 'undefined' ? clientId : '',
            server: 'social',
            channel: 'calls',
            from: me,
            to
          }),
          zone: null
        }));
      };

      const fillAvatars = (peerName) => {
        const me = (typeof profile !== 'undefined' && profile) ? profile : { name: 'Tú', avatarUrl: '' };
        const meAv = document.getElementById('callMeAvatar');
        document.getElementById('callMeName').textContent = me.name || 'Tú';
        if (me.avatarUrl) { meAv.style.backgroundImage = `url(${me.avatarUrl})`; meAv.textContent = ''; }
        else { meAv.style.backgroundImage = ''; meAv.textContent = (me.name || 'T')[0].toUpperCase(); }

        const pInfo = (typeof knownProfiles !== 'undefined' && knownProfiles[peerName]) ? knownProfiles[peerName] : {};
        const pAv = document.getElementById('callPeerAvatar');
        document.getElementById('callPeerName').textContent = peerName;
        if (pInfo.avatarUrl) { pAv.style.backgroundImage = `url(${pInfo.avatarUrl})`; pAv.textContent = ''; }
        else { pAv.style.backgroundImage = ''; pAv.textContent = peerName[0].toUpperCase(); }
      };

      const startTimer = (peerName) => {
        clearInterval(callTimer);
        sec = 0;
        statusEl.textContent = `En llamada con @${peerName} · 00:00`;
        callTimer = setInterval(() => {
          sec++;
          const m = String(Math.floor(sec / 60)).padStart(2, '0');
          const s = String(sec % 60).padStart(2, '0');
          statusEl.textContent = `En llamada con @${peerName} · ${m}:${s}`;
        }, 1000);
      };

      // Sobrescribir rdarOpenCall para NO auto-aceptar nunca
      window.rdarOpenCall = (peerName = 'Usuario', incoming = false) => {
        currentPeer = String(peerName).replace(/^@/, '');
        isIncoming = incoming;
        clearInterval(callTimer);
        fillAvatars(currentPeer);
        modal.classList.toggle('incoming', incoming);
        modal.classList.add('open');

        if (incoming) {
          statusEl.textContent = `Llamada entrante de @${currentPeer}...`;
          if (typeof rdarToast === 'function') rdarToast(`@${currentPeer}`, 'Llamada entrante', 'info', 4500);
        } else {
          statusEl.textContent = `Llamando a @${currentPeer}...`;
          emitCall('call_invite', currentPeer);
        }
      };

      const closeModalOnly = () => {
        modal.classList.remove('open', 'incoming');
        clearInterval(callTimer);
      };

      acceptBtn.onclick = () => {
        if (!currentPeer) return;
        modal.classList.remove('incoming');
        emitCall('call_accept', currentPeer);
        startTimer(currentPeer);
      };

      hangBtn.onclick = () => {
        if (currentPeer) emitCall(isIncoming ? 'call_reject' : 'call_end', currentPeer);
        closeModalOnly();
        currentPeer = '';
      };

      // Interceptar señales de llamada en WebSocket
      const hookCallWs = () => {
        if (typeof ws === 'undefined' || !ws.onmessage || ws.__callHooked) return;
        ws.__callHooked = true;
        const prev = ws.onmessage;
        ws.onmessage = async (e) => {
          try {
            const d = JSON.parse(e.data);
            if (d.type === 'chat' && d.text) {
              const p = JSON.parse(d.text);
              if (p && p.__r10 && p.kind && p.kind.startsWith('call_')) {
                const me = getMyName().toLowerCase();
                const to = (p.to || '').toLowerCase();
                const from = (p.from || d.user || '').trim();
                if (!from || to !== me) return;

                if (p.kind === 'call_invite') {
                  window.rdarOpenCall(from, true);
                } else if (p.kind === 'call_accept') {
                  modal.classList.remove('incoming');
                  startTimer(from);
                } else if (p.kind === 'call_reject' || p.kind === 'call_end') {
                  closeModalOnly();
                  if (typeof rdarToast === 'function') {
                    rdarToast(`@${from}`, p.kind === 'call_reject' ? 'Llamada rechazada' : 'Llamada finalizada', 'info', 2500);
                  }
                  currentPeer = '';
                }
                return;
              }
            }
          } catch {}
          return prev.call(ws, e);
        };
      };
      setInterval(hookCallWs, 400);
    })();
  </script>
"""

if "ws.__callHooked" not in text:
    text = text.replace("</body>", call_ws_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Señalización real de llamadas por WebSocket instalada.")
