import pandas as pd
df = pd.read_csv("estoque.csv")
itens = df.shape[0]
sem_validade = df["validade"].isna().sum()
categoria_mais_comum = df["categoria"].value_counts().idxmax()
quantidade_maxima = df["quantidade"].max()
