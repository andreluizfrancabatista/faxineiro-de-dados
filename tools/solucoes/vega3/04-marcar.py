import pandas as pd
df = pd.read_csv("sinais_vitais.csv")
df["fc_ausente"] = df["freq_cardiaca"].isna()
