# Lluvia: PISCOp v3.0 (SENAMHI), que esta subido en Figshare como archivo NetCDF (.nc).
# Primero le preguntamos a la API de Figshare cuales son los archivos y de ahi bajamos.
# Va de enero 1981 a diciembre 2025 (no tiene 2026).
import requests

from common import HEADERS, descargar

ARTICULO = "https://api.figshare.com/v2/articles/32411886"
QUEREMOS = {"PISCOp_m.nc", "readme.txt"}  # el diario (PISCOp_d.nc) pesa 1.5 GB, ese no


def main():
    print("== Lluvia: PISCOp v3.0 (Figshare) ==")
    info = requests.get(ARTICULO, headers=HEADERS, timeout=60).json()
    for archivo in info["files"]:
        if archivo["name"] in QUEREMOS:
            descargar(archivo["download_url"], "piscop", archivo["name"], "PISCOp (Figshare)")


if __name__ == "__main__":
    main()
