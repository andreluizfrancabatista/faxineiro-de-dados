import pandas as pd
df = pd.read_csv("relatorio_federacao.csv")
df = df.rename(columns={"Nome do Atleta": "nome_atleta", "Data Nasc.": "data_nascimento",
                        "Nº Camisa": "numero_camisa", "Posição": "posicao"})
df = df[["nome_atleta", "data_nascimento", "numero_camisa", "posicao"]]
