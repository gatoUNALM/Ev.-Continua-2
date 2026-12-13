import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "analisis" / "resultados"

vivienda = pd.read_csv(
    DATA_DIR / "corte_2026_departamento.csv"
)

# Ranking de viviendas afectadas
ranking = vivienda.dropna(
    subset=["viviendas_afectadas"]
).copy()

total = ranking["viviendas_afectadas"].sum()

ranking["participacion_pct"] = (
    ranking["viviendas_afectadas"] / total * 100
).round(2)

ranking = ranking.sort_values(
    "viviendas_afectadas", ascending=False
)

print("\nTOTAL DE VIVIENDAS AFECTADAS REGISTRADAS:", int(total))

print("\nRANKING DE VIVIENDAS AFECTADAS")
print(ranking[[
    "departamento",
    "viviendas_afectadas",
    "participacion_pct"
]].to_string(index=False))

# Clasificacion de prioridad economica
prioridad = ranking.copy()

mediana_pobreza = prioridad["pobreza_2025"].median()
mediana_vivienda = prioridad["viviendas_afectadas"].median()

def clasificar(fila):
    pobreza_alta = fila["pobreza_2025"] >= mediana_pobreza
    danios_altos = fila["viviendas_afectadas"] >= mediana_vivienda

    if pobreza_alta and danios_altos:
        return "Prioridad alta"
    elif danios_altos:
        return "Atencion por danos"
    elif pobreza_alta:
        return "Vulnerabilidad previa"
    else:
        return "Prioridad menor"

prioridad["prioridad"] = prioridad.apply(clasificar, axis=1)

print("\nMEDIANA DE POBREZA:", mediana_pobreza)
print("MEDIANA DE VIVIENDAS:", mediana_vivienda)

print("\nCLASIFICACION REGIONAL")
print(prioridad[[
    "departamento",
    "pobreza_2025",
    "viviendas_afectadas",
    "prioridad"
]].to_string(index=False))

# Exportar resultados
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ranking.to_csv(
    OUTPUT_DIR / "viviendas_afectadas.csv",
    index=False,
    encoding="utf-8-sig"
)

prioridad.to_csv(
    OUTPUT_DIR / "viviendas_prioridad.csv",
    index=False,
    encoding="utf-8-sig"
)