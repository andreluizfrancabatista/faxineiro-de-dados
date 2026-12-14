import pandas as pd
df = pd.read_csv("sumulas.csv")
jogos = df.shape[0]
media_gols_mandante = df["gols_mandante"].mean()
jogos_sem_arbitro = df["arbitro"].isna().sum()
colunas_com_ausentes = (df.isna().sum() > 0).sum()
