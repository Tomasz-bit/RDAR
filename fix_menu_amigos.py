from pathlib import Path
import re

html_path = Path("static/index.html")
text = html_path.read_text(encoding="utf-8")

# 1. Asegurar CSS del menú contextual
menu_css = """
    /* --- MENU CONTEXTUAL CUSTOM PARA AMIGOS (...) --- */
    .fr-more-wrap { position: relative; display: inline-flex; }
    .fr-more-menu {
      position: absolute; top: calc(100% + 6px); right: 0; min-width: 165px;
      background: var(--bg-sidebar); border: 1px solid var(--border-strong);
      border-radius: var(--radius-ctrl); padding: 4px;
      display: none; flex-direction: column; gap: 2px; z-index: 4500;
      box-shadow: 0 8px 24px rgba(0,0,0,0.18);
    }
    .fr-more-menu.open { display: flex; }
    .fr-more-item {
      background: transparent; border: none; color: var(--text); text-align: left;
      padding: 7px 10px; border-radius: 7px; font-size: 12px; font-weight: 500;
      cursor: pointer; white-space: nowrap;
    }
    .fr-more-item:hover { background: var(--surface-3); }
    .fr-more-item.danger { color: #f87171; }
    .fr-more-item.danger:hover { background: rgba(248,113,113,0.12); }
"""
if "/* --- MENU CONTEXTUAL CUSTOM PARA AMIGOS" not in text:
    text = text.replace("</style>", menu_css + "\n  </style>", 1)

# 2. Reemplazo con regex (no depende de espacios ni saltos de línea)
pattern = r"const moreBtn = document\.createElement\('button'\);.*?acts\.append\(dmBtn, callBtn, moreBtn\);"

new_more = """const moreWrap = document.createElement('div');
            moreWrap.className = 'fr-more-wrap';
            const moreBtn = document.createElement('button');
            moreBtn.className = 'icon-btn'; moreBtn.title = 'Más opciones'; moreBtn.textContent = '⋯';
            const menu = document.createElement('div');
            menu.className = 'fr-more-menu';

            const copyItem = document.createElement('button');
            copyItem.type = 'button'; copyItem.className = 'fr-more-item';
            copyItem.textContent = 'Copiar @usuario';
            copyItem.onclick = (e) => {
              e.stopPropagation();
              navigator.clipboard?.writeText('@' + f.name);
              menu.classList.remove('open');
            };

            const delItem = document.createElement('button');
            delItem.type = 'button'; delItem.className = 'fr-more-item danger';
            delItem.textContent = 'Eliminar amigo';
            delItem.onclick = (e) => {
              e.stopPropagation();
              friends = friends.filter(x => x.name !== f.name);
              openDms = openDms.filter(x => x !== f.name);
              saveSocial(); renderFriendsList(); renderSocialShell();
            };

            const blkItem = document.createElement('button');
            blkItem.type = 'button'; blkItem.className = 'fr-more-item danger';
            blkItem.textContent = 'Bloquear';
            blkItem.onclick = (e) => {
              e.stopPropagation();
              friends = friends.filter(x => x.name !== f.name);
              openDms = openDms.filter(x => x !== f.name);
              saveSocial(); renderFriendsList(); renderSocialShell();
            };

            menu.append(copyItem, delItem, blkItem);
            moreBtn.onclick = (e) => {
              e.stopPropagation();
              document.querySelectorAll('.fr-more-menu.open').forEach(m => { if (m !== menu) m.classList.remove('open'); });
              menu.classList.toggle('open');
            };
            moreWrap.append(moreBtn, menu);
            acts.append(dmBtn, callBtn, moreWrap);"""

if re.search(pattern, text, flags=re.S):
    text = re.sub(pattern, new_more, text, count=1, flags=re.S)
    # Cerrar menú al hacer clic fuera
    if "document.querySelectorAll('.fr-more-menu.open')" not in text:
        text = text.replace(
            "</body>",
            "<script>document.addEventListener('click',()=>document.querySelectorAll('.fr-more-menu.open').forEach(m=>m.classList.remove('open')));</script>\n</body>",
            1,
        )
    html_path.write_text(text, encoding="utf-8")
    print("OK: prompt() eliminado y reemplazado por menú custom.")
else:
    print("ERROR: No se encontró el bloque con regex. Comprueba si 'prompt(' sigue en static/index.html.")
