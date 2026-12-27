from pathlib import Path
import shutil

html_path = Path("static/index.html")
orig = html_path.read_text(encoding="utf-8")
shutil.copy2(html_path, html_path.with_suffix(".html.shell.bak"))

shell_css = """
<style id="rdar-unified-shell-style">
  :root {
    --rdar-bg-rail: #09090b;
    --rdar-bg-side: #0e0e11;
    --rdar-bg-chat: #121216;
    --rdar-border: rgba(255, 255, 255, 0.07);
    --rdar-accent: #702a3a;
    --rdar-text-muted: #71717a;
  }

  /* 1. Shell continuo sin bordes flotantes ni radios dobles */
  html, body {
    margin: 0 !important;
    padding: 0 !important;
    height: 100vh !important;
    width: 100vw !important;
    overflow: hidden !important;
    background: var(--rdar-bg-rail) !important;
    font-family: Inter, system-ui, -apple-system, sans-serif !important;
  }

  #rdarTopTitlebar {
    height: 32px;
    background: var(--rdar-bg-rail);
    border-bottom: 1px solid var(--rdar-border);
    display: flex;
    align-items: center;
    padding: 0 12px;
    gap: 8px;
    flex-shrink: 0;
    user-select: none;
    -webkit-app-region: drag;
  }

  .rdar-win-dot {
    width: 11px;
    height: 11px;
    border-radius: 999px;
    display: inline-block;
    -webkit-app-region: no-drag;
  }
  .rdar-win-dot.r { background: #ef4444; }
  .rdar-win-dot.y { background: #eab308; }
  .rdar-win-dot.g { background: #22c55e; }
  .rdar-win-title {
    margin-left: 8px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.08em;
    color: var(--rdar-text-muted);
    text-transform: uppercase;
  }

  /* Aplanar columnas principales */
  body > div:first-of-type,
  .app-container, .layout, .main-layout {
    border-radius: 0 !important;
    gap: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    height: calc(100vh - 32px) !important;
    border: 0 !important;
  }

  /* Divisores finos de 1px y superficies sutiles */
  aside, nav, .sidebar, .servers-rail, .channels-panel, .chat-panel, main {
    border-radius: 0 !important;
    box-shadow: none !important;
    margin: 0 !important;
  }

  /* Empty state elegante en el centro del chat */
  #rdarEmptyState {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 32px;
    pointer-events: none;
    z-index: 2;
  }
  #rdarEmptyState.hidden { display: none; }
  .rdar-es-card {
    pointer-events: auto;
    max-width: 380px;
    padding: 28px 24px;
    border: 1px solid var(--rdar-border);
    border-radius: 14px;
    background: rgba(14, 14, 17, 0.85);
    backdrop-filter: blur(8px);
  }
  .rdar-es-badge {
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: rgba(112, 42, 58, 0.22);
    border: 1px solid rgba(112, 42, 58, 0.5);
    color: #f4f4f6;
    font-weight: 800;
    font-size: 18px;
    display: grid;
    place-items: center;
    margin: 0 auto 14px;
  }
  .rdar-es-title {
    color: #f4f4f6;
    font-size: 17px;
    font-weight: 700;
    margin: 0 0 6px;
  }
  .rdar-es-sub {
    color: #a1a1aa;
    font-size: 13px;
    line-height: 1.5;
    margin: 0 0 18px;
  }
  .rdar-es-actions {
    display: flex;
    gap: 8px;
    justify-content: center;
    flex-wrap: wrap;
  }
  .rdar-es-btn {
    padding: 8px 14px;
    border-radius: 8px;
    border: 1px solid rgba(255,255,255,0.12);
    background: #18181c;
    color: #f4f4f6;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.15s, border-color 0.15s;
  }
  .rdar-es-btn:hover { background: #222228; border-color: rgba(255,255,255,0.22); }
  .rdar-es-btn.primary { background: var(--rdar-accent); border-color: #8c3549; }
  .rdar-es-btn.primary:hover { background: #853145; }

  /* Footer unificado en la columna de canales */
  #rdarProfileDock {
    margin-top: auto;
    border-top: 1px solid var(--rdar-border);
    background: #0b0b0e;
    padding: 10px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  /* Ocultar contadores en cero */
  .rdar-zero-hidden { display: none !important; }
</style>
"""

shell_js = """
<script id="rdar-unified-shell-script">
(() => {
  // 1. Barra de título global arriba a la izquierda de toda la app
  if (!document.getElementById('rdarTopTitlebar')) {
    const bar = document.createElement('div');
    bar.id = 'rdarTopTitlebar';
    bar.innerHTML = `
      <span class="rdar-win-dot r"></span>
      <span class="rdar-win-dot y"></span>
      <span class="rdar-win-dot g"></span>
      <span class="rdar-win-title">RDAR</span>
    `;
    document.body.prepend(bar);
  }

  // 2. Ocultar contadores "0" y los puntos de ventana viejos dentro de la columna de canales
  const cleanChannelsUI = () => {
    document.querySelectorAll('span, div, small').forEach((el) => {
      if (el.children.length === 0 && el.textContent?.trim() === '0') {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.width < 32 && r.height < 26) {
          el.classList.add('rdar-zero-hidden');
        }
      }
    });

    // Ocultar iconos de papelera expuestos en la cabecera de canales
    document.querySelectorAll('button, svg').forEach((el) => {
      const label = (el.getAttribute('title') || el.getAttribute('aria-label') || '').toLowerCase();
      if (label.includes('borrar') || label.includes('eliminar') || label.includes('delete') || label.includes('trash')) {
        el.style.opacity = '0.25';
        el.title = 'Eliminación protegida (haz clic para confirmar)';
      }
    });
  };

  // 3. Empty state en la zona central de mensajes si no hay mensajes
  const ensureEmptyState = () => {
    const input = document.querySelector('input[placeholder*="mensaje"], textarea[placeholder*="mensaje"]');
    if (!input) return;
    const chatContainer = input.closest('main, section') || input.parentElement?.parentElement;
    if (!chatContainer) return;

    if (getComputedStyle(chatContainer).position === 'static') {
      chatContainer.style.position = 'relative';
    }

    let es = document.getElementById('rdarEmptyState');
    if (!es) {
      es = document.createElement('div');
      es.id = 'rdarEmptyState';
      es.innerHTML = `
        <div class="rdar-es-card">
          <div class="rdar-es-badge">#</div>
          <h3 class="rdar-es-title">Bienvenido a #general</h3>
          <p class="rdar-es-sub">Este es el inicio del canal principal de RDAR. Escribe el primer mensaje, abre el mapa local o invita a tu gente.</p>
          <div class="rdar-es-actions">
            <button type="button" class="rdar-es-btn primary" id="rdarEsMapBtn">Abrir Mapa</button>
            <button type="button" class="rdar-es-btn" id="rdarEsDmBtn">Abrir DMs</button>
            <button type="button" class="rdar-es-btn" id="rdarEsFocusBtn">Escribir</button>
          </div>
        </div>
      `;
      chatContainer.appendChild(es);

      document.getElementById('rdarEsMapBtn')?.addEventListener('click', () => {
        const mapBtn = Array.from(document.querySelectorAll('button')).find(b => b.textContent?.includes('Mapa'));
        mapBtn?.click();
      });
      document.getElementById('rdarEsDmBtn')?.addEventListener('click', () => {
        document.getElementById('rdarDmRailBtn')?.click();
      });
      document.getElementById('rdarEsFocusBtn')?.addEventListener('click', () => input.focus());
    }

    // Ocultar empty state si ya hay mensajes renderizados
    const msgNodes = chatContainer.querySelectorAll('.msg, .message, [data-msg]');
    es.classList.toggle('hidden', msgNodes.length > 0);
  };

  cleanChannelsUI();
  ensureEmptyState();

  const obs = new MutationObserver(() => {
    cleanChannelsUI();
    ensureEmptyState();
  });
  obs.observe(document.body, { childList: true, subtree: true });
})();
</script>
"""

html = orig
if "</head>" in html and "rdar-unified-shell-style" not in html:
    html = html.replace("</head>", shell_css + "\n</head>", 1)
if "</body>" in html and "rdar-unified-shell-script" not in html:
    html = html.replace("</body>", shell_js + "\n</body>", 1)

html_path.write_text(html, encoding="utf-8")
print("OK: shell unificado aplicado (backup en static/index.html.shell.bak)")