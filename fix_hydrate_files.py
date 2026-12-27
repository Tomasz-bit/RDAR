from pathlib import Path

html_path = Path("static/index.html")
if not html_path.exists():
    raise FileNotFoundError("No encuentro static/index.html. Ejecuta esto desde la raíz del proyecto.")

text = html_path.read_text(encoding="utf-8")

# 1. Asegurar CSS de vista previa (por si no se llegó a inyectar)
file_css = """
    /* --- FIX HYDRATE FILES --- */
    .rdar-file-card {
      display: inline-flex; align-items: center; gap: 10px;
      margin-top: 4px; padding: 8px 12px; max-width: 320px;
      background: var(--surface-2); border: 1px solid var(--border);
      border-radius: 10px; color: var(--text); text-decoration: none;
    }
    .rdar-file-card:hover { background: var(--surface-3); border-color: var(--border-strong); }
    .rdar-file-meta { min-width: 0; flex: 1; }
    .rdar-file-name { font-size: 12.5px; font-weight: 600; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .rdar-file-size { font-size: 11px; color: var(--muted); }
    .rdar-chat-img {
      display: block; margin-top: 4px; max-width: min(340px, 100%); max-height: 260px;
      border-radius: 10px; border: 1px solid var(--border); cursor: pointer; object-fit: cover;
    }
    .rdar-chat-audio { display: block; margin-top: 4px; width: min(300px, 100%); height: 34px; }
"""
if "/* --- FIX HYDRATE FILES --- */" not in text:
    text = text.replace("</style>", file_css + "\n  </style>", 1)

# 2. Hidratador universal (no depende de .msg-line ni de #messages)
fix_js = """
  <script>
    (() => {
      const fmtBytes = (b) => {
        if (b < 1024) return b + ' B';
        if (b < 1024 * 1024) return (b / 1024).toFixed(1) + ' KB';
        return (b / (1024 * 1024)).toFixed(2) + ' MB';
      };

      const hydrateAnyFileNode = () => {
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
        const targets = [];
        let node;
        while ((node = walker.nextNode())) {
          const val = (node.nodeValue || '').trim();
          if (val.startsWith('{"__rdar_file":true')) {
            targets.push(node);
          }
        }
        targets.forEach(txtNode => {
          const raw = (txtNode.nodeValue || '').trim();
          try {
            const f = JSON.parse(raw);
            if (!f || !f.__rdar_file || !f.data) return;
            const parent = txtNode.parentElement;
            if (!parent || parent.dataset.fileHydrated) return;
            parent.dataset.fileHydrated = '1';
            parent.textContent = '';

            if ((f.mime || '').startsWith('image/')) {
              const img = document.createElement('img');
              img.src = f.data;
              img.alt = f.name || 'imagen';
              img.className = 'rdar-chat-img';
              img.onclick = () => window.open(f.data, '_blank');
              parent.appendChild(img);
            } else if ((f.mime || '').startsWith('audio/')) {
              const aud = document.createElement('audio');
              aud.controls = true;
              aud.src = f.data;
              aud.className = 'rdar-chat-audio';
              parent.appendChild(aud);
            } else {
              const card = document.createElement('a');
              card.href = f.data;
              card.download = f.name || 'archivo';
              card.className = 'rdar-file-card';
              card.innerHTML = `
                <svg class="rdar-ico" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><polyline points="13 2 13 9 20 9"/></svg>
                <div class="rdar-file-meta">
                  <div class="rdar-file-name"></div>
                  <div class="rdar-file-size">${fmtBytes(f.size || 0)}</div>
                </div>
              `;
              card.querySelector('.rdar-file-name').textContent = f.name || 'archivo';
              parent.appendChild(card);
            }
          } catch {}
        });
      };

      hydrateAnyFileNode();
      setInterval(hydrateAnyFileNode, 250);
    })();
  </script>
"""

if "hydrateAnyFileNode" not in text:
    text = text.replace("</body>", fix_js + "\n</body>", 1)

html_path.write_text(text, encoding="utf-8")
print("OK: Hidratador universal de archivos/imágenes/audio aplicado.")
