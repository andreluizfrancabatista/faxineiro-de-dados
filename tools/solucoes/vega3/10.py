import pandas as pd
df = pd.read_csv("sensores_habitat.csv")
df = df[df["temperatura_c"] >= -273.15]
df = df[df["pressao_kpa"] >= 0]
df["oxigenio_pct"] = df["oxigenio_pct"].clip(0, 100)
