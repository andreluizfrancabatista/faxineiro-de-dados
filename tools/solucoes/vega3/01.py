import pandas as pd
df = pd.read_csv("sensores.csv")
total_leituras = len(df)
leituras_sem_valor = df["valor"].isna().sum()
modulo_mais_leituras = df["modulo"].value_counts().idxmax()
sensores_distintos = df["sensor"].nunique()
