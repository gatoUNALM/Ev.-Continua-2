# ETL: limpieza y estructura de los datos

Toma lo que está en `data/raw/` (lo que bajó la parte de extracción) y deja tablas limpias en `data/processed/`.

```bash
pip install -r etl/requirements.txt
python etl/run_etl.py        # corre todo en orden
```
(El informe de dic 2025 trae la tabla rota en su `.txt`; por eso su tabla está guardada aparte en `etl/correcciones/` y no hace falta tener `pdftotext`.)

## Idea general
Cada fuente tiene su propio script que hace siempre 3 pasos: **leer → limpiar → guardar CSV**.
Al final `integrar.py` junta esos CSV en tablas listas para analizar.

| Script | Qué hace | Resultado en `data/processed/` |
|---|---|---|
| `limpiar_clima.py` | ICEN y ONI a fecha mensual (el ONI se asigna al mes central de su trimestre) | `clima_mensual.csv` |
| `limpiar_bcrp.py` | Lee los 4 JSON (Lima) y convierte "Ene.2010" en fecha | `bcrp_lima_mensual.csv` |
| `limpiar_ipc.py` | Busca la tabla de ciudades en los 24 informes del INEI con una expresión regular | `ipc_ciudades.csv` |
| `limpiar_pobreza.py` | Lee 3 cuadros del anexo (págs. 232, 206, 176) | `pobreza_departamento_anual.csv` |
| `limpiar_indeci.py` | Viviendas afectadas por departamento (pág. 17) | `indeci_viviendas_afectadas.csv` |
| `limpiar_piscop.py` | Lluvia: para cada departamento promedia las celdas alrededor de su capital, mes a mes (1981-2025) | `lluvia_departamento_mensual.csv` |
| `integrar.py` | Une todo a nivel de departamento | `panel_departamento_anio.csv`, `panel_departamento_mes_ipc.csv`, `corte_2026_departamento.csv` |

`utilidades.py` guarda lo que comparten todos: las rutas, la lista de 25 departamentos, el diccionario ciudad → departamento y la función `normalizar()` que arregla los nombres mal escritos.

## Problemas que se resolvieron
- **Nombres con espacios** ("T arapoto", "Ay acucho", "Lambay eque"): `normalizar()` quita espacios, tildes y mayúsculas antes de comparar.
- **"Lima" vs "Lima Metropolitana"**: ambos se convierten a "Lima Metropolitana".
- **Enero y diciembre** (tablas con 2 columnas en vez de 3): diciembre → la acumulada del año = la de 12 meses; enero → la acumulada = la mensual.
- **Informe de dic 2025**: su txt sale con las letras separadas. Su tabla se sacó del PDF con `pdftotext -layout` y se guardó en `etl/correcciones/inei_precios_2025-12.txt`, que el script usa como plan B.
- **Miles con espacio** ("1 232" soles): se juntan los "1" con el grupo de 3 dígitos siguiente.
- **Amazonas en INDECI**: no está en el texto; se calcula por diferencia con el total del PDF (410) y queda marcado en la columna `origen`.

## Decisiones (se pueden cambiar)
1. Nivel común: **departamento** (24 + Callao).
2. **Lima = Lima Metropolitana** en pobreza (el INEI también publica Lima provincias; sigue en `pobreza_departamento_anual.csv`).
3. Áncash y San Martín tienen 2 ciudades en el IPC: se **promedian**.
4. El Callao no tiene IPC propio (queda vacío).

## Lluvia (PISCOp)
- Se lee con `engine="h5netcdf"` porque en algunas PC con Windows la librería `netCDF4` está bloqueada.
- Las fechas se arman contando desde enero de 1981 (Z1 = 1) hasta dic 2025 (Z1 = 540).
- **Limitación:** se usa un punto por departamento (su capital), no el promedio de todo el territorio. Para un valor más representativo habría que usar los límites (polígonos) de cada departamento.
- Prueba de cordura al final del script: Piura en marzo 2017 debe salir muy por encima de la mediana de los marzos.

## Pendiente
- **Desempleo por departamento (INEI, Cuadro 5.3, 2022-2023)** y los datos del MTPE.
- **Verificar a ojo en el PDF** el valor de Amazonas (INDECI).
