import subprocess
import sys
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

parser = argparse.ArgumentParser()

parser.add_argument(
    "--modo",
    choices=["completo", "procesamiento", "analisis"],
    default="analisis"
)

args = parser.parse_args()

etapas = [
    ("Extraccion", "extraccion/run_all.py"),
    ("Procesamiento", "etl/run_etl.py"),
    ("Analisis economico", "analisis/main.py"),
    ("Visualizacion", "visualizacion/graficos.py")
]

inicio = {
    "completo": 0,
    "procesamiento": 1,
    "analisis": 2
}

for nombre, archivo in etapas[inicio[args.modo]:]:

    print(f"\n=== {nombre.upper()} ===", flush=True)

    subprocess.run(
        [sys.executable, str(BASE_DIR / archivo)],
        cwd=BASE_DIR,
        check=True
    )

print("\nPipeline finalizado correctamente.")