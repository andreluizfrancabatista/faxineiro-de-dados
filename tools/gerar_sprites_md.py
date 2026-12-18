"""
Faxineiro de Dados - gera SPRITES.md a partir de tools/arte.py.
O texto fixo (guia de estilo, consistência) fica em CABECALHO abaixo.
Uso: python3 tools/gerar_sprites_md.py
"""
import sys
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arte import ARTE  # noqa: E402

DEST = Path(__file__).resolve().parent.parent / "public" / "assets"


def feita(item):
    """A imagem já tem arte final (existe e não é placeholder)?"""
    from ajustar_arte import destino_de, eh_placeholder
    caminho = destino_de(item)
    return caminho.exists() and not eh_placeholder(caminho)


def _feita_antiga(item):
    caminho = DEST / item["caminho"]
    if not caminho.exists():
        return False
    from PIL import Image
    try:
        with Image.open(caminho) as im:
            return "faxineiro:placeholder" not in im.info
    except OSError:
        return False

RAIZ = Path(__file__).resolve().parent.parent

CABECALHO = r'''# Faxineiro de Dados - sprites e arte

Tudo o que foi desenhado para o jogo. Para trocar uma imagem, gere a nova arte e processe com o
`tools/ajustar_arte.py` (abaixo): ele grava no formato final, com o mesmo nome. Não é preciso mexer em código.

**Formatos finais:** WebP para quase tudo (5 a 10 vezes menor que PNG, com ou sem transparência), PNG para os
ícones, o favicon e a cantoneira, e JPEG para o card do site. O formato que vem do Gemini não importa: o script
converte.

**Folhas de referência** ficam em `arte/referencias/`, fora do site e fora do git: elas só servem para anexar
nas gerações. A pasta `arte/originais/` (os JPEGs já processados) também fica fora do git.

Total: **{total} imagens** ({jogo} usadas no jogo + {refs} folhas de referência de personagens, que não
aparecem no jogo).

**Progresso da arte: {feitas} de {total} prontas, {faltam} pendentes.** Na coluna Status, ✅ indica imagem já
gerada e processada e ⬜ indica placeholder. Esta marcação é atualizada sozinha sempre que você roda
`python3 tools/ajustar_arte.py`.

## Como usar este arquivo (fluxo com o Gemini)

1. Abra uma conversa nova no Gemini e cole o **guia de estilo** (seção A) **uma vez só**, no começo. Ele vale
   para a conversa inteira. Use uma conversa por personagem ou por grupo de imagens parecidas.
2. Gere primeiro a **folha de referência** do personagem (seção B) e anexe-a nas gerações seguintes dele.
3. Cole o prompt da imagem (seção C) e gere. A linha em português diz o que a imagem deve mostrar, para você
   conferir o resultado.
4. Baixe o JPEG com o **nome final do arquivo** (por exemplo `valdir-neutro.jpeg` ou `clube-07.jpg`) na pasta
   **`arte/entrada/`** da raiz do projeto (fora de `public/`). Não precisa tirar o fundo nem escolher a pasta
   certa: o nome basta.
5. Ao terminar um lote, rode:
   ```bash
   pip install pillow numpy      # uma vez
   python3 tools/ajustar_arte.py
   ```
   Para cada arquivo de `arte/entrada/`, o script:
   - descobre o destino pelo nome;
   - nas imagens transparentes, tira o fundo verde `#00FF00` e o contorno esverdeado do JPEG (roupas verdes
     dentro do personagem ficam intactas: só some o verde ligado às bordas e o verde puro);
   - encaixa nas dimensões finais sem distorcer e grava o PNG em `public/assets/`;
   - move o original para `arte/originais/` (para refazer depois, se precisar).

   No fim, marca no SPRITES.md as imagens prontas (✅) e mostra quantas ainda são placeholder. `python3 tools/ajustar_arte.py --pendentes` lista
   quais são.
6. Confira no jogo, faça commit e push e, na VPS, `git pull && docker compose up -d --build`.

**Se sobrar fundo verde ou o recorte comer parte do personagem:** refaça a partir do original, mudando a
tolerância (padrão 70; menor remove mais verde):
```bash
python3 tools/ajustar_arte.py --refazer valdir-neutro --tolerancia 55
```
O remove.bg do Canva continua funcionando: um PNG já transparente salvo direto em `public/assets/` é só
redimensionado.

Se apagar um arquivo por engano, `python3 tools/gerar_placeholders.py` recria o placeholder (sem sobrescrever a
arte que já existe). A lista de imagens fica em `tools/arte.py`; este arquivo é gerado por
`python3 tools/gerar_sprites_md.py`.

---

## A. Guia de estilo (colar antes de todos os prompts)

```text
STYLE GUIDE - "Faxineiro de Dados" (retro football sticker album)

Overall look: illustrations for a 1970s-1980s football sticker album, printed on cheap paper.
- Visible halftone printing dots (CMYK rosette) in the mid-tones and shadows; slight ink misregistration
  (1-2 px offset of the color plates) is welcome.
- Saturated colors that are a little faded, as if the album was kept for 40 years; warm aged-paper tint
  in the highlights; subtle paper grain. No modern glossy gradients, no 3D render look.
- Clean bold outlines (dark brown #2A2420, not pure black), simple cel shading in 2-3 tones plus halftone.
- Lighting: soft frontal studio light, like an old team photo; one gentle shadow; no dramatic rim light.
- Framing: subjects centered with breathing room; portraits are head-and-shoulders like classic player
  stickers; scenes are simple, readable at small size (stickers are shown about 140 px wide).
- Metallic accents (frames, trophies, "shiny" stickers) look like printed foil: gold #C9A227 with a soft
  holographic sheen.

Palette for the FOOTBALL CLUB story (Tamandua F.C.):
  grass green #2F7D4A, sun yellow #F2B33D, brick red #C8412F, faded blue #2C5D8F,
  aged cream #F3E6C9, ink brown #2A2420.
Palette for the SPACE COLONY story (Vega-3):
  night navy #1F3550, rust orange #E07A2E, teal #3FA7A3, faded magenta #B04A6F,
  aged cream #F3E6C9, ink brown #2A2420.

DO NOT:
- write any text, letters, numbers or logos inside the image (the game adds all text), unless the prompt
  explicitly asks for specific text;
- use real brands, real club crests, real league or sticker-album brands, real kits or sponsors;
- draw real people or recognizable faces of real people (athletes, celebrities); all characters are fictional;
- add borders or frames unless the prompt asks for a frame (the game adds the sticker frame).
```

## B. Consistência dos personagens

- **Folha de referência primeiro.** Para cada personagem recorrente (as duas protagonistas, Seu Valdir, Tonhão,
  Dona Celeste, Ravi, ORBI e a Comandante Nadir), gere antes o arquivo `*-referencia.png` (frente, perfil, costas
  e três expressões). Escolha a melhor versão e **anexe essa imagem** em todos os prompts seguintes daquele
  personagem, escrevendo "Use the attached reference sheet for consistency" (já incluído nos prompts).
- **Ravi e ORBI** já existem no Normaliza Aí. Se quiser que fiquem iguais, anexe também a arte do Normaliza Aí
  como referência (o estilo muda para o de figurinha retrô; o personagem continua o mesmo).
- **Mesma conversa, mesma sessão:** gere as expressões de um personagem na mesma conversa, uma depois da outra.
- **Fundo transparente:** o Gemini não gera transparência; os prompts já pedem **fundo liso verde #00FF00**,
  que o `tools/ajustar_arte.py` remove. Roupas verde-escuras (como a camisa do Tamanduá) não são afetadas, mas
  evite verde puro e muito claro nas roupas e objetos.
- **Dimensões:** gere numa proporção compatível e deixe o script reduzir. Retratos 360 × 440 (≈ 4:5, gere em
  1024 × 1280 ou 4:5); figurinhas 240 × 320 (3:4, gere em 768 × 1024 ou 3:4); fundos 1920 × 1080 (16:9);
  capas 600 × 820 (≈ 3:4); molduras 264 × 344; ícones 64 × 64 (gere em 512 × 512, 1:1); logo 1200 × 400 (3:1);
  card 1200 × 630 (≈ 1,9:1). As imagens são exibidas menores que isso, então ficam nítidas em telas de alta
  densidade.
- **Figurinhas "brilhantes"** são uma figurinha a mais por fase (não uma variação de outra). O brilho animado é
  feito pelo CSS; o prompt só pede um leve aspecto metalizado.

---

## C. Lista completa

'''

SECOES = OrderedDict([
    ("personagens/", "Personagens (pasta public/assets/personagens/)"),
    ("figurinhas/", "Figurinhas (pasta public/assets/figurinhas/)"),
    ("ui/", "Molduras, cantoneiras, texturas e pacotinho (pasta public/assets/ui/)"),
    ("capas/", "Capas dos álbuns (pasta public/assets/capas/)"),
    ("fundos/", "Fundos das telas (pasta public/assets/fundos/)"),
    ("icones/", "Ícones (pasta public/assets/icones/)"),
    ("", "Logo, card do site e favicon (pasta public/assets/)"),
])


def celula(txt):
    return str(txt).replace("|", "\\|").replace("\n", " ")


def main():
    total = len(ARTE)
    refs = sum(1 for a in ARTE if "referencia" in a["caminho"])
    status = {a["caminho"]: feita(a) for a in ARTE}
    feitas = sum(status.values())
    linhas = [CABECALHO.format(total=total, jogo=total - refs, refs=refs, feitas=feitas, faltam=total - feitas)]
    usados = set()
    for prefixo, titulo in SECOES.items():
        itens = [a for a in ARTE if a["caminho"].startswith(prefixo) and a["caminho"] not in usados
                 and (prefixo or "/" not in a["caminho"])]
        if not itens:
            continue
        prontas = sum(status[a["caminho"]] for a in itens)
        linhas.append(f"### {titulo} ({prontas} de {len(itens)} prontas)\n")
        linhas.append("| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |")
        linhas.append("|---|---|---|---|---|---|---|---|")
        for a in itens:
            usados.add(a["caminho"])
            nome = a["caminho"].split("/")[-1]
            formato = "PNG transparente" if a["transparente"] else "PNG opaco"
            marca = "✅" if status[a["caminho"]] else "⬜"
            linhas.append(f"| {marca} | `{nome}` | `public/assets/{a['caminho']}` | {a['largura']} × {a['altura']} | {formato} | "
                          f"{celula(a['onde'])} | {celula(a['oque'])} | {celula(a['prompt'])} |")
        linhas.append("")
    linhas.append("---\n\n## D. Lista resumida (arquivo e dimensões; [x] = pronta)\n")
    linhas.append("```text")
    for a in ARTE:
        marca = "[x]" if status[a["caminho"]] else "[ ]"
        linhas.append(f"{marca} {a['caminho']:<45} {a['largura']}x{a['altura']}{'  (transparente)' if a['transparente'] else ''}")
    linhas.append("```\n")
    (RAIZ / "SPRITES.md").write_text("\n".join(linhas), encoding="utf-8")
    print(f"SPRITES.md atualizado: {feitas} de {total} imagens prontas.")


if __name__ == "__main__":
    main()
