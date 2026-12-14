import pandas as pd
df = pd.read_csv("sinais_vitais.csv")
df = df.dropna(subset=["freq_cardiaca"])
