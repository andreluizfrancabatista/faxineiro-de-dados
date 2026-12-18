import pandas as pd
df = pd.read_csv("reforcos.csv")
df.columns = ["nome", "posicao", "idade", "data_avaliacao", "nota_tecnica", "salario_pedido", "clube_atual"]
df = df.drop(columns=["clube_atual"])
df = df.drop_duplicates(subset=["nome"], keep="last")
df["posicao"] = df["posicao"].str.strip().str.lower().replace(
    {"gol": "goleiro", "zag": "zagueiro", "mei": "meia", "ata": "atacante"})
# cada formato com o seu format exato (format="mixed" com dayfirst=True troca dia e mês
# também nas datas aaaa-mm-dd, sem aviso: "2026-05-03" viraria 5 de março)
iso = pd.to_datetime(df["data_avaliacao"], format="%Y-%m-%d", errors="coerce")
br = pd.to_datetime(df["data_avaliacao"].str.replace(".", "/").str.replace("-", "/"), format="%d/%m/%Y", errors="coerce")
df["data_avaliacao"] = iso.fillna(br)
df["nota_tecnica"] = df["nota_tecnica"].str.replace(",", ".", regex=False).astype(float)
df["salario_pedido"] = (df["salario_pedido"].str.replace("R$", "", regex=False).str.strip()
                        .str.replace(".", "", regex=False).str.replace(",", ".", regex=False).astype(float))
df = df.dropna(subset=["nota_tecnica"])
df = df[(df["idade"] >= 16) & (df["idade"] <= 45)]
df = df[(df["nota_tecnica"] >= 0) & (df["nota_tecnica"] <= 10)]
