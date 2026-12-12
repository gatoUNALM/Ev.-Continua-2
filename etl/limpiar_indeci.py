"""Extrae las viviendas afectadas por departamento (INDECI, marzo 2026, página 17).

El gráfico trae 24 departamentos; Amazonas no aparece y queda vacío."""
import re
import pandas as pd
from utilidades import RAW, PROCESADO, nombre_departamento, DEPARTAMENTOS

TOTAL_PDF = 86952  # el total que dice el propio PDF


def main():
    paginas = (RAW / "indeci" / "indeci_vivienda_2026-03-17.txt").read_text(
        encoding="utf-8", errors="ignore").split("\f")
    texto = paginas[16]                                  # página 17 (se cuenta desde 0)
    texto = texto.replace("86,952", "").replace("VIVIENDAS", "").replace("AFECTADAS", "")
    filas = []
    for linea in texto.split("\n"):
        m = re.match(r"^\s*([A-ZÁÉÍÓÚÑ ]+?)\s+(\d+)\s*$", linea)   # "PIURA   10803"
        if m and nombre_departamento(m.group(1)):
            filas.append({"departamento": nombre_departamento(m.group(1)),
                          "viviendas_afectadas": int(m.group(2)), "origen": "texto del PDF"})
    tabla = pd.DataFrame(filas)
    suma = tabla.viviendas_afectadas.sum()
    print(f"Se leyeron {len(tabla)} departamentos; suma = {suma:,} (el PDF dice {TOTAL_PDF:,})")

    # Amazonas no aparece en el gráfico del PDF. Lo dejamos VACÍO: no inventamos un valor.
    # (Si todo el total fuera de Amazonas serían 410 viviendas, pero eso es solo una suposición.)
    faltan = set(DEPARTAMENTOS) - set(tabla.departamento)
    tabla["viviendas_afectadas"] = tabla["viviendas_afectadas"].astype("Int64")   # permite celdas vacías
    if faltan == {"Amazonas"}:
        tabla.loc[len(tabla)] = ["Amazonas", pd.NA,
                                 f"no aparece en el PDF (el total publicado supera la suma en {TOTAL_PDF - suma})"]
    else:
        print("Atención: faltan", faltan)
    tabla = tabla.sort_values("departamento")
    tabla.to_csv(PROCESADO / "indeci_viviendas_afectadas.csv", index=False)
    print(f"indeci_viviendas_afectadas.csv: {len(tabla)} filas")


if __name__ == "__main__":
    main()
