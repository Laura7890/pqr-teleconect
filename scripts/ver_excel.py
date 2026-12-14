import pandas as pd

df = pd.read_excel("datos/clientes.xlsx")  #
print("Columnas:", list(df.columns))
print(df.head(3))