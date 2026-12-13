# Análisis económico del fenómeno de El Niño en el Perú

## 1. Objetivo

Analizar la relación entre las condiciones climáticas asociadas al fenómeno de El Niño y los indicadores económicos de las regiones del Perú, considerando el empleo, los precios, la economía familiar y las viviendas afectadas. Se busca identificar cambios económicos, explorar posibles señales de anticipación y reconocer territorios que podrían requerir atención prioritaria.

## 2. Datos utilizados

Se utilizaron los archivos CSV generados en la etapa de procesamiento (ETL), ubicados en `data/processed/`. Los datos provienen de fuentes como INEI, BCRP, INDECI y registros climáticos de precipitaciones, ICEN y ONI.

Antes del análisis se realizó una exploración de los diez archivos procesados, revisando tipos de datos, valores nulos, duplicados, cobertura temporal y geográfica, estadísticas descriptivas y rangos de valores. No se encontraron claves duplicadas ni valores inválidos en los rangos comprobados. Se conservaron los datos faltantes sin imputarlos.

## 3. Preguntas de análisis y resultados

| Eje | Pregunta | Resultado principal |
|---|---|---|
| Empleo | ¿En qué territorios se deterioraron las condiciones laborales entre 2022 y 2023? | El desempleo aumentó en 24 de 25 unidades territoriales. Tacna, Moquegua y Piura registraron los mayores incrementos. |
| Empleo | ¿Existe relación entre las anomalías de lluvia y el aumento del desempleo? | La correlación de Spearman fue prácticamente nula en los 23 departamentos comparables. |
| Precios | ¿Qué territorios registraron mayores incrementos de inflación acumulada entre enero-noviembre de 2017 y 2026? | Madre de Dios, Pasco y Huancavelica registraron diferencias de 7.87, 7.81 y 7.18 puntos porcentuales, respectivamente. |
| Precios | ¿Existe relación entre los índices climáticos y la inflación de alimentos en Lima? | Las correlaciones con ICEN y ONI fueron débiles, considerando rezagos de 0 a 3 meses. |
| Familias | ¿Cómo variaron la pobreza y los ingresos reales entre 2022 y 2023? | La pobreza aumentó en 22 de 26 unidades territoriales. Apurímac presentó la mayor caída del ingreso real (8.04 %). |
| Familias | ¿Qué territorios presentan mayor vulnerabilidad económica familiar en 2025? | Cajamarca, Loreto y Puno registraron las mayores tasas de pobreza: 41.0 %, 40.1 % y 37.5 %. |
| Vivienda | ¿Qué departamentos registraron más viviendas afectadas en el corte de 2026? | Se contabilizaron 86 542 viviendas en los registros disponibles. Huancavelica y Piura concentraron el 47.96 %. |
| Vivienda | ¿Qué departamentos presentan simultáneamente alta pobreza y mayores daños en viviendas? | Huancavelica, Piura, Loreto, Ayacucho, Tumbes y Puno fueron clasificados como prioridad alta según el criterio de medianas. |

## 4. Metodología

- Comparación de indicadores entre periodos y cálculo de variaciones porcentuales y en puntos porcentuales.
- Elaboración de rankings territoriales.
- Cálculo de anomalías de precipitación de 2023 respecto al promedio anual de 1991-2020.
- Correlación de Spearman y análisis de rezagos mensuales.
- Clasificación de prioridad de atención mediante las medianas de pobreza y viviendas afectadas.

## 5. Estructura del módulo

```text
analisis/
├── exploracion.py
├── empleo.py
├── precios.py
├── familias.py
├── vivienda.py
├── main.py
├── README.md
└── resultados/
    ├── empleo_regional.csv
    ├── empleo_lluvia.csv
    ├── precios_regionales.csv
    ├── precios_clima.csv
    ├── familias_impacto.csv
    ├── familias_vulnerabilidad.csv
    ├── viviendas_afectadas.csv
    └── viviendas_prioridad.csv
```

## 6. Ejecución

Se requiere Python, Pandas y SciPy, además de los archivos CSV de la etapa ETL. Con el entorno virtual activado, instalar las dependencias necesarias si aún no están disponibles:

```bash
python -m pip install pandas scipy
```

Desde la raíz del repositorio, ejecutar:

```bash
python analisis/main.py
```

El programa ejecuta los cuatro módulos de análisis de manera consecutiva y actualiza los ocho archivos CSV en `analisis/resultados/`. Si un módulo falla, la ejecución se detiene.

Para ejecutar únicamente el diagnóstico exploratorio:

```bash
python analisis/exploracion.py
```

Los resultados sirven como entrada para la etapa de visualización del proyecto.

## 7. Limitaciones

- El empleo regional solo dispone de datos de 2022 y 2023. Lima Metropolitana y Callao se mantienen como una unidad en el análisis laboral y se excluyen, junto con Lima Provincias, del cruce con precipitaciones por falta de correspondencia territorial.
- El IPC regional corresponde a precios generales de ciudades de referencia; la información específica de alimentos se limita a Lima Metropolitana. La comparación regional comprende enero-noviembre de cada año.
- Las precipitaciones representan puntos ubicados en las capitales departamentales y no se dispone de registros de lluvia de 2026.
- Amazonas no cuenta con un dato de viviendas afectadas, por lo que no se incluye en el total ni en la clasificación. La comparación de pobreza y daños en Lima requiere cautela por diferencias de cobertura territorial.
- La clasificación de prioridad es relativa, no oficial, y utiliza cantidades absolutas de viviendas, no tasas de afectación ni pérdidas monetarias. Debe verificarse la causa y el periodo de los daños en la fuente original de INDECI antes de atribuirlos a El Niño.
- Las correlaciones son exploratorias: no demuestran causalidad ni constituyen predicciones validadas.

## 8. Conclusión

El análisis permite cuantificar cambios en los indicadores económicos, explorar asociaciones entre variables climáticas y económicas e identificar territorios con vulnerabilidad previa o daños registrados. Aunque las correlaciones obtenidas no muestran asociaciones fuertes, los resultados permiten reconocer las limitaciones de los datos y orientar posibles medidas de atención. La automatización facilita actualizar los resultados cuando se renuevan los archivos procesados, manteniendo la conexión con las demás etapas del proyecto.
