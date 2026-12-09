# INEI: informe mensual de precios (IPC de las ciudades). Un PDF por mes.
#
# Los PDF tienen nombres distintos cada mes (no hay un patron), asi que en vez de
# adivinar el link leemos la pagina del listado del INEI. Esa pagina tiene una tabla
# y cada fila trae el link del PDF. Hay una pagina por año.
#
# OJO: el informe "Nº 12 - Diciembre" sale el 1 de diciembre pero habla de los
# precios de NOVIEMBRE. Por eso al guardar el archivo usamos el mes de los datos
# (mes de publicacion menos 1).
#
# Uso:  python inei_precios.py          -> 2017 y 2026
#       python inei_precios.py 2023     -> solo ese año
import re
import sys

from common import descargar, obtener_html, pdf_a_texto

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "setiembre", "octubre", "noviembre", "diciembre"]
LISTADO = "https://www.inei.gob.pe/biblioteca-virtual/boletines/informe-de-precios"
INEI = "https://www.inei.gob.pe"
ANIOS_POR_DEFECTO = [2017, 2026]  # 2017 fue el Niño Costero, sirve para comparar

# cada fila de la tabla tiene rel="/media/...pdf", luego la fecha y luego el nombre
FILA = re.compile(r'<tr[^>]*rel="([^"]+\.pdf)"[^>]*>\s*<td[^>]*>\s*(\d\d)/(\d\d)/(\d{4})\s*</td>\s*<td>([^<]+)</td>')


def informes_del_anio(anio):
    # devuelve una lista de (año_datos, mes_datos, url) recorriendo las paginas del listado
    encontrados = []
    pagina = 1
    while True:
        html = obtener_html(f"{LISTADO}/{anio}/{pagina}/")
        filas = FILA.findall(html)
        if not filas:
            break
        for rel, dia, mes, anio_pub, nombre in filas:
            anio_datos, mes_datos = int(anio_pub), int(mes) - 1
            if mes_datos == 0:  # el informe de enero habla de diciembre del año anterior
                anio_datos, mes_datos = anio_datos - 1, 12
            encontrados.append((anio_datos, mes_datos, INEI + rel))
        # la pagina dice "Resultado 11 de 12 de 12" cuando ya es la ultima
        m = re.search(r"Resultado (\d+) de (\d+) de (\d+)", html)
        if not m or int(m.group(2)) >= int(m.group(3)):
            break
        pagina += 1
    return encontrados


def revisar_mes(txt, anio, mes):
    # el informe mas nuevo usa un link generico (boletin-de-precios.pdf) que cambia cada mes,
    # asi que revisamos que el texto hable del mes que dice el nombre del archivo
    texto = open(txt, encoding="utf-8", errors="replace").read()
    m = re.search(r"[Ee]n (?:el )?mes de (\w+)(?: de| del)?\s*(\d{4})?", texto)
    if not m:
        print(f"  AVISO: no pude comprobar el mes de {txt.name}, revisalo a mano")
        return
    mes_pdf = "setiembre" if m.group(1).lower() == "septiembre" else m.group(1).lower()
    anio_pdf = int(m.group(2)) if m.group(2) else anio  # a veces no pone el año al lado
    if mes_pdf != MESES[mes - 1] or anio_pdf != anio:
        print(f"  AVISO: {txt.name} habla de {m.group(1)} {anio_pdf}, no de {MESES[mes - 1]} {anio}")


def main(anios=None):
    print("== INEI: informe mensual de precios ==")
    for anio in anios or ANIOS_POR_DEFECTO:
        print(f" año {anio}")
        for anio_datos, mes_datos, url in informes_del_anio(anio):
            nombre = f"inei_precios_{anio_datos}-{mes_datos:02d}.pdf"
            ruta = descargar(url, "inei_precios", nombre, "INEI informe de precios", empieza_con=b"%PDF")
            if ruta:
                # con pdfplumber porque la tabla de ciudades de 2017 sale mal con pdftotext
                txt = pdf_a_texto(ruta, motor="pdfplumber")
                revisar_mes(txt, anio_datos, mes_datos)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or None)
