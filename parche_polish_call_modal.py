from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")

# 1. CSS para destacar al que llama en "Llamada entrante"
polish_css = """
    /* --- POLISH MODAL LLAMADA (JERARQUIA + ESTADOS) --- */
    #rdar-call-modal.incoming .call-user-col:first-child,
    #rdar-call-modal.incoming .call-bridge {
      display: none !important;
    }
    #rdar-call-modal.incoming #callPeerAvatar {
      width: 92px !important;
      height: 92px !important;
      font-size: 34px !important;
      box-shadow: 0 0 0 3px rgba(74, 222, 128, 0.35);
      animation: rdarCallPulse 1.6s infinite;
    }
    #rdar-call-modal.incoming #callPeerName {
      font-size: 16px !important;
      max-width: 220px !important;
    }
"""
if "/* --- POLISH MODAL LLAMADA" not in text:
    text = text.replace("</style>", polish_css + "\n  </style>", 1)

# 2. Quitar los puntos suspensivos del texto de llamada entrante
text = text.replace(
    "statusEl.textContent = `Llamada entrante de @${currentPeer}...`;",
    "statusEl.textContent = `@${currentPeer} te está llamando`;"
)

# 3. JS para alternar iconos tachados en Mic, Cascos y Cámara
toggle_icons_js = """
  <script>
    (() => {
      const ICONS = {
        micOn: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>`,
        micOff: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="1" y1="1" x2="23" y2="23"/><path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V4a3 3 0 0 0-5.94-.6"/><path d="M17 16.95A7 7 0 0 1 5 12v-2m14 0v2a7 7 0 0 1-.11 1.23"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>`,
        deafOn: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>`,
        deafOff: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="1" y1="1" x2="23" y2="23"/><path d="M3 18v-6a9 9 0 0 1 13.5-7.8"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>`,
        camOn: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/></svg>`,
        camOff: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="1" y1="1" x2="23" y2="23"/><path d="M16 16v1a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h2m5.66 0H14a2 2 0 0 1 2 2v3.34l1 1L23 7v10"/></svg>`
      };

      const syncCallIcons = () => {
        const mic = document.getElementById('modalMicBtn');
        const deaf = document.getElementById('modalDeafBtn');
        const cam = document.getElementById('modalCamBtn');
        if (mic) {
          const off = mic.classList.contains('off');
          if (mic.dataset.state !== String(off)) {
            mic.innerHTML = off ? ICONS.micOff : ICONS.micOn;
            mic.dataset.state = String(off);
          }
        }
        if (deaf) {
          const off = deaf.classList.contains('off');
          if (deaf.dataset.state !== String(off)) {
            deaf.innerHTML = off ? ICONS.deafOff : ICONS.deafOn;
            deaf.dataset.state = String(off);
          }
        }
        if (cam) {
          const off = cam.classList.contains('off');
          if (cam.dataset.state !== String(off)) {
            cam.innerHTML = off ? ICONS.camOff : ICONS.camOn;
            cam.dataset.state = String(off);
          }
        }
      };

      setInterval(syncCallIcons, 120);
    })();
  </script>
"""

if "syncCallIcons" not in text:
    text = text.replace("</body>", toggle_icons_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Modal de llamada pulido (jerarquía entrante + texto limpio + iconos tachados).")
