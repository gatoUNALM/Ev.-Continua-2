import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "analisis" / "resultados"

familias = pd.read_csv(
    DATA_DIR / "pobreza_departamento_anual.csv"
)

# Comparar indicadores economicos
periodo = familias[familias["anio"].isin([2022, 2023])]

comparacion = periodo.pivot(
    index="unidad",
    columns="anio",
    values=["pobreza_pct", "ingreso_real", "gasto_real"]
)

comparacion.columns = [
    f"{variable}_{anio}"
    for variable, anio in comparacion.columns
]

# Variacion de pobreza en puntos porcentuales
comparacion["delta_pobreza_pp"] = (
    comparacion["pobreza_pct_2023"]
    - comparacion["pobreza_pct_2022"]
)

# Variacion porcentual de ingresos y gastos
for variable in ["ingreso_real", "gasto_real"]:
    comparacion[f"var_{variable}_pct"] = (
        comparacion[f"{variable}_2023"]
        / comparacion[f"{variable}_2022"] - 1
    ) * 100

impacto = comparacion.sort_values(
    "delta_pobreza_pp", ascending=False
).round(2)

print("\nIMPACTO ECONOMICO FAMILIAR 2022-2023")

print(impacto[[
    "pobreza_pct_2022",
    "pobreza_pct_2023",
    "delta_pobreza_pp",
    "var_ingreso_real_pct",
    "var_gasto_real_pct"
]].to_string())


# Vulnerabilidad economica familiar
vulnerabilidad = familias[
    familias["anio"] == 2025
].copy()

vulnerabilidad["brecha_ingreso_gasto"] = (
    vulnerabilidad["ingreso_real"]
    - vulnerabilidad["gasto_real"]
)

vulnerabilidad["gasto_ingreso_pct"] = (
    vulnerabilidad["gasto_real"]
    / vulnerabilidad["ingreso_real"] * 100
).round(2)

vulnerabilidad = vulnerabilidad.sort_values(
    "pobreza_pct", ascending=False
)

print("\nVULNERABILIDAD ECONOMICA FAMILIAR 2025")
print(vulnerabilidad.to_string(index=False))

# Exportar resultados
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

impacto.to_csv(
    OUTPUT_DIR / "familias_impacto.csv",
    encoding="utf-8-sig"
)

vulnerabilidad.to_csv(
    OUTPUT_DIR / "familias_vulnerabilidad.csv",
    index=False,
    encoding="utf-8-sig"
)