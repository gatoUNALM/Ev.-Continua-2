"""Convierte la lluvia en cuadrículas (PISCOp, 540 meses) en una tabla por departamento y mes.

El archivo trae una variable 'precipitation' con 3 dimensiones:
    Z1 (540 meses, numerados 1..540), latitude (210 valores) y longitude (174 valores).
Para cada departamento tomamos un punto de referencia (su capital) y promediamos
las celdas que rodean ese punto.
"""
import pandas as pd
from utilidades import RAW, PROCESADO

# Punto de referencia de cada departamento: (latitud, longitud) de su capital
CAPITALES = {
    "Amazonas": (-6.23, -77.87),      "Áncash": (-9.53, -77.53),
    "Apurímac": (-13.64, -72.88),     "Arequipa": (-16.40, -71.54),
    "Ayacucho": (-13.16, -74.22),     "Cajamarca": (-7.16, -78.51),
    "Callao": (-12.05, -77.12),       "Cusco": (-13.52, -71.97),
    "Huancavelica": (-12.79, -74.98), "Huánuco": (-9.93, -76.24),
    "Ica": (-14.07, -75.73),          "Junín": (-12.07, -75.21),
    "La Libertad": (-8.11, -79.03),   "Lambayeque": (-6.77, -79.84),
    "Lima": (-12.05, -77.04),         "Loreto": (-3.75, -73.25),
    "Madre de Dios": (-12.59, -69.19), "Moquegua": (-17.19, -70.93),
    "Pasco": (-10.68, -76.26),        "Piura": (-5.19, -80.63),
    "Puno": (-15.84, -70.02),         "San Martín": (-6.03, -76.97),
    "Tacna": (-18.01, -70.25),        "Tumbes": (-3.57, -80.45),
    "Ucayali": (-8.38, -74.55),
}
MARGEN = 0.12  # grados (~13 km): se promedian las celdas dentro de esta cajita, no solo una


def main():
    try:
        import xarray as xr   # se importa aquí para que el resto del ETL funcione aunque falte
    except ImportError:
        print("Falta xarray. Instala con: pip install xarray h5netcdf h5py")
        return
    ruta = RAW / "piscop" / "PISCOp_m.nc"
    if not ruta.exists():
        print("No está PISCOp_m.nc. Bájalo con: python extraccion/piscop.py")
        return

    # engine="h5netcdf" porque en algunas PC de Windows la librería netCDF4 está bloqueada
    ds = xr.open_dataset(ruta, engine="h5netcdf")
    lluvia = ds["precipitation"]

    # El archivo no trae fechas: Z1 = 1 es enero de 1981, Z1 = 540 es diciembre de 2025
    fechas = pd.date_range("1981-01-01", periods=ds.sizes["Z1"], freq="MS")

    tablas = []
    for departamento, (lat, lon) in CAPITALES.items():
        # La latitud viene de mayor a menor, por eso el slice va (lat+margen, lat-margen)
        caja = lluvia.sel(latitude=slice(lat + MARGEN, lat - MARGEN),
                          longitude=slice(lon - MARGEN, lon + MARGEN))
        serie = caja.mean(dim=["latitude", "longitude"], skipna=True)  # promedio de la cajita
        tablas.append(pd.DataFrame({"fecha": fechas, "departamento": departamento,
                                    "lluvia_mm": serie.values.astype("float64").round(1)}))
        if serie.isnull().all():
            print(f"AVISO: {departamento} no tiene datos (su punto cae en el mar o fuera de la grilla)")

    tabla = pd.concat(tablas).sort_values(["departamento", "fecha"])
    tabla.to_csv(PROCESADO / "lluvia_departamento_mensual.csv", index=False)
    print(f"lluvia_departamento_mensual.csv: {len(tabla)} filas (esperado 25 x {len(fechas)} = {25 * len(fechas)})")
    print("Meses sin dato:", int(tabla.lluvia_mm.isna().sum()))

    # Prueba de cordura: marzo de 2017 (Niño Costero) en Piura debe ser mucho mayor a lo normal
    piura = tabla[tabla.departamento == "Piura"].set_index("fecha").lluvia_mm
    marzos = piura[piura.index.month == 3]
    print(f"Piura, marzo 2017: {piura['2017-03-01']} mm | mediana de todos los marzos: {round(marzos.median(), 1)} mm")


if __name__ == "__main__":
    main()
