"""Extrae del informe del INEI el Cuadro 5.3: niveles de empleo y desempleo por departamento (2022 y 2023).

Cada fila del cuadro trae 10 números: los 5 de 2022 y los 5 de 2023.
    PEA (siempre 100) | Total de ocupados | Empleo adecuado | Subempleo | Desocupados
La 'tasa de desempleo' es la columna de Desocupados.
"""
import re
import pandas as pd
from utilidades import RAW, PROCESADO, nombre_departamento, normalizar

PAGINA = 90  # página del PDF donde está el Cuadro 5.3 (la 207 es otro cuadro con el mismo número)
COLUMNAS = ["pea", "ocupados_pct", "empleo_adecuado_pct", "subempleo_pct", "desempleo_pct"]


def clasificar(nombre):
    """Devuelve (unidad, tipo). El INEI junta Lima Metropolitana con el Callao en una sola fila."""
    clave = normalizar(nombre)
    if clave == "total":
        return "Perú", "nacional"
    if clave in ("urbana", "rural"):
        return nombre.strip(), "area"
    if "metrop" in clave:                       # 'Lima Metrop./Prov. Const. Callao'
        return "Lima Metropolitana y Callao", "departamento"
    if clave == "lima":                         # 'Lima 2/' = las provincias del departamento de Lima
        return "Lima Provincias", "departamento"
    departamento = nombre_departamento(nombre)
    return (departamento, "departamento") if departamento else (None, None)


def main():
    paginas = (RAW / "inei_empleo" / "inei_mercado_laboral_departamental_2022-2023.txt").read_text(
        encoding="utf-8", errors="ignore").split("\f")
    filas = []
    for linea in paginas[PAGINA - 1].split("\n"):
        linea = re.sub(r"\b[12]/", "", linea.strip())            # quitamos notas al pie "1/" y "2/"
        m = re.match(r"^([^\d]+?)\s+(\d.*)$", linea)             # nombre + el resto de la fila
        if not m:
            continue
        unidad, tipo = clasificar(m.group(1))
        numeros = [float(x.replace(",", ".")) for x in re.findall(r"\d+,\d+", m.group(2))]
        if unidad is None or len(numeros) != 10:
            continue
        for i, anio in enumerate((2022, 2023)):                  # primeros 5 = 2022, siguientes 5 = 2023
            fila = {"unidad": unidad, "tipo": tipo, "anio": anio}
            fila.update(dict(zip(COLUMNAS, numeros[i * 5:(i + 1) * 5])))
            filas.append(fila)

    tabla = pd.DataFrame(filas).drop(columns="pea")             # la PEA siempre es 100, no aporta
    tabla.to_csv(PROCESADO / "desempleo_departamento_2022_2023.csv", index=False)
    print(f"desempleo_departamento_2022_2023.csv: {len(tabla)} filas, {tabla.unidad.nunique()} unidades (esperado 28 x 2 = 56)")

    # Pruebas de cordura con lo que dice el propio informe
    total = tabla[tabla.unidad == "Perú"].set_index("anio").desempleo_pct
    print(f"Desempleo nacional: 2022 = {total[2022]} (informe: 4,7) | 2023 = {total[2023]} (informe: 5,4)")
    suma = (tabla.ocupados_pct + tabla.desempleo_pct).round(1)
    print("Filas donde ocupados + desocupados no suma 100 (±0,2):", int(((suma - 100).abs() > 0.2).sum()))


if __name__ == "__main__":
    main()
