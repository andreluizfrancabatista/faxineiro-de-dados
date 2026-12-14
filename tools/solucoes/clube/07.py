import pandas as pd
df = pd.read_csv("calendario.csv")
df["data_jogo"] = pd.to_datetime(df["data_jogo"], format="mixed", dayfirst=True, errors="coerce")
