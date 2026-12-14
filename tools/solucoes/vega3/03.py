import pandas as pd
df = pd.read_csv("estufa.csv")
df = df.dropna(subset=["canteiro"])
df["massa_kg"] = df["massa_kg"].fillna(df["massa_kg"].median())
df["canteiro"] = df["canteiro"].astype(int)
