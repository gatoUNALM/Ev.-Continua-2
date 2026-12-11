"""Extrae las viviendas afectadas por departamento (INDECI, marzo 2026, página 17)."""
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

    # Amazonas no aparece en el texto. Lo agregamos por diferencia, MARCADO para revisarlo en el PDF.
    faltan = set(DEPARTAMENTOS) - set(tabla.departamento)
    if faltan == {"Amazonas"}:
        tabla.loc[len(tabla)] = ["Amazonas", TOTAL_PDF - suma, "por diferencia con el total (verificar en el PDF)"]
    else:
        print("Atención: faltan", faltan)
    tabla = tabla.sort_values("departamento")
    tabla.to_csv(PROCESADO / "indeci_viviendas_afectadas.csv", index=False)
    print(f"indeci_viviendas_afectadas.csv: {len(tabla)} filas")


if __name__ == "__main__":
    main()
