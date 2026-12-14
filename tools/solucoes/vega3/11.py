import pandas as pd
df = pd.read_csv("manifesto_carga.csv")
df = df.rename(columns={"Código do Item": "codigo_item", "Descrição": "descricao",
                        "Qtd. Enviada": "qtd_enviada", "Massa (kg)": "massa_kg"})
df = df.drop(columns=["Nave", "Campo Reservado", "Qtd. Enviada (cópia)"])
