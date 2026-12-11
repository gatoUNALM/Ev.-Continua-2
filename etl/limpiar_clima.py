"""Limpia ICEN y ONI (índices del fenómeno El Niño) y los junta por mes."""
import pandas as pd
from utilidades import RAW, PROCESADO

# El ONI viene por trimestres móviles. Lo asignamos al mes del centro del trimestre.
# Ejemplo: DJF = dic-ene-feb -> mes central = enero (1)
MES_CENTRAL = {
    "DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
    "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12,
}


def main():
    # --- ICEN: las líneas que empiezan con % son comentarios ---
    icen = pd.read_csv(RAW / "clima" / "icen.txt", sep=r"\s+", comment="%",
                       names=["anio", "mes", "icen"])
    icen["fecha"] = pd.to_datetime(dict(year=icen.anio, month=icen.mes, day=1))

    # --- ONI: la primera línea es el encabezado ---
    oni = pd.read_csv(RAW / "clima" / "oni.txt", sep=r"\s+")
    oni = oni.rename(columns={"SEAS": "trimestre", "YR": "anio", "TOTAL": "oni_temp", "ANOM": "oni_anomalia"})
    oni["mes"] = oni["trimestre"].map(MES_CENTRAL)
    # Cuidado: en DJF el año del dato es el del mes central (enero), así que no se ajusta nada.
    oni["fecha"] = pd.to_datetime(dict(year=oni.anio, month=oni.mes, day=1))

    # --- Unimos los dos por fecha ---
    clima = icen[["fecha", "icen"]].merge(oni[["fecha", "oni_anomalia"]], on="fecha", how="outer")
    clima = clima.sort_values("fecha")
    clima.to_csv(PROCESADO / "clima_mensual.csv", index=False)
    print(f"clima_mensual.csv: {len(clima)} filas, de {clima.fecha.min():%Y-%m} a {clima.fecha.max():%Y-%m}")


if __name__ == "__main__":
    main()
