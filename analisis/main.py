import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

modulos = [
    "empleo.py",
    "precios.py",
    "familias.py",
    "vivienda.py"
]

for modulo in modulos:
    print(f"\nEjecutando {modulo}...", flush=True)

    subprocess.run(
        [sys.executable, str(BASE_DIR / modulo)],
        check=True
    )

print("\nAnalisis economico finalizado correctamente.")