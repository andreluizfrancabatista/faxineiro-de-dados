import pandas as pd
df = pd.read_csv("monitoramento.csv")
df["peso_kg"] = df["peso_kg"].fillna(df["peso_kg"].mean())
