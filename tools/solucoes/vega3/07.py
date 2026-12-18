import pandas as pd
df = pd.read_csv("telemetria.csv")
# cada formato com o seu format exato (format="mixed" com dayfirst=True troca dia e mês
# também nas datas aaaa-mm-dd, sem aviso: "2026-05-03" viraria 5 de março)
iso = pd.to_datetime(df["recebido_em"], format="%Y-%m-%d", errors="coerce")
br = pd.to_datetime(df["recebido_em"].str.replace(".", "/").str.replace("-", "/"), format="%d/%m/%Y", errors="coerce")
df["recebido_em"] = iso.fillna(br)
