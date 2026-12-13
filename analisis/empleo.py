from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

empleo = pd.read_csv(DATA_DIR / "desempleo_departamento_2022_2023.csv")
regional = empleo[~empleo["tipo"].isin(["nacional", "area"])].copy()

indicadores = ["desempleo_pct", "subempleo_pct", "empleo_adecuado_pct"]
comp = regional.pivot(index="unidad", columns="anio", values=indicadores)
comp.columns = [f"{var}_{anio}" for var, anio in comp.columns]

for var in indicadores:
    comp[f"delta_{var}"] = (comp[f"{var}_2023"] - comp[f"{var}_2022"]).round(2)

ranking = comp.sort_values("delta_desempleo_pct", ascending=False)
cols = [
    "desempleo_pct_2022", "desempleo_pct_2023", "delta_desempleo_pct",
    "delta_subempleo_pct", "delta_empleo_adecuado_pct"
]
print(ranking[cols].to_string())


lluvia = pd.read_csv(DATA_DIR / "lluvia_departamento_mensual.csv", parse_dates=["fecha"])
lluvia["anio"] = lluvia["fecha"].dt.year

anual = lluvia.groupby(["departamento", "anio"])["lluvia_mm"].sum().unstack()
base_30a = anual.loc[:, 1991:2020].mean(axis=1)
anomalia = ((anual[2023] - base_30a) / base_30a * 100).rename("anomalia_lluvia_pct")

cruce = comp[["delta_desempleo_pct"]].join(anomalia, how="inner")
print(cruce.round(2).to_string())
print(cruce.corr(method="spearman").round(3))


out_dir = BASE_DIR / "analisis" / "resultados"
out_dir.mkdir(parents=True, exist_ok=True)

ranking.to_csv(out_dir / "empleo_regional.csv", encoding="utf-8-sig")
cruce.round(3).to_csv(out_dir / "empleo_lluvia.csv", encoding="utf-8-sig")