import pandas as pd
df = pd.read_csv("treino_gps.csv")
df = df.dropna(subset=["atleta_id"])
df["distancia_km"] = df["distancia_km"].fillna(df["distancia_km"].median())
df["atleta_id"] = df["atleta_id"].astype(int)
