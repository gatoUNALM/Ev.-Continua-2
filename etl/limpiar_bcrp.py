"""Convierte los 4 JSON del BCRP (solo Lima Metropolitana) en una tabla mensual."""
import json
import pandas as pd
from utilidades import RAW, PROCESADO

MESES = {"Ene": 1, "Feb": 2, "Mar": 3, "Abr": 4, "May": 5, "Jun": 6,
         "Jul": 7, "Ago": 8, "Set": 9, "Sep": 9, "Oct": 10, "Nov": 11, "Dic": 12}

# código de la serie (inicio del nombre del archivo) -> nombre de la columna
SERIES = {
    "PN01271PM": "ipc_lima_var_mensual",
    "PN38705PM": "ipc_lima_indice",
    "PN01313PM": "ipc_alimentos_lima_var_mensual",
    "PN38063GM": "desempleo_lima_pct",
}


def leer_serie(ruta, nombre_columna):
    datos = json.load(open(ruta, encoding="utf-8"))
    filas = []
    for periodo in datos["periods"]:
        mes_texto, anio = periodo["name"].split(".")       # "Ene.2010" -> "Ene", "2010"
        valor = pd.to_numeric(periodo["values"][0], errors="coerce")  # "n.d." -> NaN
        filas.append({"fecha": pd.Timestamp(int(anio), MESES[mes_texto], 1), nombre_columna: valor})
    return pd.DataFrame(filas)


def main():
    tabla = None
    for archivo in sorted((RAW / "bcrp").glob("*.json")):
        codigo = archivo.name.split("_")[0]
        serie = leer_serie(archivo, SERIES[codigo])
        tabla = serie if tabla is None else tabla.merge(serie, on="fecha", how="outer")
    tabla = tabla.sort_values("fecha")
    tabla.to_csv(PROCESADO / "bcrp_lima_mensual.csv", index=False)
    print(f"bcrp_lima_mensual.csv: {len(tabla)} filas, de {tabla.fecha.min():%Y-%m} a {tabla.fecha.max():%Y-%m}")
    print(tabla.isna().sum().to_string())


if __name__ == "__main__":
    main()
