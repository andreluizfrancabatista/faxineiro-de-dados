import pandas as pd
df = pd.read_csv("monitoramento.csv")
df["peso_ausente"] = df["peso_kg"].isna()
