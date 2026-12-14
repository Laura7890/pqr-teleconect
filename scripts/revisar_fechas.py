import pandas as pd

df = pd.read_csv("datos/procesados.csv")
print(df["fecha"].head(5).to_string())

parseadas = pd.to_datetime(df["fecha"], errors="coerce", utc=True)
print("\nFechas que no se pudieron leer:", parseadas.isna().sum(), "de", len(df))