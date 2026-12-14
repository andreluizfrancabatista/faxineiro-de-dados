import pandas as pd
df = pd.read_csv("elenco_texto.csv")
df["nome"] = df["nome"].str.strip().str.replace(r"\s+", " ", regex=True)
df["posicao"] = df["posicao"].str.strip().str.lower()
