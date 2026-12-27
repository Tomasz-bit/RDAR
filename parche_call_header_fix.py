from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_callfix.bak").write_text(text, encoding="utf-8")

fix_css = """
    /* --- FIX: PARAR VIBRACION AL ACEPTAR + BOTONES DE LLAMADA EN CABECERA DM --- */
    #rdar-call-modal.connected .rdar-ringing {
      animation: none !important;
      transform: rotate(0deg) !important;
    }
    #rdar-call-modal.connected .call-phone-badge {
      animation: none !important;
      box-shadow: 0 0 0 2px rgba(74, 222, 128, 0.35) !important;
    }

    #dm-header-actions {
      display: none;
      align-items: center;
      gap: 6px;
    }
    body.in-dm-chat #dm-header-actions {
      display: inline-flex !important;
    }
    body.in-dm-chat #customZoneWrap,
    body.in-dm-chat #toggleMapBtn {
      display: none !important;
    }
    .dm-hdr-btn {
      width: 34px; height: 34px; border-radius: var(--radius-ctrl);
      border: 1px solid transparent; background: transparent; color: var(--muted);
      display: inline-flex; align-items: center; justify-content: center;
      cursor: pointer; transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease;
    }
    .dm-hdr-btn:hover {
      background: var(--surface-3); border-color: var(--border-strong); color: var(--text);
    }
"""

if "/* --- FIX: PARAR VIBRACION AL ACEPTAR" not in text:
    text = text.replace("</style>", fix_css + "\n  </style>", 1)

fix_js = """
  <script>
    (() => {
      // 1. Inyectar botones Llamar y Videollamada en la cabecera del chat DM
      const zoneWrap = document.getElementById('customZoneWrap') || document.getElementById('zoneSelect');
      if (zoneWrap && !document.getElementById('dm-header-actions')) {
        const actions = document.createElement('div');
        actions.id = 'dm-header-actions';
        actions.innerHTML = `
          <button type="button" class="dm-hdr-btn" id="dmHdrCallBtn" title="Llamada de voz">
            <svg class="rdar-ico" viewBox="0 0 24 24" fill="currentColor"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2a1 1 0 0 1 1.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.46.57 3.58a1 1 0 0 1-.25 1.01l-2.2 2.2z"/></svg>
          </button>
          <button type="button" class="dm-hdr-btn" id="dmHdrVideoBtn" title="Videollamada">
            <svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>
          </button>
        `;
        zoneWrap.parentNode.insertBefore(actions, zoneWrap);

        const triggerDmCall = () => {
          const title = (document.getElementById('activeChannelTitle')?.textContent || '').trim();
          if (title.startsWith('@') && typeof window.rdarOpenCall === 'function') {
            window.rdarOpenCall(title.slice(1), false);
          }
        };
        document.getElementById('dmHdrCallBtn').onclick = triggerDmCall;
        document.getElementById('dmHdrVideoBtn').onclick = triggerDmCall;
      }

      // 2. Sincronizar clase body.in-dm-chat y parar animación del teléfono cuando pasa a "En llamada"
      const syncState = () => {
        const title = (document.getElementById('activeChannelTitle')?.textContent || '').trim();
        const inDmChat = title.startsWith('@');
        document.body.classList.toggle('in-dm-chat', inDmChat);

        const modal = document.getElementById('rdar-call-modal');
        const st = document.getElementById('callModalStatus')?.textContent || '';
        if (modal) {
          modal.classList.toggle('connected', st.startsWith('En llamada'));
        }
      };
      setInterval(syncState, 200);
    })();
  </script>
"""

if 'id="dm-header-actions"' not in text:
    text = text.replace("</body>", fix_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Teléfono fijo al aceptar + botones Llamar/Videollamada añadidos a la cabecera del MD.")
