# Ev.-Continua-2

Pipeline automatizado de extracción, limpieza e integración de datos oficiales para estudiar el impacto multisectorial del **fenómeno de El Niño en las regiones del Perú**.

Trabajo grupal (Grupo 2) del curso Lenguaje de Programación II, UNALM, 2026-2.

- Extraccion de datos: ver [extraccion/README.md](extraccion/README.md) y [fuentes_de_datos.md](fuentes_de_datos.md)

## Objetivo y pregunta guía

**Objetivo.** Desarrollar de forma colaborativa un pipeline automatizado de extracción, integración y análisis de datos (web scraping y ETL) que cruce fuentes oficiales con el fin de anticipar, cuantificar y gestionar el impacto multisectorial del fenómeno de El Niño en las regiones del Perú.

**Pregunta guía.** ¿De qué manera los datos oficiales, entre otros, permiten anticipar, cuantificar y gestionar el impacto multisectorial del fenómeno de El Niño en las regiones del Perú?

## Cómo funciona el pipeline

```mermaid
flowchart LR
    A[Fuentes oficiales<br/>IGP, NOAA, BCRP, INEI,<br/>MTPE, INDECI, PISCOp] -->|extraccion/| B[data/raw/<br/>datos crudos]
    B -->|etl/| C[data/processed/<br/>tablas limpias]
    C --> D[Análisis]
```

| Etapa | Carpeta | Qué hace | Responsable |
|---|---|---|---|
| 1. Extracción | `extraccion/` | Baja los datos de las páginas oficiales y los guarda **sin modificar** en `data/raw/`. Registra cada descarga en `data/raw/manifiesto.csv`. | Carlos Carpio Espichan |
| 2. Limpieza e integración (ETL) | `etl/` | Convierte los datos crudos en tablas ordenadas y las integra a nivel de departamento en `data/processed/`. | Fabrizzio Torres Montesinos |
| 3. Análisis | _por definir_ | Usa las tablas de `data/processed/` para responder la pregunta guía. | Cielo Azaldi Pinchi |
 
Líder del grupo: Eduardo Suero Peqqueña.

## Estructura del repositorio

```
.
├── extraccion/          Scripts que descargan los datos (ver su README)
├── etl/                 Scripts de limpieza e integración (ver su README)
├── data/
│   ├── raw/             Datos crudos tal como se descargaron + manifiesto.csv
│   └── processed/       Tablas limpias e integradas (resultado del ETL)
├── fuentes_de_datos.md  Fuentes, enlaces, limitaciones y fuentes descartadas
└── README.md
```

## Cómo reproducirlo

```bash
# 1. Descargar los datos crudos (si no están en data/raw/)
pip install -r extraccion/requirements.txt
python extraccion/run_all.py

# 2. Limpiar e integrar
pip install -r etl/requirements.txt
python etl/run_etl.py
```

El archivo de lluvias `PISCOp_m.nc` (57 MB) no está en el repositorio. Se baja con `python extraccion/piscop.py` y queda en `data/raw/piscop/`.

El ETL imprime pruebas de cordura al final de cada paso (por ejemplo, que el desempleo nacional salga 4,7 % en 2022 y 5,4 % en 2023, igual que el informe del INEI).

## Resultados: tablas listas para analizar

Todas están a nivel de **departamento** (24 departamentos + Callao) y se encuentran en `data/processed/`.

| Tabla | Filas | Contenido |
|---|---|---|
| `panel_departamento_anio.csv` | 250 | Por departamento y año (2016-2025): pobreza, ingreso, gasto, lluvia, desempleo (solo 2022-2023) e índices de El Niño (ICEN y ONI). |
| `panel_departamento_mes_ipc.csv` | 576 | Por departamento y mes: variación del IPC, lluvia e índices de El Niño. Cubre dic 2016 - nov 2017 (Niño Costero) y dic 2025 - nov 2026. |
| `corte_2026_departamento.csv` | 25 | Fotografía 2026 por departamento: pobreza 2025, IPC a 12 meses (nov 2026) y viviendas afectadas (INDECI). |

También se guardan las tablas limpias de cada fuente por separado (`clima_mensual`, `bcrp_lima_mensual`, `ipc_ciudades`, `pobreza_departamento_anual`, `desempleo_departamento_2022_2023`, `indeci_viviendas_afectadas` y `lluvia_departamento_mensual`). El detalle de cómo se construyó cada una está en [etl/README.md](etl/README.md).

## Decisiones y limitaciones a tener en cuenta

- **Las fuentes vienen a distintos niveles** (cuadrículas de lluvia, ciudades en precios, departamentos en lo demás, solo Lima en el BCRP). Se eligió el **departamento** como nivel común.
- **Lima** se toma como Lima Metropolitana. El INEI publica el desempleo de Lima Metropolitana y Callao juntos, y esa misma fila se usa para ambos.
- **Lluvia:** se usa un punto de referencia por departamento (su capital), no el promedio de todo el territorio.
- **IPC por ciudad:** solo existe para 2017 y 2026, y el Callao no tiene IPC propio. Donde un departamento tiene dos ciudades (Áncash y San Martín), se promedian.
- **Desempleo por departamento:** solo existe para 2022 y 2023. Para otros años hay datos únicamente de Lima (BCRP) o del total del país (MTPE).
- **Datos que faltan en la fuente:** Amazonas no aparece en el gráfico de viviendas afectadas de INDECI y queda vacío. La lluvia (PISCOp) termina en 2025.
- Los archivos del MTPE (contexto nacional, urbano y rural) están descargados, pero **no se procesaron**.

Las fuentes y sus problemas se explican con más detalle en [fuentes_de_datos.md](fuentes_de_datos.md).
