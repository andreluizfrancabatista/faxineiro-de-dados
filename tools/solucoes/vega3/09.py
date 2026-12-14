import pandas as pd
df = pd.read_csv("verificacoes.csv")
numero = df["modulo"].str.extract(r"(\d+)")[0].astype(int)
df["modulo"] = "M" + numero.astype(str)
status = {"ok": "ok", "nominal": "ok", "alerta": "alerta", "atenção": "alerta", "falha": "falha", "pane": "falha"}
df["status"] = df["status"].str.strip().str.lower().map(status)
