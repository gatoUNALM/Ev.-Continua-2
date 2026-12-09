# Clima: ICEN (IGP) y ONI (NOAA, de respaldo).
# Son dos txt, se bajan directo.
from common import descargar

FUENTES = [
    ("ICEN", "http://met.igp.gob.pe/datos/ICEN.txt", "icen.txt"),
    ("ONI", "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", "oni.txt"),
]


def main():
    print("== Clima: ICEN y ONI ==")
    for fuente, url, nombre in FUENTES:
        # se actualizan cada mes, por eso se vuelven a bajar siempre (forzar=True)
        descargar(url, "clima", nombre, fuente, forzar=True)


if __name__ == "__main__":
    main()
