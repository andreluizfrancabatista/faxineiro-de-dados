import pandas as pd
df = pd.read_csv("radiacao.csv")
df.columns = ["leitura", "modulo", "data_leitura", "radiacao_msv", "blindagem_pct", "operador"]
df = df.drop(columns=["operador"])
df = df.drop_duplicates(subset=["leitura"], keep="last")
df["modulo"] = "M" + df["modulo"].str.extract(r"(\d+)")[0]
df["data_leitura"] = pd.to_datetime(df["data_leitura"], format="mixed", dayfirst=True)
df["radiacao_msv"] = (df["radiacao_msv"].str.replace("mSv", "", regex=False).str.strip()
                      .str.replace(",", ".", regex=False).astype(float))
df["blindagem_pct"] = df["blindagem_pct"].str.replace("%", "", regex=False).astype(int)
df = df.dropna(subset=["radiacao_msv"])
df = df[df["radiacao_msv"] >= 0]
df["blindagem_pct"] = df["blindagem_pct"].clip(0, 100)
