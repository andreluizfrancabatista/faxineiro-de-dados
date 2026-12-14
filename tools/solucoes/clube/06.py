import pandas as pd
df = pd.read_csv("bilheteria.csv", dtype=str)
df["jogo"] = df["jogo"].astype(int)
df["ingressos"] = df["ingressos"].str.strip().str.replace(".", "", regex=False).astype(int)
for col in ["preco", "receita"]:
    df[col] = (df[col].str.replace("R$", "", regex=False)
                      .str.strip()
                      .replace("-", "0")
                      .str.replace(".", "", regex=False)
                      .str.replace(",", ".", regex=False)
                      .astype(float))
