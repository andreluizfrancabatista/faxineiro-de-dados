import pandas as pd
df = pd.read_csv("sinais_vitais.csv")
df["freq_cardiaca"] = df["freq_cardiaca"].ffill()
