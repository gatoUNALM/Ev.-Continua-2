"""Corre todo el ETL en orden:  python etl/run_etl.py"""
import limpiar_clima, limpiar_bcrp, limpiar_ipc, limpiar_pobreza, limpiar_indeci, limpiar_empleo, limpiar_piscop, integrar

for modulo in (limpiar_clima, limpiar_bcrp, limpiar_ipc, limpiar_pobreza, limpiar_indeci, limpiar_empleo, limpiar_piscop, integrar):
    print(f"\n=== {modulo.__name__} ===")
    modulo.main()
