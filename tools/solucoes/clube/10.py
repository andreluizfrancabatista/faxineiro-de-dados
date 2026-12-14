import pandas as pd
df = pd.read_csv("scout.csv")
df = df[(df["idade"] >= 16) & (df["idade"] <= 45)]
df = df[df["gols"] <= df["finalizacoes"]]
df["minutos"] = df["minutos"].clip(0, 120)
