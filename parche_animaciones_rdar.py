from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_anim.bak").write_text(text, encoding="utf-8")

anim_css = """
    /* --- 01-05 BIBLIOTECA DE ANIMACIONES RADAR --- */
    /* 01 - Chat: Escribiendo (3 puntos) & Envío */
    @keyframes rdarBounce {
      0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
      40% { transform: translateY(-4px); opacity: 1; }
    }
    .rdar-typing {
      display: inline-flex; align-items: center; gap: 4px;
      padding: 6px 10px; border-radius: 12px;
      background: var(--surface-2); border: 1px solid var(--border);
    }
    .rdar-typing span {
      width: 5px; height: 5px; border-radius: 50%; background: var(--text);
      animation: rdarBounce 1.2s infinite ease-in-out;
    }
    .rdar-typing span:nth-child(2) { animation-delay: 0.16s; }
    .rdar-typing span:nth-child(3) { animation-delay: 0.32s; }

    @keyframes rdarSendPop {
      0% { transform: scale(1); }
      40% { transform: scale(0.9) translate(1px, -1px); }
      100% { transform: scale(1); }
    }
    .composer button[type="submit"]:active svg {
      animation: rdarSendPop 0.22s ease;
    }

    /* 02 - Calls: Pulso de llamada & vibración */
    @keyframes rdarCallPulse {
      0% { box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.45); }
      70% { box-shadow: 0 0 0 8px rgba(74, 222, 128, 0); }
      100% { box-shadow: 0 0 0 0 rgba(74, 222, 128, 0); }
    }
    #dm-call-strip .rv-dot {
      animation: rdarCallPulse 1.6s infinite;
    }

    @keyframes rdarRing {
      0%, 100% { transform: rotate(0deg); }
      20%, 60% { transform: rotate(-10deg); }
      40%, 80% { transform: rotate(10deg); }
    }
    .rdar-ringing { animation: rdarRing 0.9s infinite ease-in-out; }

    /* 03 - Users: Presencia */
    @keyframes rdarOnlinePulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.65; }
    }
    .status-dot:not(.offline) {
      animation: rdarOnlinePulse 2.8s infinite ease-in-out;
    }

    /* 04 - Interface: Menús, modales y skeleton shimmer */
    @keyframes rdarPopIn {
      from { opacity: 0; transform: translateY(-4px) scale(0.97); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }
    .custom-zone-menu.open,
    .fr-more-menu.open {
      animation: rdarPopIn 0.14s cubic-bezier(0.2, 0.8, 0.2, 1) both;
      transform-origin: top right;
    }
    @keyframes rdarShimmer {
      0% { background-position: -200% 0; }
      100% { background-position: 200% 0; }
    }
    .rdar-skeleton {
      border-radius: 8px;
      background: linear-gradient(90deg, var(--surface-2) 25%, var(--surface-3) 50%, var(--surface-2) 75%);
      background-size: 200% 100%;
      animation: rdarShimmer 1.4s infinite linear;
    }

    /* 05 - Notifications (Toasts laterales) */
    #rdar-toasts {
      position: fixed; bottom: 18px; right: 18px; z-index: 9000;
      display: flex; flex-direction: column; gap: 8px; pointer-events: none;
    }
    @keyframes rdarToastIn {
      from { opacity: 0; transform: translateX(24px); }
      to { opacity: 1; transform: translateX(0); }
    }
    @keyframes rdarToastOut {
      from { opacity: 1; transform: translateX(0); }
      to { opacity: 0; transform: translateX(24px); }
    }
    .rdar-toast {
      pointer-events: auto; min-width: 240px; max-width: 320px;
      background: var(--bg-sidebar); border: 1px solid var(--border-strong);
      border-radius: 12px; padding: 10px 14px; color: var(--text);
      display: flex; align-items: center; gap: 10px;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.22);
      animation: rdarToastIn 0.22s cubic-bezier(0.2, 0.8, 0.2, 1) both;
    }
    .rdar-toast.out { animation: rdarToastOut 0.2s ease forwards; }
    .rdar-toast-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; background: var(--online); }
    .rdar-toast.error .rdar-toast-dot { background: #f87171; }
    .rdar-toast.info .rdar-toast-dot { background: var(--muted); }
    .rdar-toast-title { font-size: 12.5px; font-weight: 700; line-height: 1.2; }
    .rdar-toast-body { font-size: 11.5px; color: var(--muted); margin-top: 2px; }
"""

if "/* --- 01-05 BIBLIOTECA DE ANIMACIONES RADAR --- */" not in text:
    text = text.replace("</style>", anim_css + "\n  </style>", 1)

anim_js = """
  <div id="rdar-toasts"></div>
  <script>
    window.rdarToast = (title, body = '', type = 'success', ms = 3200) => {
      const host = document.getElementById('rdar-toasts');
      if (!host) return;
      const el = document.createElement('div');
      el.className = `rdar-toast ${type}`;
      el.innerHTML = `<span class="rdar-toast-dot"></span><div style="min-width:0;"><div class="rdar-toast-title"></div>${body ? '<div class="rdar-toast-body"></div>' : ''}</div>`;
      el.querySelector('.rdar-toast-title').textContent = title;
      if (body) el.querySelector('.rdar-toast-body').textContent = body;
      host.appendChild(el);
      setTimeout(() => {
        el.classList.add('out');
        setTimeout(() => el.remove(), 220);
      }, ms);
    };
  </script>
"""

if 'id="rdar-toasts"' not in text:
    text = text.replace("</body>", anim_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Biblioteca de animaciones 01-05 inyectada en static/index.html.")
