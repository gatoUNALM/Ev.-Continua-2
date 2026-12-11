"""Extrae la tabla de variación del IPC por ciudad de los 24 informes mensuales del INEI."""
import re
import subprocess
from pathlib import Path
import pandas as pd
from utilidades import RAW, PROCESADO, nombre_ciudad, CIUDAD_A_DEPARTAMENTO

CORRECCIONES = Path(__file__).resolve().parent / "correcciones"  # tablas que los .txt traen rotas
TITULO = "Variación Porcentual del Índice de Precios al Consumidor Nacional y de Principales Ciudades"
NUM = r"-?\d+,\d+"  # un número con coma decimal, por ejemplo -0,05
# Una fila de la tabla: nombre de la ciudad + 2 o 3 números
FILA = re.compile(rf"^\s*([A-Za-zÁÉÍÓÚáéíóúñÑ ]+?)\s+({NUM})(?:\s+({NUM}))?(?:\s+({NUM}))?\s*$")


def leer_cuadro(lineas):
    """Busca el título de la tabla y lee las ~27 filas que vienen después."""
    for i, linea in enumerate(lineas):
        if TITULO in linea:
            filas = []
            for l in lineas[i + 1: i + 45]:
                m = FILA.match(l)
                if m:
                    filas.append(m.groups())
            if len(filas) >= 27:  # 26 ciudades + Nacional
                return filas
    return []


def leer_informe(base):
    """Plan A: el .txt del repo. Plan B: tabla guardada en etl/correcciones. Plan C: pdftotext sobre el PDF."""
    filas = leer_cuadro((base.with_suffix(".txt")).read_text(encoding="utf-8").split("\n"))
    if filas:
        return filas, "txt"
    # Plan B: la tabla de ese mes ya está guardada aparte (sacada del PDF con pdftotext -layout)
    corregido = CORRECCIONES / (base.name + ".txt")
    if corregido.exists():
        return leer_cuadro(corregido.read_text(encoding="utf-8").split("\n")), "correcciones"
    # Plan C: intentar leer el PDF directamente (requiere tener 'pdftotext' instalado)
    try:
        salida = subprocess.run(["pdftotext", "-layout", str(base.with_suffix(".pdf")), "-"],
                                capture_output=True, text=True).stdout
    except FileNotFoundError:  # pdftotext no está instalado (pasa en Windows)
        print(f"   AVISO: {base.name} necesita 'pdftotext' (poppler) y no está instalado. Se omite este informe.")
        return [], "ninguno"
    return leer_cuadro(salida.split("\n")), "pdf"


def main():
    todas = []
    for txt in sorted((RAW / "inei_precios").glob("inei_precios_*.txt")):
        anio, mes = map(int, txt.stem.replace("inei_precios_", "").split("-"))
        filas, origen = leer_informe(txt.with_suffix(""))
        print(f"{anio}-{mes:02d}: {len(filas)} filas (leído del {origen})")
        for nombre, n1, n2, n3 in filas:
            ciudad = nombre_ciudad(nombre)
            if ciudad is None:
                print("   ciudad no reconocida:", nombre)
                continue
            numeros = [float(x.replace(",", ".")) for x in (n1, n2, n3) if x is not None]
            if len(numeros) == 3:                 # mensual, acumulada del año, últimos 12 meses
                mensual, acumulada, doce = numeros
            elif mes == 12:                       # diciembre: la acumulada del año = últimos 12 meses
                mensual, acumulada, doce = numeros[0], numeros[1], numeros[1]
            else:                                 # enero: la acumulada = la mensual
                mensual, acumulada, doce = numeros[0], numeros[0], numeros[1]
            todas.append({"fecha": pd.Timestamp(anio, mes, 1), "ciudad": ciudad,
                          "departamento": CIUDAD_A_DEPARTAMENTO[ciudad],
                          "var_mensual": mensual, "var_acumulada": acumulada, "var_12m": doce})
    tabla = pd.DataFrame(todas).sort_values(["fecha", "ciudad"])
    tabla.to_csv(PROCESADO / "ipc_ciudades.csv", index=False)
    print(f"ipc_ciudades.csv: {len(tabla)} filas (esperado 24 x 27 = 648)")


if __name__ == "__main__":
    main()
