import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "analisis" / "resultados"

# pregunta 1
ipc = pd.read_csv(
    DATA_DIR / "panel_departamento_mes_ipc.csv",
    parse_dates=["fecha"]
)

ipc["anio"] = ipc["fecha"].dt.year
ipc["mes"] = ipc["fecha"].dt.month

# Comparar la inflacion acumulada hasta noviembre
noviembre = ipc[ipc["mes"] == 11]

comparacion = noviembre.pivot(
    index="departamento",
    columns="anio",
    values="var_acumulada"
)

comparacion.columns = ["inflacion_2017", "inflacion_2026"]

# Diferencia en puntos porcentuales
comparacion["diferencia_pp"] = (
    comparacion["inflacion_2026"]
    - comparacion["inflacion_2017"]
).round(2)

ranking = comparacion.sort_values(
    "diferencia_pp", ascending=False
)

print("\nCOMPARACION DE INFLACION REGIONAL")
print(ranking.to_string())

#pregunta 2
# Cargar precios de alimentos y datos climaticos
bcrp = pd.read_csv(
    DATA_DIR / "bcrp_lima_mensual.csv",
    parse_dates=["fecha"]
)

clima = pd.read_csv(
    DATA_DIR / "clima_mensual.csv",
    parse_dates=["fecha"]
)

# Integrar por fecha
alimentos = bcrp.merge(clima, on="fecha", how="left")

variable = "ipc_alimentos_lima_var_mensual"

print("\nPRECIOS DE ALIMENTOS Y CLIMA")
print(alimentos[["fecha", variable, "icen",
                 "oni_anomalia"]].head())

# Correlaciones con rezagos de 0 a 3 meses
alimentos = alimentos.sort_values("fecha")

resultados = []

for rezago in range(4):
    for indice in ["icen", "oni_anomalia"]:

        correlacion = alimentos[variable].corr(
            alimentos[indice].shift(rezago),
            method="spearman"
        )

        resultados.append({
            "indice": indice,
            "rezago_meses": rezago,
            "correlacion": correlacion
        })

correlaciones = pd.DataFrame(resultados)

print("\nCORRELACIONES CLIMA Y PRECIOS DE ALIMENTOS")
print(correlaciones.round(4).to_string(index=False))

# Exportar resultados
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ranking.to_csv(
    OUTPUT_DIR / "precios_regionales.csv",
    encoding="utf-8-sig"
)

correlaciones.round(4).to_csv(
    OUTPUT_DIR / "precios_clima.csv",
    index=False,
    encoding="utf-8-sig"
)


