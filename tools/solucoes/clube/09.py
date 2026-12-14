import pandas as pd
df = pd.read_csv("gols_sofridos.csv")

def chave(s):
    return (s.str.strip().str.lower()
             .str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
             .str.replace(".", "", regex=False))

nomes = {"ipe roxo ec": "Ipê Roxo E.C.", "ipe roxo": "Ipê Roxo E.C.",
         "atletico serra azul": "Atlético Serra Azul", "uniao buriti": "União Buriti",
         "vereda fc": "Vereda F.C.", "vereda": "Vereda F.C.",
         "carcara fc": "Carcará F.C.", "carcara": "Carcará F.C."}
df["adversario"] = chave(df["adversario"]).map(nomes)
comp = {"copa do planalto": "Copa do Planalto", "copa planalto": "Copa do Planalto",
        "amistoso": "Amistoso", "amist": "Amistoso"}
df["competicao"] = chave(df["competicao"]).map(comp)
