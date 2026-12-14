import pandas as pd
df = pd.read_csv("telemetria.csv")
df["recebido_em"] = pd.to_datetime(df["recebido_em"], format="mixed", dayfirst=True, errors="coerce")
