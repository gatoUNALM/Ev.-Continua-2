# Precios y desempleo de Lima: API del BCRP (BCRPData). No pide llave.
# La url es: BASE / CODIGO / json / fecha_desde / fecha_hasta   (fechas AAAA-M)
# Lista de todas las series: https://estadisticas.bcrp.gob.pe/estadisticas/series/metadata
from common import descargar

BASE = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api"
DESDE, HASTA = "2010-1", "2026-12"

# codigo de la serie: nombre que le ponemos al archivo
SERIES = {
    "PN01271PM": "ipc_lima_var_mensual",
    "PN38705PM": "ipc_lima_indice_dic2021",
    "PN01313PM": "ipc_alimentos_bebidas_lima_var_mensual",
    "PN38063GM": "desempleo_lima_promedio_movil_3m",
}


def main():
    print("== BCRPData (API) ==")
    for codigo, nombre in SERIES.items():
        url = f"{BASE}/{codigo}/json/{DESDE}/{HASTA}"
        # empieza_con=b"{" es para ver que si sea un json y no una pagina de error
        descargar(url, "bcrp", f"{codigo}_{nombre}.json", "BCRPData", empieza_con=b"{", forzar=True)


if __name__ == "__main__":
    main()
