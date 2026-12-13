import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "analisis" / "resultados"
OUTPUT_DIR = BASE_DIR / "visualizacion" / "figuras"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Estilo general de los graficos
sns.set_theme(style="whitegrid", palette="deep")

plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.labelsize"] = 11


def guardar(nombre):
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / nombre,
        dpi=200,
        bbox_inches="tight"
    )
    plt.close()

# GRAFICO 1: Variacion del desempleo
empleo = pd.read_csv(DATA_DIR / "empleo_regional.csv")

top = empleo.nlargest(10, "delta_desempleo_pct")

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    data=top,
    x="delta_desempleo_pct",
    y="unidad",
    color="steelblue"
)

ax.bar_label(ax.containers[0], fmt="%.1f")

plt.title("Mayor incremento del desempleo regional (2022-2023)")
plt.xlabel("Variacion del desempleo (puntos porcentuales)")
plt.ylabel("Unidad territorial")
plt.xlim(0, top["delta_desempleo_pct"].max() * 1.15)

guardar("01_empleo_regional.png")

# GRAFICO 2: Lluvia y desempleo
cruce = pd.read_csv(DATA_DIR / "empleo_lluvia.csv")

rho = cruce["anomalia_lluvia_pct"].corr(
    cruce["delta_desempleo_pct"],
    method="spearman"
)

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=cruce,
    x="anomalia_lluvia_pct",
    y="delta_desempleo_pct",
    s=90,
    color="steelblue"
)

# Destacar departamentos relevantes
for _, fila in cruce.iterrows():
    if fila["unidad"] in ["Piura", "Lambayeque", "Tacna"]:
        plt.annotate(
            fila["unidad"],
            (fila["anomalia_lluvia_pct"],
             fila["delta_desempleo_pct"]),
            xytext=(5, 5),
            textcoords="offset points"
        )

plt.axvline(0, color="gray", linestyle="--")

plt.title(f"Lluvia y variacion del desempleo (Spearman = {rho:.3f})")
plt.xlabel("Anomalia de precipitacion 2023 (%)")
plt.ylabel("Variacion del desempleo 2022-2023 (pp)")
plt.margins(x=0.12)
guardar("02_empleo_lluvia.png")



# GRAFICO 3: Comparacion de inflacion regional
precios = pd.read_csv(DATA_DIR / "precios_regionales.csv")

top = precios.nlargest(10, "diferencia_pp")

plt.figure(figsize=(10, 6))

datos = top.melt(
    id_vars="departamento",
    value_vars=["inflacion_2017", "inflacion_2026"],
    var_name="anio",
    value_name="inflacion"
)

datos["anio"] = datos["anio"].str.replace("inflacion_", "")

sns.barplot(
    data=datos,
    x="inflacion",
    y="departamento",
    hue="anio",
    palette=["steelblue", "indianred"]
)

plt.axvline(0, color="gray", linewidth=1)
plt.title("Inflación acumulada: enero-noviembre de 2017 y 2026")
plt.xlabel("Inflación acumulada (%)")
plt.ylabel("Departamento")
plt.legend(title="Año")

guardar("03_inflacion_regional.png")

# GRAFICO 4: Alimentos e indices climaticos
clima = pd.read_csv(DATA_DIR / "precios_clima.csv")

plt.figure(figsize=(10, 6))

sns.lineplot(
    data=clima,
    x="rezago_meses",
    y="correlacion",
    hue="indice",
    marker="o"
)

plt.axhline(0, color="gray", linestyle="--")
plt.ylim(-1, 1)
plt.xticks(range(4))

plt.title("El Niño y la inflación de alimentos en Lima")
plt.xlabel("Rezago (meses)")
plt.ylabel("Correlación de Spearman")
plt.legend(title="Índice climático")

guardar("04_alimentos_clima.png")

# GRAFICO 5: Variacion de pobreza
familias = pd.read_csv(DATA_DIR / "familias_impacto.csv")

familias = familias.sort_values("delta_pobreza_pp")

colores = [
    "indianred" if valor > 0 else "seagreen"
    for valor in familias["delta_pobreza_pp"]
]

plt.figure(figsize=(10, 9))

plt.barh(
    familias["unidad"],
    familias["delta_pobreza_pp"],
    color=colores
)

plt.axvline(0, color="gray")
plt.title("Variación de la pobreza entre 2022 y 2023")
plt.xlabel("Variación de pobreza (puntos porcentuales)")
plt.ylabel("Unidad territorial")

guardar("05_variacion_pobreza.png")


# GRAFICO 6: Vulnerabilidad familiar
vulnerabilidad = pd.read_csv(
    DATA_DIR / "familias_vulnerabilidad.csv"
)

top = vulnerabilidad.nlargest(10, "pobreza_pct")

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    data=top,
    x="pobreza_pct",
    y="unidad",
    color="indianred"
)

ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)

plt.title("Territorios con mayor pobreza en 2025")
plt.xlabel("Población en situación de pobreza (%)")
plt.ylabel("Unidad territorial")
plt.xlim(0, top["pobreza_pct"].max() * 1.15)

guardar("06_vulnerabilidad_familiar.png")

# GRAFICO 7: Viviendas afectadas
viviendas = pd.read_csv(
    DATA_DIR / "viviendas_afectadas.csv"
)

top = viviendas.nlargest(10, "viviendas_afectadas")

plt.figure(figsize=(10, 6))

ax = sns.barplot(
    data=top,
    x="viviendas_afectadas",
    y="departamento",
    color="steelblue"
)

ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)

plt.title("Departamentos con más viviendas afectadas - Marzo 2026")
plt.xlabel("Cantidad de viviendas afectadas")
plt.ylabel("Departamento")
plt.xlim(0, top["viviendas_afectadas"].max() * 1.2)

guardar("07_viviendas_afectadas.png")


# GRAFICO 8: Prioridad economica regional
prioridad = pd.read_csv(
    DATA_DIR / "viviendas_prioridad.csv"
)

mediana_pobreza = prioridad["pobreza_2025"].median()
mediana_vivienda = prioridad["viviendas_afectadas"].median()

plt.figure(figsize=(11, 7))

sns.scatterplot(
    data=prioridad,
    x="pobreza_2025",
    y="viviendas_afectadas",
    hue="prioridad",
    palette={
        "Prioridad alta": "indianred",
        "Atencion por danos": "orange",
        "Vulnerabilidad previa": "steelblue",
        "Prioridad menor": "seagreen"
    },
    s=100
)

# Dividir el grafico en cuatro cuadrantes
plt.axvline(mediana_pobreza, color="gray", linestyle="--")
plt.axhline(mediana_vivienda, color="gray", linestyle="--")

# Etiquetar departamentos prioritarios
for _, fila in prioridad.iterrows():
    if fila["prioridad"] == "Prioridad alta":
        plt.annotate(
            fila["departamento"],
            (fila["pobreza_2025"],
             fila["viviendas_afectadas"]),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=9
        )

plt.title("Prioridad económica regional según pobreza y daños")
plt.xlabel("Pobreza en 2025 (%)")
plt.ylabel("Viviendas afectadas - Marzo 2026")
plt.legend(title="Clasificación", loc="upper left")
plt.margins(x=0.15)

guardar("08_prioridad_regional.png")

print("Visualizacion finalizada correctamente.")