from pathlib import Path

html_path = Path("static/index.html")
text = html_path.read_text(encoding="utf-8")

# Reemplazar el emoji en la fuente por un icono SVG monocromo
old_str = "frBtn.innerHTML = '<span>👥 Amigos</span>';"
new_str = """frBtn.innerHTML = '<span style="display:inline-flex;align-items:center;gap:8px;"><svg class="rdar-ico sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>Amigos</span>';"""

if old_str in text:
    text = text.replace(old_str, new_str)
    # Quitar la línea del intervalo que borraba el span entero para que no pise el SVG
    text = text.replace(
        "if (sp.textContent.includes('Amigos')) sp.textContent = 'Amigos';",
        "// SVG monocromo ya inyectado directamente"
    )
    html_path.write_text(text, encoding="utf-8")
    print("Listo. Emoji eliminado y sustituido por SVG monocromo.")
else:
    print("No se encontró el string exacto. Revisa si ya se modificó.")
