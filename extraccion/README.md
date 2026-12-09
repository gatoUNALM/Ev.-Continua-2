# Extracción de datos

Aquí están los scripts que bajan los datos de las páginas oficiales y los guardan en `data/raw/`. Solo descargan no limpian nada. La limpieza y el cruce de datos lo hace la parte de ETL.

Las fuentes y sus problemas están explicados en `fuentes_de_datos.md`.

## Cómo correrlo

```bash
pip install -r extraccion/requirements.txt
python extraccion/run_all.py                  # baja todo
python extraccion/icen.py                     # o solo una fuente
python extraccion/inei_precios.py 2023        # informes de precios de otro año
```

Todo lo que se baja queda anotado en `data/raw/manifiesto.csv` (de qué link vino, cuándo y si salió bien). Si un archivo ya existe no lo vuelve a bajar. Solo se vuelven a bajar siempre el ICEN, el ONI y lo del BCRP, porque se actualizan cada mes.

## Qué hace cada script

| Script | Fuente | Cómo lo saca | Qué queda en `data/raw/` |
|---|---|---|---|
| `icen.py` | ICEN (IGP) y ONI (NOAA) | baja el txt directo | `clima/icen.txt` y `clima/oni.txt` |
| `bcrp.py` | BCRPData | API (json, sin llave) | `bcrp/` (4 series de Lima) |
| `piscop.py` | PISCOp v3.0 | API de Figshare | `piscop/PISCOp_m.nc` (57 MB) |
| `inei_precios.py` | INEI informe de precios | lee la página del listado y baja cada PDF | `inei_precios/` (PDF y txt) |
| `inei_otros.py` | INEI empleo y pobreza | baja el PDF (el de pobreza busca el link en la página) | `inei_empleo/` y `inei_pobreza/` |
| `mtpe.py` | MTPE ENAHO | lee la página y baja los .xls | `mtpe/` (18 archivos) |
| `indeci.py` | INDECI vía Congreso | baja el PDF | `indeci/` |

A cada PDF le guardo también un `.txt` con el texto sin tocar. Convertirlo a tablas ya es trabajo del ETL.

Los archivos se bajan primero como `.part` y solo cuando terminan bien se les pone su nombre. Así si se corta el internet no queda un archivo roto, y si la página devuelve un error no se pisa el archivo que ya estaba bien.

## Qué se bajó en la última corrida (09/12/2026)

Salió todo bien: 53 archivos, todos con estado `ok` en el manifiesto. Lo de precios del INEI quedó así:

- **2026:** los informes de los datos de diciembre 2025 a noviembre 2026 (12 PDF).
- **2017:** de diciembre 2016 a noviembre 2017 (12 PDF), para comparar con el Niño Costero de ese año.
- Falta el de diciembre 2026 (sale a inicios de enero) y diciembre 2017 (está en el listado de 2018; se baja con `python extraccion/inei_precios.py 2018`).

## Notas para el ETL (lo que revisé en los txt)

**INEI precios (IPC por ciudad)**
- Cada informe tiene un cuadro con la variación de las 26 ciudades más el Nacional (mensual, acumulada del año y de 12 meses). En 2026 es el "Cuadro 2"; en el de marzo 2017 es el "Cuadro 3".
- En 20 de los 24 informes el cuadro sale completo en el txt. En los 4 de **diciembre y enero** (2016-12, 2017-01, 2025-12 y 2026-01) no sale con ese formato; ahí los datos se ven como ranking y en el texto del informe.
- Algunas ciudades salen con espacio, como "T arapoto" y "T rujillo". Hay que arreglarlo.
- En 2017 la ciudad se llama "Lima" y en 2026 "Lima Metropolitana".
- **No hay alimentos por ciudad.** El informe solo da alimentos a nivel nacional y de Lima. Por ciudad solo está el IPC total.
- Los txt de este informe los hice con pdfplumber porque con pdftotext la tabla de 2017 sale desordenada.

**INEI desempleo por departamento (2022-2023)**
- El "Cuadro N° 5.3" tiene por departamento la PEA, ocupados, empleo adecuado, subempleo y desocupados, para 2022 y 2023. Se lee bien. Comprobé que el total de desempleo de 2023 (5,4%) coincide con lo que dice el texto.

**INEI pobreza 2016-2025**
- El PDF tiene 426 páginas. Las tablas por departamento y por año están en los anexos, todas con las columnas 2016 a 2025:
  - Cuadro III.1: incidencia de la pobreza (%), página 232. Ejemplo: Piura 28,1% y Tumbes 28,3% en 2025.
  - Cuadro I.15: ingreso real promedio per cápita mensual, página 206.
  - Cuadro I.1: gasto real promedio per cápita mensual, página 176.
- Ojo: los gráficos del inicio del informe salen con el texto desordenado. No sacar los datos de ahí.

**INDECI viviendas afectadas (marzo 2026)**
- La página 17 tiene las viviendas afectadas por departamento y se puede sacar con regex. Salen 24 de los departamentos (con Callao) y la suma da 86.542, pero el total del PDF es 86.952. Falta **Amazonas** (no aparece en el texto de esa página, probablemente por ser parte del gráfico) y habría que mirarlo a mano en el PDF.
- La página 16 (viviendas inhabitables) **no** sirve: salen los números pero sin el nombre del departamento.
- Para las inhabitables solo hay datos completos de 7 regiones, en sus páginas propias: Tumbes (34), Piura (37), Cajamarca (40), Lambayeque (43), Arequipa (46), Ayacucho (49) e Ica (52).

**MTPE**
- Son 18 .xls de 2004 a 2022. Se leen con `xlrd`. Solo hay Perú total, urbano y rural, no hay departamentos.

**PISCOp**
- Son 540 meses (enero 1981 a diciembre 2025). El archivo no trae las fechas, solo un índice `Z1`, así que las fechas hay que armarlas contando desde enero de 1981.

## Cosas a tener en cuenta

- `data/raw/` sí se sube a GitHub (unos 64 MB), **menos** `PISCOp_m.nc` que pesa 57 MB y ya está en el `.gitignore`. Ese se baja con `python extraccion/piscop.py`.
- Los `.txt` de los PDF que están en el repo se hicieron con `pdftotext` (y con pdfplumber los de precios del INEI). Si alguien vuelve a correr los scripts sin tener `pdftotext` instalado, los txt le van a salir un poco distintos y las notas de arriba (páginas, cuadros) pueden no calzar. Mejor usar los que ya están subidos.
- Los nombres de los .xls del MTPE los dejé sin tildes ni espacios (ej. `1_Principales_ambito_indicadores_2004-2022.xls`).
- El informe más nuevo del INEI usa un link que cambia cada mes. El script revisa que el PDF hable del mes correcto y si no, avisa con un `AVISO`.
- El BCRP está pedido hasta `2026-12`. Para datos de 2027 hay que cambiar `HASTA` en `bcrp.py`.
- Si el INEI o gob.pe cambian sus páginas, los scripts que leen links (`inei_precios.py`, `inei_otros.py` y `mtpe.py`) van a avisar que no encontraron nada y habría que actualizarlos.
- PISCOp no tiene datos de 2026.
