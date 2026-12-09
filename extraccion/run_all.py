# Corre todas las extracciones una tras otra.
# Uso:  python extraccion/run_all.py
import bcrp, icen, indeci, inei_otros, inei_precios, mtpe, piscop

PASOS = [icen, bcrp, piscop, inei_precios, inei_otros, mtpe, indeci]

if __name__ == "__main__":
    for modulo in PASOS:
        try:
            modulo.main()
        except Exception as e:  # si una falla, que siga con las demas
            print(f"  ERROR en {modulo.__name__}: {type(e).__name__}: {e}")
    print("\nTerminado. Mira data/raw/manifiesto.csv para ver que se bajo.")
