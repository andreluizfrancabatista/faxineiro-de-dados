import pandas as pd
df = pd.read_csv("entregas.csv")
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["item", "lote"], keep="last")
