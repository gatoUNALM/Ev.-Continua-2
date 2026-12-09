# INEI: desempleo por departamento 2022-2023 y pobreza monetaria 2016-2025 (los dos son PDF).
import re

from common import descargar, obtener_html, pdf_a_texto

LIBRO_EMPLEO = ("https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/"
                "Est/Lib1972/libro.pdf")
PAGINA_POBREZA = ("https://www.gob.pe/en/institucion/inei/informes-publicaciones/"
                  "8087825-cifras-de-pobreza-2025")


def main():
    print("== INEI: desempleo por departamento (2022-2023) ==")
    ruta = descargar(LIBRO_EMPLEO, "inei_empleo", "inei_mercado_laboral_departamental_2022-2023.pdf",
                     "INEI mercado laboral", empieza_con=b"%PDF")
    if ruta:
        pdf_a_texto(ruta)

    print("== INEI: pobreza monetaria 2016-2025 ==")
    # el link del PDF de pobreza cambia (termina en ?v=numero), asi que lo buscamos en la pagina
    html = obtener_html(PAGINA_POBREZA)
    enlaces = re.findall(r'href="(https://cdn\.www\.gob\.pe/[^"]*informe-tecnico-de-pobreza[^"]*\.pdf[^"]*)"', html)
    if not enlaces:
        print("  no encontre el link del informe de pobreza (¿cambiaron la pagina?)")
        return
    ruta = descargar(enlaces[0].replace("&amp;", "&"), "inei_pobreza",
                     "inei_pobreza_monetaria_2016-2025.pdf", "INEI pobreza", empieza_con=b"%PDF")
    if ruta:
        pdf_a_texto(ruta)


if __name__ == "__main__":
    main()
