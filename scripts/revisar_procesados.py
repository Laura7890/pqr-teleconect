import pandas as pd

df = pd.read_csv("datos/procesados.csv")
print("Total de filas:", len(df))
print("\nTipos:\n", df["tipo"].value_counts())
print("\nCategorías:\n", df["categoria"].value_counts())
print("\nRemitentes validados:\n", df["notas"].value_counts())
print("\nCon nombre detectado:", df["nombre"].notna().sum())
print("Con cédula detectada:", df["cedula"].notna().sum())
print("Con teléfono detectado:", df["telefono"].notna().sum())