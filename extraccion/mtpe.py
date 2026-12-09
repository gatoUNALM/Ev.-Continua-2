# Empleo: tablas ENAHO del MTPE (archivos .xls, 2004-2022).
# Ojo que el "ambito geografico" es solo Peru total / urbano / rural, no hay departamentos.
# Entramos a la pagina de gob.pe y bajamos todos los .xls que tenga.
import re
import unicodedata
from urllib.parse import unquote

from common import descargar, obtener_html

PAGINA = ("https://www.gob.pe/institucion/mtpe/informes-publicaciones/"
          "4498124-informacion-estadistica-de-enaho-peru-ambito-geografico")


def main():
    print("== MTPE: tablas ENAHO ==")
    html = obtener_html(PAGINA).replace("&amp;", "&")
    enlaces = sorted(set(re.findall(r'href="(https://cdn\.www\.gob\.pe/[^"]+\.xls[^"]*)"', html)))
    print(f"  encontre {len(enlaces)} archivos .xls")
    for url in enlaces:
        nombre = unquote(url.split("/")[-1].split("?")[0])
        # quitamos tildes y espacios del nombre ("ámbito indicadores 2004" -> "ambito_indicadores_2004")
        # porque dan problemas en git y al escribir las rutas en el codigo
        nombre = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().replace(" ", "_")
        # los .xls viejos empiezan con estos bytes, sirve para saber que no bajo una pagina web
        descargar(url, "mtpe", nombre, "MTPE ENAHO", empieza_con=b"\xd0\xcf\x11\xe0")


if __name__ == "__main__":
    main()
