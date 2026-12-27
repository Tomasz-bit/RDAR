from pathlib import Path
import re
import shutil

cargo_path = Path("Cargo.toml")
orig = cargo_path.read_text(encoding="utf-8")
shutil.copy2(cargo_path, cargo_path.with_suffix(".toml.bak"))

target_line = 'jsonwebtoken = { version = "12", default-features = false, features = ["rust_crypto"] }'

pattern = re.compile(r'(?m)^jsonwebtoken\s*=.*$')
if pattern.search(orig):
    updated, count = pattern.subn(target_line, orig, count=1)
elif "[dependencies]" in orig:
    updated = orig.replace("[dependencies]", f"[dependencies]\n{target_line}", 1)
    count = 1
else:
    raise RuntimeError("No se encontró la sección [dependencies] ni la línea de jsonwebtoken en Cargo.toml")

if count != 1:
    raise RuntimeError("No se pudo actualizar jsonwebtoken en Cargo.toml")

cargo_path.write_text(updated, encoding="utf-8")
print("OK: Cargo.toml actualizado (backup en Cargo.toml.bak)")