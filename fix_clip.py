from pathlib import Path

html_path = Path("static/index.html")
text = html_path.read_text(encoding="utf-8")

# Script de rescate para inyectar el clip justo al lado del input "Escribe un mensaje..."
fix_clip_js = """
  <script>
    (() => {
      const MAX_BYTES = 10 * 1024 * 1024;
      const forceAttachBtn = () => {
        if (document.getElementById('rdarAttachBtn')) return;
        const input =
          document.getElementById('messageInput') ||
          document.querySelector('input[placeholder*="Escribe un mensaje"]') ||
          document.querySelector('.composer input[type="text"], .composer textarea, #chatForm input, #chatForm textarea');
        if (!input || !input.parentNode) return;

        const form = input.closest('form') || input.parentNode;

        const fileInp = document.createElement('input');
        fileInp.type = 'file';
        fileInp.id = 'rdarFileInput';
        fileInp.style.display = 'none';

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.id = 'rdarAttachBtn';
        btn.className = 'attach-btn';
        btn.title = 'Adjuntar archivo (máx. 10 MB)';
        btn.style.cssText = 'width:34px;height:34px;min-width:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:10px;border:1px solid transparent;background:transparent;color:var(--text);cursor:pointer;opacity:0.75;flex-shrink:0;';
        btn.onmouseenter = () => { btn.style.opacity = '1'; btn.style.background = 'var(--surface-3)'; btn.style.borderColor = 'var(--border-strong)'; };
        btn.onmouseleave = () => { btn.style.opacity = '0.75'; btn.style.background = 'transparent'; btn.style.borderColor = 'transparent'; };
        btn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"/></svg>`;

        btn.onclick = () => fileInp.click();
        fileInp.onchange = () => {
          const file = fileInp.files?.[0];
          fileInp.value = '';
          if (!file) return;
          if (file.size > MAX_BYTES) {
            if (typeof rdarToast === 'function') rdarToast('Archivo muy grande', 'El máximo actual es 10 MB', 'error', 3500);
            return;
          }
          const reader = new FileReader();
          reader.onload = () => {
            const payload = JSON.stringify({
              __rdar_file: true,
              name: file.name,
              size: file.size,
              mime: file.type || 'application/octet-stream',
              data: reader.result
            });
            const prev = input.value;
            input.value = payload;
            form.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
            input.value = prev;
            if (typeof rdarToast === 'function') rdarToast('Archivo enviado', file.name, 'success', 2200);
          };
          reader.readAsDataURL(file);
        };

        input.parentNode.insertBefore(btn, input);
        input.parentNode.appendChild(fileInp);
      };

      forceAttachBtn();
      setInterval(forceAttachBtn, 300);
    })();
  </script>
"""

if "forceAttachBtn" not in text:
    text = text.replace("</body>", fix_clip_js + "\n</body>", 1)
    html_path.write_text(text, encoding="utf-8")
    print("OK: Clip forzado junto al input de mensaje.")
else:
    print("Ya estaba aplicado forceAttachBtn.")
