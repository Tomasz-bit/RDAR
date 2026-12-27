from pathlib import Path

html_path = Path("static/index.html")
text = html_path.read_text(encoding="utf-8")

replacements = [
    ("const MAX_BYTES = 5 * 1024 * 1024; // 5 MB", "const MAX_BYTES = 10 * 1024 * 1024; // 10 MB"),
    ("Adjuntar archivo (máx. 5 MB)", "Adjuntar archivo (máx. 10 MB)"),
    ("El máximo actual es 5 MB", "El máximo actual es 10 MB"),
]

changed = False
for old, new in replacements:
    if old in text:
        text = text.replace(old, new)
        changed = True

if changed:
    html_path.write_text(text, encoding="utf-8")
    print("OK: Límite subido a 10 MB en static/index.html.")
else:
    print("No se encontró el texto de 5 MB (puede que ya esté cambiado).")
