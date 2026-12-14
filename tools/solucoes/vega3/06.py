import pandas as pd
df = pd.read_csv("energia.csv")
for col in ["consumo", "geracao_solar"]:
    df[col] = (df[col].str.lower().str.replace("kwh", "", regex=False).str.strip()
                      .str.replace(".", "", regex=False).str.replace(",", ".", regex=False).astype(float))
df["bateria"] = df["bateria"].str.replace("%", "", regex=False).astype(int)
