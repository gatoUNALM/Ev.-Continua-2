"""Extrae de los anexos del informe de pobreza: incidencia de pobreza, ingreso y gasto por departamento."""
import re
import pandas as pd
from utilidades import RAW, PROCESADO, nombre_departamento, normalizar

ANIOS = list(range(2016, 2026))  # 2016 ... 2025 = 10 años
# variable -> página del PDF donde está el cuadro
PAGINAS = {"pobreza_pct": 232, "ingreso_real": 206, "gasto_real": 176}


def nombre_unidad(texto):
    """En pobreza, Lima viene partida en 'Lima Metropolitana' y 'Lima' (provincias)."""
    clave = normalizar(texto)
    if clave == "limametropolitana":
        return "Lima Metropolitana"
    if clave == "lima":
        return "Lima Provincias"
    return nombre_departamento(texto)


def enteros_con_miles(partes):
    """['1','232','985'] -> [1232, 985]. El INEI separa los miles con espacio,
    y como ningún valor es '1' solo, un '1' seguido de 3 dígitos es '1 mil algo'."""
    valores = []
    i = 0
    while i < len(partes) and len(valores) < 10:
        p = partes[i]
        if not p.isdigit():          # llegamos a los decimales (las variaciones): paramos
            break
        if p == "1" and i + 1 < len(partes) and len(partes[i + 1]) == 3 and partes[i + 1].isdigit():
            valores.append(int("1" + partes[i + 1]))
            i += 2
        else:
            valores.append(int(p))
            i += 1
    return valores


def leer_pagina(texto_pagina, variable):
    filas = []
    for linea in texto_pagina.split("\n"):
        linea = re.sub(r"\b[12]/", "", linea.strip())      # quitamos notas al pie tipo "1/" y "2/"
        m = re.match(r"^([^\d]+?)\s+(\d.*)$", linea)       # nombre + el resto de la fila
        if not m:
            continue
        unidad = nombre_unidad(m.group(1))
        if unidad is None:
            continue
        resto = m.group(2)
        if variable == "pobreza_pct":                      # porcentajes con coma decimal
            valores = [float(x.replace(",", ".")) for x in re.findall(r"-?\d+,\d+", resto)][:10]
        else:                                              # soles, con espacio para los miles
            valores = enteros_con_miles(resto.split())
        if len(valores) == 10 and unidad not in [f["unidad"] for f in filas]:
            for anio, valor in zip(ANIOS, valores):
                filas.append({"unidad": unidad, "anio": anio, variable: valor})
    return pd.DataFrame(filas)


def main():
    paginas = (RAW / "inei_pobreza" / "inei_pobreza_monetaria_2016-2025.txt").read_text(
        encoding="utf-8", errors="ignore").split("\f")
    tabla = None
    for variable, numero in PAGINAS.items():
        df = leer_pagina(paginas[numero - 1], variable)
        print(f"{variable} (pág. {numero}): {df.unidad.nunique()} unidades (esperado 26)")
        tabla = df if tabla is None else tabla.merge(df, on=["unidad", "anio"], how="outer")
    tabla = tabla.sort_values(["unidad", "anio"])
    tabla.to_csv(PROCESADO / "pobreza_departamento_anual.csv", index=False)
    print(f"pobreza_departamento_anual.csv: {len(tabla)} filas (esperado 26 x 10 = 260)")


if __name__ == "__main__":
    main()
