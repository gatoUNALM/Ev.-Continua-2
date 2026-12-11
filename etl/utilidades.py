"""Funciones y diccionarios que usan todos los scripts del ETL."""
import re
import unicodedata
from pathlib import Path

# Carpetas del proyecto (se calculan a partir de la ubicación de este archivo)
RAIZ = Path(__file__).resolve().parent.parent
RAW = RAIZ / "data" / "raw"
PROCESADO = RAIZ / "data" / "processed"
PROCESADO.mkdir(parents=True, exist_ok=True)

# Los 24 departamentos + el Callao = 25 unidades
DEPARTAMENTOS = [
    "Amazonas", "Áncash", "Apurímac", "Arequipa", "Ayacucho", "Cajamarca",
    "Callao", "Cusco", "Huancavelica", "Huánuco", "Ica", "Junín",
    "La Libertad", "Lambayeque", "Lima", "Loreto", "Madre de Dios",
    "Moquegua", "Pasco", "Piura", "Puno", "San Martín", "Tacna",
    "Tumbes", "Ucayali",
]

# A qué departamento pertenece cada ciudad del IPC del INEI
CIUDAD_A_DEPARTAMENTO = {
    "Nacional": None,
    "Abancay": "Apurímac", "Arequipa": "Arequipa", "Ayacucho": "Ayacucho",
    "Cajamarca": "Cajamarca", "Cerro de Pasco": "Pasco",
    "Chachapoyas": "Amazonas", "Chiclayo": "Lambayeque", "Chimbote": "Áncash",
    "Cusco": "Cusco", "Huancavelica": "Huancavelica", "Huancayo": "Junín",
    "Huánuco": "Huánuco", "Huaraz": "Áncash", "Ica": "Ica", "Iquitos": "Loreto",
    "Lima Metropolitana": "Lima", "Moquegua": "Moquegua",
    "Moyobamba": "San Martín", "Piura": "Piura", "Pucallpa": "Ucayali",
    "Puerto Maldonado": "Madre de Dios", "Puno": "Puno", "Tacna": "Tacna",
    "Tarapoto": "San Martín", "Trujillo": "La Libertad", "Tumbes": "Tumbes",
}


def normalizar(texto):
    """Deja solo letras en minúscula y sin tildes: 'Ay acucho' -> 'ayacucho'.
    Así los nombres mal escritos (con espacios de más) se pueden comparar."""
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", texto.lower())


_CLAVES_DEP = {normalizar(d): d for d in DEPARTAMENTOS}
_CLAVES_CIUDAD = {normalizar(c): c for c in CIUDAD_A_DEPARTAMENTO}
_CLAVES_CIUDAD["lima"] = "Lima Metropolitana"  # en 2017 el INEI la llama solo "Lima"


def nombre_departamento(texto):
    """Devuelve el nombre oficial del departamento, o None si no lo reconoce."""
    clave = normalizar(texto)
    if "callao" in clave:  # viene como 'Prov. Const. del Callao'
        return "Callao"
    return _CLAVES_DEP.get(clave)


def nombre_ciudad(texto):
    """Devuelve el nombre oficial de la ciudad, o None si no lo reconoce."""
    return _CLAVES_CIUDAD.get(normalizar(texto))


def a_numero(texto):
    """'1 457,7' -> 1457.7  (el INEI usa coma decimal y espacio para los miles)."""
    return float(texto.replace(" ", "").replace(",", "."))
