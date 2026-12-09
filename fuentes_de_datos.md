# Fuentes de datos: impacto de El Niño en las regiones del Perú

Revisión de fuentes oficiales para el pipeline de Web Scraping y ETL. Fecha de revisión: 09/12/2026.
Todas las fuentes de abajo fueron abiertas y descargadas durante la revisión, salvo donde se indica lo contrario.

## 1. Fuentes confirmadas

| Variable | Fuente | Formato | Cobertura | ¿Llave? |
|---|---|---|---|---|
| El Niño | ICEN (IGP) | `.txt` | Mensual, 1950 a sep 2026 | No |
| El Niño (respaldo) | ONI (NOAA) | `.txt` | Trimestral móvil, 1950 a SON 2026 | No |
| Precipitación | PISCOp v3.0 (SENAMHI, en Figshare) | `.nc` (NetCDF) | Mensual, ene 1981 a dic 2025, grilla 0,10° | No |
| Precio de alimentos | INEI, informe mensual de precios | PDF (texto) | 26 ciudades, un PDF por mes | No |
| Precio de alimentos | BCRPData | API (JSON/CSV) | Solo Lima Metropolitana, mensual | No |
| Desempleo | INEI, Indicadores del Mercado Laboral 2022-2023 | PDF (texto) | Por departamento, solo 2022 y 2023 | No |
| Desempleo (contexto) | MTPE, tablas ENAHO | `.xls` | Nacional, urbano y rural, 2004-2022 | No |
| Ingreso / pobreza | INEI, Evolución de la pobreza monetaria 2016-2025 | PDF (texto) | Por departamento, **anual de 2016 a 2025** (incluye 2017) | No |
| Viviendas afectadas | INDECI vía Comisión de Vivienda del Congreso | PDF (texto) | Por departamento, un solo corte (marzo 2026) | No |

## 2. Enlaces y cómo acceder

### El Niño: ICEN (principal)
- Archivo: http://met.igp.gob.pe/datos/ICEN.txt
- Texto plano. Las líneas que empiezan con `%` son comentarios; luego columnas `año  mes  ICEN`.
- Último dato verificado: sep 2026 = 4,50.

### El Niño: ONI (respaldo)
- Archivo: https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt
- Columnas `SEAS  YR  TOTAL  ANOM`. Último dato verificado: SON 2026 = +2,73.

### Precipitación: PISCOp v3.0
- Página del dataset: https://figshare.com/articles/dataset/32411886
- Listado de archivos por API: https://api.figshare.com/v2/articles/32411886
- Archivo mensual (57 MB): https://ndownloader.figshare.com/files/71457586 (`PISCOp_m.nc`)
- Se lee con Python: `xarray` y `netCDF4`.
- El archivo trae 540 meses sin fechas, solo un índice `Z1`. Las fechas se arman a mano: mes 1 = enero de 1981, hasta diciembre de 2025.
- Para una región se toma la coordenada (`latitude`, `longitude`) más cercana.
- Prueba hecha: marzo de 2017 (El Niño Costero) en un punto de Piura da 536 mm, contra una mediana de 22 mm para marzo.
- La licencia no figura en Figshare. Citar el dataset en el informe.

### Precio de alimentos: INEI informe mensual
- Ejemplo (octubre 2026): https://www.inei.gob.pe/media/principales_indicadores/informe-de-precios-octubre2026.pdf
- PDF de texto, se extrae con `pdfplumber` (con `pdftotext` la tabla de 2017 sale desordenada). Trae un cuadro con el IPC de las 26 ciudades y el nacional (mensual, acumulado y de 12 meses), y la variación de Alimentos y Bebidas No Alcohólicas **solo a nivel nacional y de Lima**: no hay alimentos por ciudad.
- Los PDF tienen nombres distintos cada mes, así que el script `inei_precios.py` los saca del [listado oficial](https://www.inei.gob.pe/biblioteca-virtual/boletines/informe-de-precios/) (una página por año: `.../informe-de-precios/2026/1/`).
- Ya se bajaron los 12 meses de 2026 (datos de dic 2025 a nov 2026) y de 2017 (dic 2016 a nov 2017). El informe "Nº 12 - Diciembre" habla de los precios de noviembre.
- El texto del informe de octubre 2026 menciona los efectos del Fenómeno El Niño Costero en el precio de varios productos.

### Precio de alimentos: BCRPData (API)
- Sin llave. Formato de la URL:
  `https://estadisticas.bcrp.gob.pe/estadisticas/series/api/<CODIGO>/json/<AAAA-M>/<AAAA-M>`
- Ejemplo: https://estadisticas.bcrp.gob.pe/estadisticas/series/api/PN01271PM/json/2025-1/2026-10
- También acepta `csv` en lugar de `json`, y varias series juntas separadas por `-`.
- Códigos verificados, todos de Lima Metropolitana y mensuales:
  - `PN01271PM`: IPC, variación % mensual
  - `PN38705PM`: IPC, índice (Dic. 2021 = 100)
  - `PN01313PM`: IPC Alimentos y Bebidas, variación % mensual
- Lista completa de series: https://estadisticas.bcrp.gob.pe/estadisticas/series/metadata
- Limitación: las series mensuales de precios y empleo son solo de Lima. Las regionales del BCRP son anuales (por ejemplo, PBI por departamento).

### Desempleo por departamento: INEI
- Archivo: https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1972/libro.pdf
- PDF de 15 MB, texto extraíble. El "Cuadro N° 5.3" trae por departamento la PEA, ocupados, empleo adecuado, subempleo y desocupados para 2022 y 2023. Se lee bien (el desempleo nacional de 2023, 5,4%, coincide con el texto).

### Desempleo (contexto): MTPE
- Página: https://www.gob.pe/institucion/mtpe/informes-publicaciones/4498124-informacion-estadistica-de-enaho-peru-ambito-geografico
- 18 archivos `.xls` (se leen con `xlrd`), 2004-2022. El "ámbito geográfico" es Perú total, urbano y rural. No hay departamento.
- Los de ingresos son distribución por rangos de ingreso, a nivel nacional.

### Ingreso / pobreza: INEI
- Página: https://www.gob.pe/en/institucion/inei/informes-publicaciones/8087825-cifras-de-pobreza-2025
- Informe técnico (PDF): https://cdn.www.gob.pe/uploads/document/file/9911234/8087825-informe-tecnico-de-pobreza-monetaria-2016-2025.pdf?v=1777993734
- PDF de 426 páginas. Las tablas por departamento y por año (2016 a 2025) están en los anexos:
  - Cuadro III.1, incidencia de la pobreza (%), página 232. Ejemplo 2025: Piura 28,1% y Tumbes 28,3%.
  - Cuadro I.15, ingreso real promedio per cápita mensual, página 206.
  - Cuadro I.1, gasto real promedio per cápita mensual, página 176.
- No sacar datos de los gráficos del inicio del informe: el texto sale desordenado.

### Viviendas afectadas: INDECI
- Archivo: https://www3.congreso.gob.pe/Docs/comisiones2025/vivienda/files/indeci/indeci-17-03-2026_vf_2.pdf
- PDF de 54 páginas, texto extraíble, pero las cifras están en infografías, no en tablas. Hay que extraerlas con expresiones regulares.
- Páginas útiles: la 14 (consolidado nacional), la 16 (viviendas inhabitables por departamento) y la 17 (viviendas afectadas por departamento).
- Viviendas afectadas por departamento (página 17): Huancavelica 30.709, Piura 10.803, Cusco 6.488, Arequipa 5.793, Tumbes 2.978, Lambayeque 2.432, entre otros. Total nacional 86.952.
- La regex de la página 17 recoge 24 de 25 unidades (con Callao): falta **Amazonas**, que no está en el texto. La suma da 86.542.
- La página 16 (inhabitables) trae números sin los nombres de departamento, no sirve. Solo hay inhabitables por región en las páginas de 7 regiones: Tumbes (34), Piura (37), Cajamarca (40), Lambayeque (43), Arequipa (46), Ayacucho (49) e Ica (52).
- Es una sola fecha, con lluvias intensas y peligros asociados de 2026.

## 3. Variables con problemas

1. **Viviendas afectadas: no hay serie de tiempo.** Solo existe el corte de marzo 2026. No se puede comparar con años anteriores con estas fuentes. Los conjuntos del SINIA/MINAM son de 2002-2004.
2. **Desempleo regional llega solo hasta 2023.** Las series mensuales que llegan a 2026 son solo de Lima. No se puede medir el efecto de 2026 en el empleo por región, solo describir la línea base 2022-2023.
3. **Precipitación sin 2026.** PISCOp termina en dic 2025. Para 2026 se puede usar el ICEN como indicador de El Niño.
4. **Precios regionales dependen de los PDF del INEI**, y solo traen el IPC total por ciudad. No hay variación de alimentos por ciudad: alimentos solo existe a nivel nacional y de Lima. BCRP y MIDAGRI solo traen Lima.

### Qué sí permite el análisis
- Un **corte por departamento sobre 2026**: ICEN, viviendas afectadas (INDECI), IPC por ciudad y pobreza 2025 como base.
- Una **serie histórica** para clima y lluvia (ICEN y PISCOp), y para precios de Lima (BCRP).
- También hay historia por departamento o ciudad en dos casos: **pobreza, ingreso y gasto per cápita 2016-2025** (INEI) e **IPC por ciudad**, mes a mes, en los informes del INEI (se bajaron 2017 y 2026). Con eso se puede comparar 2017 (Niño Costero) contra 2026 en pobreza y en IPC de las ciudades.
- Las frecuencias no coinciden (mensual, anual y un solo corte). Hay que acordar el nivel de agregación antes de cruzar los datos.

## 4. Fuentes opcionales o por revisar

- **MIDAGRI, reportes diarios de precios mayoristas (PDF):** https://www.gob.pe/institucion/midagri/colecciones/informes-publicaciones
  Un PDF por día y por mercado (Gran Mercado Mayorista de Lima, Mercado de Productores, Mercado de Frutas Nº 2). Se verificó el del 31/07/2026: texto extraíble, con producto, unidad y variación. Son solo mercados de Lima.
- **INEI, Boletín de actividad departamental 4T25 (PDF):** https://www.inei.gob.pe/media/MenuRecursivo/boletines/boletin_actividad_departamental_4t25.pdf
  El enlace abre, pero no se revisó el contenido.
- **Reportes de emergencias del Congreso / INDECI y notas del INEI sobre emergencias:** aparecen en búsquedas como PDF periódicos con viviendas afectadas por distrito. No se abrieron. Podrían resolver la falta de serie de vivienda.

## 5. Fuentes descartadas

| Fuente | Motivo |
|---|---|
| SENAMHI, descarga por estación (https://www.senamhi.gob.pe/site/descarga-datos/) | Pide registro y código de verificación en cada descarga. No es automatizable |
| MIDAGRI SIEA (https://siea.midagri.gob.pe/portal/precios) | No se encontró API ni descarga en el HTML |
| datosabiertos.gob.pe | No tiene API y no se hallaron conjuntos útiles |
| SINIA/MINAM, viviendas afectadas | Datos de 2002-2004 |
| ENFEN en gob.pe (`/institucion/enfen/informes-publicaciones`) | La URL probada devolvió 404 |
