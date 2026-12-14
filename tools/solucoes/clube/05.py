import pandas as pd
df = pd.read_csv("socios.csv")
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["nome", "data_nascimento"], keep="last")
