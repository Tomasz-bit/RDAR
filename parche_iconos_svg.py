from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_icons.bak").write_text(text, encoding="utf-8")

icons_css = """
    /* --- PARCHE ICONOS SVG MONOCROMOS (SIN BORDE HASTA :HOVER) --- */
    .icon-btn,
    .audio-mini-btn,
    #openSetupBtn {
      background: transparent !important;
      border: 1px solid transparent !important;
      color: var(--muted) !important;
      transition: background 0.14s ease, border-color 0.14s ease, color 0.14s ease;
    }
    .icon-btn:hover,
    .audio-mini-btn:hover,
    #openSetupBtn:hover {
      background: var(--surface-3) !important;
      border-color: var(--border-strong) !important;
      color: var(--text) !important;
    }
    .audio-mini-btn.off {
      color: #f87171 !important;
      background: rgba(248,113,113,0.12) !important;
      border-color: rgba(248,113,113,0.28) !important;
    }

    /* Iconos SVG uniformes */
    .rdar-ico {
      width: 16px;
      height: 16px;
      display: inline-block;
      vertical-align: middle;
      flex-shrink: 0;
    }
    .rdar-ico.sm { width: 14px; height: 14px; }

    /* Botón Enviar compacto con avión de papel (alineado al borde derecho) */
    .composer button[type="submit"] {
      width: 38px !important;
      min-width: 38px !important;
      height: 38px !important;
      padding: 0 !important;
      border-radius: var(--radius-ctrl) !important;
      display: inline-flex !important;
      align-items: center !important;
      justify-content: center !important;
    }
"""

if "/* --- PARCHE ICONOS SVG MONOCROMOS" not in text:
    text = text.replace("</style>", icons_css + "\n  </style>", 1)

icons_js = """
  <script>
    (() => {
      const SVG = {
        send: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="currentColor"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>`,
        gear: `<svg class="rdar-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>`,
        mic: `<svg class="rdar-ico sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>`,
        headphones: `<svg class="rdar-ico sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/></svg>`,
        phone: `<svg class="rdar-ico sm" viewBox="0 0 24 24" fill="currentColor"><path d="M6.62 10.79a15.05 15.05 0 0 0 6.59 6.59l2.2-2.2a1 1 0 0 1 1.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.46.57 3.58a1 1 0 0 1-.25 1.01l-2.2 2.2z"/></svg>`,
        msg: `<svg class="rdar-ico sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>`,
        more: `<svg class="rdar-ico sm" viewBox="0 0 24 24" fill="currentColor"><circle cx="5" cy="12" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="19" cy="12" r="2"/></svg>`,
        plus: `<svg class="rdar-ico sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>`
      };

      const applySvgIcons = () => {
        const sendBtn = document.querySelector('#chatForm button[type="submit"]');
        if (sendBtn && !sendBtn.querySelector('svg')) {
          sendBtn.innerHTML = SVG.send;
          sendBtn.title = 'Enviar';
        }
        const openSet = document.getElementById('openSetupBtn');
        if (openSet && !openSet.querySelector('svg')) openSet.innerHTML = SVG.gear;
        const miniSet = document.getElementById('miniSetBtn');
        if (miniSet && !miniSet.querySelector('svg')) miniSet.innerHTML = SVG.gear;
        const miniMic = document.getElementById('miniMicBtn');
        if (miniMic && !miniMic.querySelector('svg')) miniMic.innerHTML = SVG.mic;
        const miniDeaf = document.getElementById('miniDeafBtn');
        if (miniDeaf && !miniDeaf.querySelector('svg')) miniDeaf.innerHTML = SVG.headphones;
        const addCh = document.getElementById('addChannelBtn');
        if (addCh && !addCh.querySelector('svg')) addCh.innerHTML = SVG.plus;

        document.querySelectorAll('.fr-actions button').forEach(b => {
          if (b.querySelector('svg')) return;
          if (b.title.includes('Abrir MD')) b.innerHTML = SVG.msg;
          else if (b.title.includes('Llamar')) b.innerHTML = SVG.phone;
          else if (b.title.includes('Más')) b.innerHTML = SVG.more;
        });
      };

      applySvgIcons();
      setInterval(applySvgIcons, 400);
    })();
  </script>
"""

if "const SVG = {" not in text:
    text = text.replace("</body>", icons_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("Listo. Iconos SVG monocromos y botón Enviar compacto aplicados.")
