import pandas as pd
df = pd.read_csv("elenco.csv")
total_atletas = len(df)
sem_posicao = df["posicao"].isna().sum()
altura_mediana = df["altura_cm"].median()
posicao_mais_comum = df["posicao"].value_counts().idxmax()
