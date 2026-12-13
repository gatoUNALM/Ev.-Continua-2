# Impacto económico del fenómeno de El Niño en el Perú

**Ev.-Continua-2 | Grupo 2 | Lenguaje de Programación II | UNALM | 2026-2**

## 1. Objetivo y pregunta guía

**Objetivo general:** Desarrollar de forma colaborativa un pipeline automatizado de extracción, integración y análisis de datos (web scraping y ETL) que cruce fuentes oficiales con el fin de anticipar, cuantificar y gestionar el impacto multisectorial del fenómeno de El Niño en las regiones del Perú.

**Pregunta guía:** ¿De qué manera los datos oficiales, entre otros, permiten anticipar, cuantificar y gestionar el impacto multisectorial del fenómeno de El Niño en las regiones del Perú?

El Grupo 2 aborda el componente económico: empleo, precios de alimentos y precios generales, economía familiar y vivienda. Se estudian cambios observados y asociaciones con variables climáticas, sin atribuir causalidad directa a El Niño.

## 2. Integrantes y responsabilidades

| Integrante | Responsabilidad |
|---|---|
| Eduardo Suero Peqqueña | Líder del grupo |
| Carlos Carpio Espichan | Extracción de datos |
| Fabrizzio Torres Montesinos | Limpieza e integración (ETL) |
| Cielo Azaldi Pinchi | Análisis económico, visualización e integración del pipeline |

## 3. Fuentes de datos

| Fuente | Información utilizada |
|---|---|
| IGP y NOAA | Índices climáticos ICEN y ONI |
| PISCOp v3.0 | Precipitaciones mensuales (1981-2025) |
| INEI | Empleo (2022-2023), pobreza, ingresos y gastos reales (2016-2025), IPC de ciudades (2017 y 2026) |
| BCRP | Inflación mensual de alimentos y bebidas en Lima (2010-2026) y otras series económicas |
| INDECI | Viviendas afectadas, reporte del 17 de marzo de 2026 |
| MTPE | Tablas laborales de contexto descargadas, no procesadas ni utilizadas en los resultados |

Más información: [fuentes de datos](fuentes_de_datos.md), [extracción](extraccion/README.md) y [ETL](etl/README.md).

## 4. Funcionamiento del pipeline

```mermaid
flowchart LR
    A[Fuentes oficiales] --> B[Extracción]
    B --> C[Datos crudos]
    C --> D[ETL]
    D --> E[10 CSV procesados]
    E --> F[Análisis económico]
    F --> G[8 CSV de resultados]
    G --> H[Visualización]
    H --> I[8 gráficos PNG]
```

El archivo `pipeline.py` coordina los scripts de extracción, procesamiento, análisis y visualización. Las etapas se ejecutan en orden con `subprocess` y el programa se detiene si un proceso devuelve un error. La extracción puede capturar errores internamente, por lo que también se deben revisar sus mensajes y el manifiesto de descargas.

## 5. Estructura del repositorio

```text
.
├── extraccion/          # Descarga de datos (run_all.py)
├── etl/                 # Limpieza e integración (run_etl.py)
├── data/
│   ├── raw/             # Datos crudos y manifiesto.csv
│   └── processed/       # 10 tablas procesadas
├── analisis/
│   ├── exploracion.py
│   ├── empleo.py
│   ├── precios.py
│   ├── familias.py
│   ├── vivienda.py
│   ├── main.py
│   ├── README.md
│   └── resultados/      # 8 CSV de análisis
├── visualizacion/
│   ├── graficos.py
│   └── figuras/         # 8 gráficos PNG
├── pipeline.py
├── requirements.txt
├── fuentes_de_datos.md
└── README.md
```

## 6. Instalación y ejecución

Desde la raíz del repositorio, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

| Comando | Función |
|---|---|
| `python pipeline.py --modo completo` | Extracción, ETL, análisis y visualización |
| `python pipeline.py --modo procesamiento` | ETL, análisis y visualización con datos crudos existentes |
| `python pipeline.py --modo analisis` | Análisis y visualización con los CSV procesados |
| `python analisis/exploracion.py` | Diagnóstico de calidad de las tablas |

El modo predeterminado es `analisis`. El archivo climático `PISCOp_m.nc` no se incluye en Git; se descarga con `python extraccion/piscop.py` si falta. La ejecución completa necesita acceso a internet para las descargas. El pipeline se probó correctamente con los datos disponibles y reutilizó parte de los archivos crudos; no se ha validado una descarga íntegra desde cero.

## 7. Metodología y resultados

Se emplearon Pandas, NumPy, SciPy, Matplotlib y Seaborn. El análisis exploratorio verificó tipos, valores faltantes, claves duplicadas, cobertura y rangos. Los módulos calculan diferencias en puntos porcentuales (pp), variaciones porcentuales, rankings, correlaciones de Spearman y una clasificación relativa por medianas.

| Eje | Pregunta | Resultado principal |
|---|---|---|
| Empleo | ¿Dónde aumentó más el desempleo entre 2022 y 2023? | Aumentó en 24 de 25 unidades; destacan Tacna (+3,1 pp), Moquegua (+2,7 pp) y Piura (+2,5 pp). |
| Empleo | ¿Se relacionan las anomalías de lluvia con el aumento del desempleo? | En 23 departamentos, Spearman es aproximadamente 0,0005: asociación monotónica prácticamente nula. Las anomalías de lluvia de 2023 se calcularon respecto al promedio anual de 1991-2020. |
| Precios | ¿Dónde creció más la inflación acumulada entre enero-noviembre de 2017 y 2026? | Madre de Dios (+7,87 pp), Pasco (+7,81 pp) y Huancavelica (+7,18 pp). Se trata del IPC general de ciudades de referencia. |
| Precios | ¿Se relacionan los índices climáticos con la inflación de alimentos en Lima? | Las correlaciones de Spearman con rezagos de 0 a 3 meses fueron débiles o casi nulas (entre -0,1916 y 0,0317). |
| Familias | ¿Cómo cambiaron la pobreza y los ingresos reales entre 2022 y 2023? | La pobreza aumentó en 22 de 26 unidades y el ingreso real disminuyó en 19. Ucayali tuvo el mayor aumento de pobreza (+4,4 pp). |
| Familias | ¿Dónde existe mayor vulnerabilidad económica en 2025? | Cajamarca (41 %), Loreto (40,1 %) y Puno (37,5 %) presentan las mayores tasas de pobreza. Se complementa con ingreso y gasto real mensual per cápita. |
| Vivienda | ¿Dónde se registraron más viviendas afectadas? | 86 542 viviendas en los registros disponibles de marzo de 2026. Huancavelica (30 709) y Piura (10 803) concentran el 47,96 %. |
| Vivienda | ¿Dónde coinciden pobreza y daños elevados? | Huancavelica, Piura, Loreto, Ayacucho, Tumbes y Puno superan o igualan ambas medianas de referencia: 24,2 % de pobreza y 1 625 viviendas. |

## 8. Visualizaciones

| Empleo | Precios |
|---|---|
| ![Variación del desempleo](visualizacion/figuras/01_empleo_regional.png) | ![Inflación regional](visualizacion/figuras/03_inflacion_regional.png) |
| ![Lluvia y desempleo](visualizacion/figuras/02_empleo_lluvia.png) | ![Alimentos y clima](visualizacion/figuras/04_alimentos_clima.png) |

| Economía familiar | Vivienda |
|---|---|
| ![Variación de pobreza](visualizacion/figuras/05_variacion_pobreza.png) | ![Viviendas afectadas](visualizacion/figuras/07_viviendas_afectadas.png) |
| ![Vulnerabilidad familiar](visualizacion/figuras/06_vulnerabilidad_familiar.png) | ![Prioridad regional](visualizacion/figuras/08_prioridad_regional.png) |

Los resultados tabulares se guardan en `analisis/resultados/`. Para el detalle del análisis, consultar [analisis/README.md](analisis/README.md).

## 9. Limitaciones

- El empleo regional solo cubre 2022-2023. Lima Metropolitana y Callao se conservan como una unidad laboral y no se cruzan con la lluvia cuando las unidades son incompatibles.
- La lluvia representa un punto de referencia por departamento (capital), no todo su territorio; no hay datos de lluvia de 2026.
- El IPC regional representa ciudades de referencia, no exclusivamente alimentos. La serie específica de alimentos corresponde únicamente a Lima. Callao no tiene IPC propio.
- La pobreza, los ingresos y gastos familiares se analizan con los datos disponibles hasta 2025. La brecha entre ingreso y gasto agregado no representa ahorro individual.
- INDECI publica 86 952 viviendas afectadas, pero la suma de los registros disponibles es 86 542. Amazonas no aparece y se mantiene como dato faltante, sin asignarle la diferencia de 410. El corte es de marzo, no de todo 2026.
- En el cruce de vivienda y pobreza, Lima representa Lima Metropolitana en la variable de pobreza; la comparabilidad territorial con los daños debe verificarse antes de interpretar ese resultado.
- La clasificación de prioridad utiliza cantidades absolutas y medianas de la muestra; no es un índice oficial ni una tasa de riesgo. Los daños físicos no equivalen a pérdidas en soles.
- Las correlaciones y comparaciones son descriptivas: no demuestran causalidad, no controlan todos los factores económicos y no constituyen predicciones validadas.

## 10. Conclusiones

El pipeline permite reunir fuentes oficiales y transformar datos dispersos en indicadores y gráficos económicos reproducibles. Las comparaciones regionales cuantifican cambios observados en empleo, inflación y condiciones familiares, mientras que los registros de vivienda permiten identificar concentraciones de daños.

Para anticipar, los indicadores de pobreza e ingresos permiten reconocer vulnerabilidades previas; sin embargo, las correlaciones climáticas obtenidas fueron débiles y no justifican pronósticos por sí solas. Para gestionar, el cruce entre pobreza y viviendas afectadas permite proponer territorios de atención prioritaria, como Huancavelica y Piura, sujeto a la verificación de la cobertura y causas de los daños.

En conjunto, el proyecto ofrece una herramienta de apoyo descriptivo para la toma de decisiones económicas, no una estimación causal ni un modelo predictivo del fenómeno de El Niño.
