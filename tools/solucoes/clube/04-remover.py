import pandas as pd
df = pd.read_csv("monitoramento.csv")
df = df.dropna(subset=["peso_kg"])
