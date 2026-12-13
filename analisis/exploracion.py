import pandas as pd
from pathlib import Path

# Ruta principal del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Ruta de los datos procesados
DATA_DIR = BASE_DIR / "data" / "processed"

tablas = {}
for archivo in sorted(DATA_DIR.glob("*.csv")):
    df = pd.read_csv(archivo)
    tablas[archivo.stem] = df
    print(f"{archivo.stem}: {df.shape[0]} filas, {df.shape[1]} columnas")

for nombre, df in tablas.items():
    print(f"\n--- {nombre} ---")
    resumen = pd.DataFrame({
        "tipo": df.dtypes,
        "no_nulos": df.count(),
        "nulos": df.isna().sum(),
        "pct_nulos": (df.isna().mean() * 100).round(2),
        "unicos": df.nunique()
    })
    print(resumen.to_string())
    print(f"\nFilas duplicadas: {df.duplicated().sum()}")
    print("\nPrimeros 3 registros:")
    print(df.head(3).to_string(index=False))

for nombre, df in tablas.items():
    if "fecha" in df.columns:
        f = pd.to_datetime(df["fecha"])
        print(f"{nombre}: {f.min().date()} a {f.max().date()} | años: {sorted(f.dt.year.unique())} | fechas distintas: {f.nunique()}")
    elif "anio" in df.columns:
        print(f"{nombre}: {df['anio'].min()} a {df['anio'].max()} | años: {sorted(df['anio'].unique())}")
    else:
        print(f"{nombre}: sin columna temporal")

for nombre, df in tablas.items():
    for col in ["departamento", "unidad", "ciudad"]:
        if col in df.columns:
            vals = sorted(df[col].dropna().astype(str).unique())
            print(f"{nombre} - {col} ({len(vals)}): {', '.join(vals)}")

anual = tablas["panel_departamento_anio"]
cols = [
    "pobreza_pct", "ingreso_real", "gasto_real", "desempleo_pct",
    "empleo_adecuado_pct", "subempleo_pct", "lluvia_anual_mm", "icen_promedio"
]
print(anual.groupby("anio")[cols].count().to_string())

mensual = tablas["panel_departamento_mes_ipc"].copy()
mensual["anio"] = pd.to_datetime(mensual["fecha"]).dt.year

cols = ["var_mensual", "var_acumulada", "var_12m", "icen", "oni_anomalia", "lluvia_mm"]
print(mensual.groupby("anio")[cols].count().to_string())

claves = {
    "bcrp_lima_mensual": ["fecha"],
    "clima_mensual": ["fecha"],
    "corte_2026_departamento": ["departamento"],
    "desempleo_departamento_2022_2023": ["unidad", "anio"],
    "indeci_viviendas_afectadas": ["departamento"],
    "ipc_ciudades": ["ciudad", "fecha"],
    "lluvia_departamento_mensual": ["departamento", "fecha"],
    "panel_departamento_anio": ["departamento", "anio"],
    "panel_departamento_mes_ipc": ["departamento", "fecha"],
    "pobreza_departamento_anual": ["unidad", "anio"],
}

for nombre, clave in claves.items():
    dup = tablas[nombre].duplicated(subset=clave).sum()
    print(f"{nombre}: {dup} duplicados en {clave}")


# Estadisticas descriptivas
print("\n--- ESTADISTICAS DESCRIPTIVAS ---")

for nombre, df in tablas.items():
    numericas = df.select_dtypes(include="number")
    numericas = numericas.drop(columns=["anio"], errors="ignore")

    print(f"\n--- {nombre} ---")
    print(numericas.describe().T.round(2).to_string())

no_negativos = {"ingreso_real", "gasto_real", "viviendas_afectadas", "lluvia_mm"}

for nombre, df in tablas.items():
    for col in df.columns:
        if col.endswith("_pct"):
            inv = (~df[col].between(0, 100) & df[col].notna()).sum()
            print(f"{nombre} | {col}: {inv} fuera de rango")
        elif col in no_negativos:
            inv = (df[col] < 0).sum()
            print(f"{nombre} | {col}: {inv} negativos")