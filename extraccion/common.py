# Funciones que usan todos los scripts.
# Aqui solo se DESCARGAN los datos tal cual, no se limpia nada.
# La limpieza la hace el compañero de ETL.
import csv
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"
MANIFIESTO = RAW / "manifiesto.csv"
HEADERS = {"User-Agent": "Mozilla/5.0 (proyecto universitario LP2)"}


def registrar(fuente, url, archivo, estado):
    # apunta cada descarga en manifiesto.csv (de donde vino, cuando, si salio bien)
    RAW.mkdir(parents=True, exist_ok=True)
    nuevo = not MANIFIESTO.exists()
    tamano = Path(archivo).stat().st_size if archivo and Path(archivo).exists() else 0
    if archivo:  # guardamos la ruta desde la carpeta del proyecto, no la de la compu de cada uno
        archivo = Path(archivo).relative_to(RAIZ).as_posix()
    with open(MANIFIESTO, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["fecha_descarga", "fuente", "url", "archivo", "bytes", "estado"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), fuente, url,
                    archivo or "", tamano, estado])


def descargar(url, carpeta, nombre, fuente, empieza_con=None, forzar=False):
    # baja la url y la guarda en data/raw/<carpeta>/<nombre>
    # devuelve la ruta, o None si fallo
    # empieza_con sirve para revisar que el archivo sea del tipo que esperamos
    # (por ejemplo b"%PDF"), porque a veces la pagina devuelve un HTML de error.
    # Primero se baja a un archivo ".part" y solo si todo salio bien se le cambia el nombre.
    # Asi si se corta el internet no queda un archivo a medias (ni se pisa el que ya estaba bien).
    destino = RAW / carpeta / nombre
    temporal = destino.with_name(destino.name + ".part")
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists() and not forzar:
        print(f"  ya estaba: {destino.name}")
        return destino
    try:
        with requests.get(url, headers=HEADERS, stream=True, timeout=120) as r:
            if r.status_code != 200:
                print(f"  error {r.status_code}: {url}")
                registrar(fuente, url, None, f"error HTTP {r.status_code}")
                return None
            primeros = b""
            with open(temporal, "wb") as f:
                for i, trozo in enumerate(r.iter_content(chunk_size=1024 * 256)):
                    if i == 0:
                        primeros = trozo[:16]
                    f.write(trozo)
        es_html = primeros.lstrip().startswith(b"<")  # ninguna de nuestras fuentes deberia ser html
        if es_html or (empieza_con and not primeros.startswith(empieza_con)):
            temporal.unlink()  # no era lo que esperabamos, lo borramos
            print(f"  no es el tipo de archivo esperado: {url}")
            registrar(fuente, url, None, "error: contenido inesperado")
            return None
        temporal.replace(destino)
        print(f"  bajado: {destino.name} ({destino.stat().st_size / 1e6:.1f} MB)")
        registrar(fuente, url, destino, "ok")
        return destino
    except requests.RequestException as e:
        temporal.unlink(missing_ok=True)  # borramos lo que quedo a medias
        print(f"  se cayo la conexion: {url} ({e})")
        registrar(fuente, url, None, f"error: {type(e).__name__}")
        return None


def obtener_html(url):
    # devuelve el html de una pagina como texto, para buscar links adentro
    r = requests.get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    return r.text


def pdf_a_texto(pdf, motor="pdftotext"):
    # guarda al lado del pdf un .txt con el texto sin tocar, para que el de ETL lo use.
    # motor="pdftotext" es rapido (hay que tenerlo instalado, si no usa pdfplumber).
    # motor="pdfplumber" es mas lento pero en algunos pdf deja las tablas mejor ordenadas
    # (ej. los informes de precios del INEI de 2017).
    pdf = Path(pdf)
    txt = pdf.with_suffix(".txt")
    if txt.exists():
        return txt
    temporal = txt.with_name(txt.name + ".part")  # igual que en descargar: si falla no queda a medias
    if motor == "pdftotext" and shutil.which("pdftotext"):
        subprocess.run(["pdftotext", "-enc", "UTF-8", "-layout", str(pdf), str(temporal)], check=True)
    else:
        import pdfplumber
        with pdfplumber.open(pdf) as doc, open(temporal, "w", encoding="utf-8") as f:
            for pagina in doc.pages:
                f.write((pagina.extract_text() or "") + "\n\f")  # \f separa las paginas
    temporal.replace(txt)
    print(f"  texto: {txt.name}")
    return txt
