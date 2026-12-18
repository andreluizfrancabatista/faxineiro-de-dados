import pandas as pd
df = pd.read_csv("radiacao.csv")
df.columns = ["leitura", "modulo", "data_leitura", "radiacao_msv", "blindagem_pct", "operador"]
df = df.drop(columns=["operador"])
df = df.drop_duplicates(subset=["leitura"], keep="last")
df["modulo"] = "M" + df["modulo"].str.extract(r"(\d+)")[0]
# cada formato com o seu format exato (format="mixed" com dayfirst=True troca dia e mês
# também nas datas aaaa-mm-dd, sem aviso: "2026-05-03" viraria 5 de março)
iso = pd.to_datetime(df["data_leitura"], format="%Y-%m-%d", errors="coerce")
br = pd.to_datetime(df["data_leitura"].str.replace(".", "/").str.replace("-", "/"), format="%d/%m/%Y", errors="coerce")
df["data_leitura"] = iso.fillna(br)
df["radiacao_msv"] = (df["radiacao_msv"].str.replace("mSv", "", regex=False).str.strip()
                      .str.replace(",", ".", regex=False).astype(float))
df["blindagem_pct"] = df["blindagem_pct"].str.replace("%", "", regex=False).astype(int)
df = df.dropna(subset=["radiacao_msv"])
df = df[df["radiacao_msv"] >= 0]
df["blindagem_pct"] = df["blindagem_pct"].clip(0, 100)
