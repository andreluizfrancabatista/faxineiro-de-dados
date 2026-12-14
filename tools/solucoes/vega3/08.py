import pandas as pd
df = pd.read_csv("estufa_texto.csv")
df["responsavel"] = df["responsavel"].str.strip().str.replace(r"\s+", " ", regex=True)
df["cultura"] = df["cultura"].str.strip().str.lower()
