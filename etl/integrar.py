"""Junta las tablas limpias en 3 tablas listas para el análisis.

Decisiones que tomamos (se pueden cambiar):
  1. El nivel común es el DEPARTAMENTO (25 unidades: 24 departamentos + Callao).
  2. Lima = Lima Metropolitana (en pobreza el INEI separa Lima Metropolitana de Lima provincias;
     usamos Lima Metropolitana porque concentra la mayoría de la población).
  3. Si un departamento tiene 2 ciudades en el IPC (Áncash, San Martín) se promedian.
  4. El Callao no tiene ciudad en el IPC, así que su IPC queda vacío.
"""
import pandas as pd
from utilidades import PROCESADO


def main():
    clima = pd.read_csv(PROCESADO / "clima_mensual.csv", parse_dates=["fecha"])
    pobreza = pd.read_csv(PROCESADO / "pobreza_departamento_anual.csv")
    ipc = pd.read_csv(PROCESADO / "ipc_ciudades.csv", parse_dates=["fecha"])
    indeci = pd.read_csv(PROCESADO / "indeci_viviendas_afectadas.csv")
    indeci["viviendas_afectadas"] = indeci["viviendas_afectadas"].astype("Int64")   # enteros (Amazonas queda vacío)
    ruta_lluvia = PROCESADO / "lluvia_departamento_mensual.csv"   # existe solo si se corrió limpiar_piscop.py
    lluvia = pd.read_csv(ruta_lluvia, parse_dates=["fecha"]) if ruta_lluvia.exists() else None

    # ---------- TABLA 1: departamento x año (pobreza + El Niño anual) ----------
    pobreza["departamento"] = pobreza["unidad"].replace({"Lima Metropolitana": "Lima"})
    pobreza = pobreza[pobreza["unidad"] != "Lima Provincias"].drop(columns="unidad")

    clima["anio"] = clima["fecha"].dt.year
    clima_anual = clima.groupby("anio").agg(
        icen_promedio=("icen", "mean"),
        icen_maximo=("icen", "max"),
        oni_promedio=("oni_anomalia", "mean"),
        meses_icen=("icen", "count"),       # 2026 solo tiene 9 meses: hay que tenerlo en cuenta
    ).round(2).reset_index()

    tabla1 = pobreza.merge(clima_anual, on="anio", how="left")
    tabla1 = tabla1[["departamento", "anio", "pobreza_pct", "ingreso_real", "gasto_real",
                     "icen_promedio", "icen_maximo", "oni_promedio", "meses_icen"]]
    if lluvia is not None:   # lluvia total del año y el mes más lluvioso (PISCOp llega hasta 2025)
        lluvia["anio"] = lluvia["fecha"].dt.year
        lluvia_anual = lluvia.groupby(["departamento", "anio"], as_index=False).agg(
            lluvia_anual_mm=("lluvia_mm", "sum"), lluvia_max_mensual_mm=("lluvia_mm", "max")).round(1)
        tabla1 = tabla1.merge(lluvia_anual, on=["departamento", "anio"], how="left")
    # Desempleo (INEI, solo 2022 y 2023). El INEI publica Lima Metropolitana y Callao juntos:
    # esa fila se usa para los dos y se deja una nota.
    desempleo = pd.read_csv(PROCESADO / "desempleo_departamento_2022_2023.csv")
    desempleo = desempleo[desempleo["tipo"] == "departamento"]
    lima_callao = desempleo[desempleo["unidad"] == "Lima Metropolitana y Callao"]
    resto = desempleo[~desempleo["unidad"].isin(["Lima Metropolitana y Callao", "Lima Provincias"])]
    desempleo = pd.concat([resto.assign(departamento=resto["unidad"]),
                           lima_callao.assign(departamento="Lima"),
                           lima_callao.assign(departamento="Callao")])
    desempleo["nota_desempleo"] = desempleo["departamento"].map(
        lambda d: "Lima Metropolitana y Callao juntos (INEI)" if d in ("Lima", "Callao") else "")
    columnas_empleo = ["departamento", "anio", "ocupados_pct", "empleo_adecuado_pct", "subempleo_pct",
                       "desempleo_pct", "nota_desempleo"]
    tabla1 = tabla1.merge(desempleo[columnas_empleo], on=["departamento", "anio"], how="left")
    tabla1.to_csv(PROCESADO / "panel_departamento_anio.csv", index=False)

    # ---------- TABLA 2: departamento x mes (IPC + El Niño mensual), solo 2017 y 2026 ----------
    columnas_ipc = ["var_mensual", "var_acumulada", "var_12m"]
    ipc_dep = ipc[ipc["ciudad"] != "Nacional"].groupby(["fecha", "departamento"], as_index=False)[columnas_ipc].mean()
    ipc_dep[columnas_ipc] = ipc_dep[columnas_ipc].round(3)
    tabla2 = ipc_dep.merge(clima[["fecha", "icen", "oni_anomalia"]], on="fecha", how="left")
    if lluvia is not None:
        tabla2 = tabla2.merge(lluvia[["fecha", "departamento", "lluvia_mm"]], on=["fecha", "departamento"], how="left")
    tabla2.to_csv(PROCESADO / "panel_departamento_mes_ipc.csv", index=False)

    # ---------- TABLA 3: corte 2026 por departamento ----------
    base = pd.DataFrame({"departamento": tabla1["departamento"].unique()})
    pobreza_2025 = tabla1[tabla1.anio == 2025][["departamento", "pobreza_pct", "ingreso_real", "gasto_real"]]
    pobreza_2025.columns = ["departamento", "pobreza_2025", "ingreso_2025", "gasto_2025"]
    ipc_nov = ipc_dep[ipc_dep.fecha == "2026-11-01"][["departamento", "var_12m"]].rename(columns={"var_12m": "ipc_12m_nov2026"})
    tabla3 = (base.merge(pobreza_2025, on="departamento", how="left")
                  .merge(ipc_nov, on="departamento", how="left")
                  .merge(indeci[["departamento", "viviendas_afectadas", "origen"]]
                         .rename(columns={"origen": "origen_viviendas"}), on="departamento", how="left"))
    tabla3.sort_values("departamento").to_csv(PROCESADO / "corte_2026_departamento.csv", index=False)

    print("panel_departamento_anio.csv:", tabla1.shape, "| departamentos:", tabla1.departamento.nunique())
    print("panel_departamento_mes_ipc.csv:", tabla2.shape, "| departamentos:", tabla2.departamento.nunique())
    print("corte_2026_departamento.csv:", tabla3.shape)
    print("Departamentos sin IPC:", sorted(set(base.departamento) - set(ipc_dep.departamento)))


if __name__ == "__main__":
    main()
