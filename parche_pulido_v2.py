from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")
html_path.with_suffix(".html.pre_v2.bak").write_text(text, encoding="utf-8")

css_v2 = """
    /* --- PARCHE PULIDO V2 (DROPDOWN CUSTOM + SIDEBAR COMPACTA + FIX WRAPPING) --- */
    /* 1. Ocultar select nativo y estilizar dropdown custom de Zona */
    #zoneSelect { display: none !important; }
    .custom-zone-wrap { position: relative; }
    .custom-zone-btn {
      background: var(--surface-2); border: 1px solid var(--border); color: var(--text);
      padding: 7px 12px; border-radius: var(--radius-ctrl); font-size: 12px; font-weight: 600;
      cursor: pointer; display: inline-flex; align-items: center; gap: 8px; white-space: nowrap;
    }
    .custom-zone-btn:hover { border-color: var(--border-strong); background: var(--surface-3); }
    .custom-zone-menu {
      position: absolute; top: calc(100% + 6px); right: 0; min-width: 170px;
      background: var(--bg-sidebar); border: 1px solid var(--border-strong);
      border-radius: var(--radius-ctrl); padding: 4px; display: none; flex-direction: column;
      gap: 2px; z-index: 4000;
    }
    .custom-zone-menu.open { display: flex; }
    .custom-zone-item {
      background: transparent; border: none; color: var(--text); text-align: left;
      padding: 7px 10px; border-radius: 7px; font-size: 12px; cursor: pointer;
    }
    .custom-zone-item:hover { background: var(--surface-3); }
    .custom-zone-item.active { background: var(--accent); color: var(--accent-text); font-weight: 600; }

    /* 2. Sidebar MD: ocultar CANALES en modo DM y quitar iconos morados */
    body.in-dm-mode #sidebar .section-label:has(#addChannelBtn) { display: none !important; }

    /* 3. Pie izquierdo compacto en 1 sola barra + texto discreto */
    #sidebar-voice-dock { gap: 6px !important; padding-top: 8px !important; }
    .compact-voice-row {
      display: flex; align-items: center; gap: 4px;
      background: var(--surface-2); border: 1px solid var(--border);
      border-radius: var(--radius-ctrl); padding: 4px;
    }
    #rdarVoiceToggle {
      flex: 1 !important; width: auto !important; border: none !important;
      background: transparent !important; padding: 6px 8px !important;
      font-size: 12px !important; justify-content: flex-start !important;
    }
    #rdarVoiceToggle:hover { background: var(--surface-3) !important; border-radius: 7px; }
    .audio-mini-bar {
      display: contents !important;
    }
    .audio-mini-btn {
      flex: 0 0 28px !important; width: 28px !important; height: 28px !important;
      font-size: 12.5px !important; color: var(--muted) !important;
    }
    .audio-mini-btn:hover { color: var(--text) !important; background: var(--surface-3) !important; }
    .limit-badge {
      background: transparent !important; border: none !important;
      padding: 2px 6px !important; font-size: 11px !important; opacity: 0.7;
    }

    /* 4. Buscador: evitar que ⌘K se pegue al placeholder */
    .search-box { padding-right: 10px !important; }
    .search-box input { min-width: 0; }

    /* 5. Fix wrapping de mensajes cortos en el chat */
    .msg-line {
      word-break: normal !important;
      overflow-wrap: break-word !important;
      white-space: pre-wrap !important;
      min-width: 0;
    }
    .msg-line-row { min-width: 0; }
    .fr-feedback { font-size: 12px; font-weight: 600; min-height: 18px; }
"""

if "/* --- PARCHE PULIDO V2" not in text:
    text = text.replace("</style>", css_v2 + "\n  </style>", 1)

js_v2 = """
  <script>
    (() => {
      // 1. Dropdown custom para #zoneSelect
      const nativeSel = document.getElementById('zoneSelect');
      if (nativeSel && !document.getElementById('customZoneWrap')) {
        const wrap = document.createElement('div');
        wrap.className = 'custom-zone-wrap';
        wrap.id = 'customZoneWrap';

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'custom-zone-btn';

        const menu = document.createElement('div');
        menu.className = 'custom-zone-menu';

        const renderMenu = () => {
          btn.textContent = (nativeSel.selectedOptions[0]?.textContent || 'Zona oculta') + ' ▾';
          menu.innerHTML = '';
          Array.from(nativeSel.options).forEach((opt, idx) => {
            const item = document.createElement('button');
            item.type = 'button';
            item.className = 'custom-zone-item' + (idx === nativeSel.selectedIndex ? ' active' : '');
            item.textContent = opt.textContent;
            item.onclick = () => {
              nativeSel.selectedIndex = idx;
              nativeSel.dispatchEvent(new Event('change'));
              menu.classList.remove('open');
              renderMenu();
            };
            menu.appendChild(item);
          });
        };

        btn.onclick = (e) => { e.stopPropagation(); menu.classList.toggle('open'); };
        document.addEventListener('click', () => menu.classList.remove('open'));
        nativeSel.parentNode.insertBefore(wrap, nativeSel);
        wrap.append(btn, menu);
        renderMenu();
      }

      // 2. Fusionar Voz & DM + controles de audio en 1 sola fila compacta
      const dock = document.getElementById('sidebar-voice-dock');
      const vToggle = document.getElementById('rdarVoiceToggle');
      const miniBar = document.getElementById('audioMiniBar');
      if (dock && vToggle && miniBar && !document.getElementById('compactVoiceRow')) {
        const row = document.createElement('div');
        row.className = 'compact-voice-row';
        row.id = 'compactVoiceRow';
        dock.insertBefore(row, dock.firstChild);
        row.appendChild(vToggle);
        row.appendChild(miniBar);
      }

      // 3. Ocultar "CANALES" en modo DM y quitar emoji morado de "Amigos"
      const syncDmClass = () => {
        const isDm = document.getElementById('activeServerTitle')?.textContent === 'Mensajes';
        document.body.classList.toggle('in-dm-mode', isDm);
        document.querySelectorAll('#channels-list .chan-btn span').forEach(sp => {
          if (sp.textContent.includes('Amigos')) sp.textContent = 'Amigos';
        });
      };
      setInterval(syncDmClass, 250);

      // 4. Placeholder del buscador limpio (sin ⌘K pegado)
      const sInp = document.getElementById('channelSearch');
      if (sInp) {
        const obs = new MutationObserver(() => {
          if (sInp.placeholder.includes('(⌘K)')) sInp.placeholder = 'Buscar amigos o chats...';
        });
        obs.observe(sInp, { attributes: true, attributeFilter: ['placeholder'] });
      }
    })();
  </script>
"""

if "customZoneWrap" not in text:
    text = text.replace("</body>", js_v2 + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("Listo. Parche V2 aplicado en static/index.html.")
