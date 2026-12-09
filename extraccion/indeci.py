# Vivienda: presentacion del INDECI en la Comision de Vivienda del Congreso (marzo 2026).
# Es un PDF de 54 paginas. Los datos por departamento estan en graficos,
# en las paginas 14 (resumen), 16 (inhabitables) y 17 (afectadas).
from common import descargar, pdf_a_texto

URL = ("https://www3.congreso.gob.pe/Docs/comisiones2025/vivienda/files/indeci/"
       "indeci-17-03-2026_vf_2.pdf")


def main():
    print("== INDECI: viviendas afectadas (marzo 2026) ==")
    ruta = descargar(URL, "indeci", "indeci_vivienda_2026-03-17.pdf", "INDECI via Congreso",
                     empieza_con=b"%PDF")
    if ruta:
        pdf_a_texto(ruta)


if __name__ == "__main__":
    main()
