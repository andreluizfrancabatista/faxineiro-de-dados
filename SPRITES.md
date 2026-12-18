# Faxineiro de Dados - sprites e arte

Tudo o que foi desenhado para o jogo. Para trocar uma imagem, gere a nova arte e processe com o
`tools/ajustar_arte.py` (abaixo): ele grava no formato final, com o mesmo nome. Não é preciso mexer em código.

**Formatos finais:** WebP para quase tudo (5 a 10 vezes menor que PNG, com ou sem transparência), PNG para os
ícones, o favicon e a cantoneira, e JPEG para o card do site. O formato que vem do Gemini não importa: o script
converte.

**Folhas de referência** ficam em `arte/referencias/`, fora do site e fora do git: elas só servem para anexar
nas gerações. A pasta `arte/originais/` (os JPEGs já processados) também fica fora do git.

Total: **124 imagens** (116 usadas no jogo + 8 folhas de referência de personagens, que não
aparecem no jogo).

**Progresso da arte: 124 de 124 prontas, 0 pendentes.** Na coluna Status, ✅ indica imagem já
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


### Personagens (pasta public/assets/personagens/) (28 de 28 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `clube-protagonista-referencia.png` | `public/assets/personagens/clube-protagonista-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Protagonista do clube (cientista de dados do Tamanduá F.C.) (frente, perfil, costas e 3 expressões) | Character reference sheet of a young adult data scientist of ambiguous gender, short curly dark hair, round glasses, wearing the club's green-and-yellow training jacket over a white t-shirt, a lanyard with a club staff badge (no readable text), holding a worn clipboard with a laptop sticker. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `clube-protagonista-neutro.webp` | `public/assets/personagens/clube-protagonista-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Protagonista do clube (cientista de dados do Tamanduá F.C.), expressão neutra | a young adult data scientist of ambiguous gender, short curly dark hair, round glasses, wearing the club's green-and-yellow training jacket over a white t-shirt, a lanyard with a club staff badge (no readable text), holding a worn clipboard with a laptop sticker. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `clube-protagonista-concentrado.webp` | `public/assets/personagens/clube-protagonista-concentrado.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Protagonista do clube (cientista de dados do Tamanduá F.C.), expressão concentrada | a young adult data scientist of ambiguous gender, short curly dark hair, round glasses, wearing the club's green-and-yellow training jacket over a white t-shirt, a lanyard with a club staff badge (no readable text), holding a worn clipboard with a laptop sticker. Focused expression, eyebrows slightly lowered, looking at something off-frame, one hand near the chin. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `clube-protagonista-comemorando.webp` | `public/assets/personagens/clube-protagonista-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Protagonista do clube (cientista de dados do Tamanduá F.C.), expressão comemorando | a young adult data scientist of ambiguous gender, short curly dark hair, round glasses, wearing the club's green-and-yellow training jacket over a white t-shirt, a lanyard with a club staff badge (no readable text), holding a worn clipboard with a laptop sticker. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `clube-protagonista-frustrado.webp` | `public/assets/personagens/clube-protagonista-frustrado.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Protagonista do clube (cientista de dados do Tamanduá F.C.), expressão frustrada | a young adult data scientist of ambiguous gender, short curly dark hair, round glasses, wearing the club's green-and-yellow training jacket over a white t-shirt, a lanyard with a club staff badge (no readable text), holding a worn clipboard with a laptop sticker. Frustrated expression, hand on forehead, lips pressed, but still light-hearted, not sad. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `vega3-protagonista-referencia.png` | `public/assets/personagens/vega3-protagonista-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Kai, protagonista da Vega-3 (nova cientista de dados da colônia) (frente, perfil, costas e 3 expressões) | Character reference sheet of Kai, a young woman data scientist on a space colony, straight black hair in a short ponytail, warm brown skin, orange-and-navy colony jumpsuit with a round mission patch (no text), a small tablet clipped to the sleeve. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `vega3-protagonista-neutro.webp` | `public/assets/personagens/vega3-protagonista-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Kai, protagonista da Vega-3 (nova cientista de dados da colônia), expressão neutra | Kai, a young woman data scientist on a space colony, straight black hair in a short ponytail, warm brown skin, orange-and-navy colony jumpsuit with a round mission patch (no text), a small tablet clipped to the sleeve. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `vega3-protagonista-concentrado.webp` | `public/assets/personagens/vega3-protagonista-concentrado.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Kai, protagonista da Vega-3 (nova cientista de dados da colônia), expressão concentrada | Kai, a young woman data scientist on a space colony, straight black hair in a short ponytail, warm brown skin, orange-and-navy colony jumpsuit with a round mission patch (no text), a small tablet clipped to the sleeve. Focused expression, eyebrows slightly lowered, looking at something off-frame, one hand near the chin. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `vega3-protagonista-comemorando.webp` | `public/assets/personagens/vega3-protagonista-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Kai, protagonista da Vega-3 (nova cientista de dados da colônia), expressão comemorando | Kai, a young woman data scientist on a space colony, straight black hair in a short ponytail, warm brown skin, orange-and-navy colony jumpsuit with a round mission patch (no text), a small tablet clipped to the sleeve. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `vega3-protagonista-frustrado.webp` | `public/assets/personagens/vega3-protagonista-frustrado.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Kai, protagonista da Vega-3 (nova cientista de dados da colônia), expressão frustrada | Kai, a young woman data scientist on a space colony, straight black hair in a short ponytail, warm brown skin, orange-and-navy colony jumpsuit with a round mission patch (no text), a small tablet clipped to the sleeve. Frustrated expression, hand on forehead, lips pressed, but still light-hearted, not sad. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `valdir-referencia.png` | `public/assets/personagens/valdir-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Seu Valdir, técnico do Tamanduá (frente, perfil, costas e 3 expressões) | Character reference sheet of Seu Valdir, a stocky man in his sixties, grey mustache, flat cap, old tracksuit in faded green, whistle around the neck, holding a tactics board. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `valdir-neutro.webp` | `public/assets/personagens/valdir-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Seu Valdir, técnico do Tamanduá, expressão neutra | Seu Valdir, a stocky man in his sixties, grey mustache, flat cap, old tracksuit in faded green, whistle around the neck, holding a tactics board. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `valdir-comemorando.webp` | `public/assets/personagens/valdir-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Seu Valdir, técnico do Tamanduá, expressão comemorando | Seu Valdir, a stocky man in his sixties, grey mustache, flat cap, old tracksuit in faded green, whistle around the neck, holding a tactics board. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `tonhao-referencia.png` | `public/assets/personagens/tonhao-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Tonhão, capitão do Tamanduá (frente, perfil, costas e 3 expressões) | Character reference sheet of Tonhao, a tall broad-shouldered amateur footballer in his thirties, shaved head, captain armband, green-and-yellow striped jersey with no logos. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `tonhao-neutro.webp` | `public/assets/personagens/tonhao-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Tonhão, capitão do Tamanduá, expressão neutra | Tonhao, a tall broad-shouldered amateur footballer in his thirties, shaved head, captain armband, green-and-yellow striped jersey with no logos. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `tonhao-comemorando.webp` | `public/assets/personagens/tonhao-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Tonhão, capitão do Tamanduá, expressão comemorando | Tonhao, a tall broad-shouldered amateur footballer in his thirties, shaved head, captain armband, green-and-yellow striped jersey with no logos. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `celeste-referencia.png` | `public/assets/personagens/celeste-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Dona Celeste, presidente do clube (frente, perfil, costas e 3 expressões) | Character reference sheet of Dona Celeste, a sharp woman in her fifties, silver bob haircut, reading glasses on a chain, blazer with a small green pin shaped like an anteater. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `celeste-neutro.webp` | `public/assets/personagens/celeste-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Dona Celeste, presidente do clube, expressão neutra | Dona Celeste, a sharp woman in her fifties, silver bob haircut, reading glasses on a chain, blazer with a small green pin shaped like an anteater. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `celeste-comemorando.webp` | `public/assets/personagens/celeste-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Dona Celeste, presidente do clube, expressão comemorando | Dona Celeste, a sharp woman in her fifties, silver bob haircut, reading glasses on a chain, blazer with a small green pin shaped like an anteater. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `ravi-referencia.png` | `public/assets/personagens/ravi-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Ravi, engenheiro da colônia (mesmo personagem do Normaliza Aí) (frente, perfil, costas e 3 expressões) | Character reference sheet of Ravi, the colony engineer: man in his thirties, short dark hair, light beard, grey engineer coveralls with tool belt, a wrench in the hand, friendly tired eyes. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `ravi-neutro.webp` | `public/assets/personagens/ravi-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Ravi, engenheiro da colônia (mesmo personagem do Normaliza Aí), expressão neutra | Ravi, the colony engineer: man in his thirties, short dark hair, light beard, grey engineer coveralls with tool belt, a wrench in the hand, friendly tired eyes. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `ravi-comemorando.webp` | `public/assets/personagens/ravi-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Ravi, engenheiro da colônia (mesmo personagem do Normaliza Aí), expressão comemorando | Ravi, the colony engineer: man in his thirties, short dark hair, light beard, grey engineer coveralls with tool belt, a wrench in the hand, friendly tired eyes. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `orbi-referencia.png` | `public/assets/personagens/orbi-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: ORBI, a IA da colônia (mesma do Normaliza Aí) (frente, perfil, costas e 3 expressões) | Character reference sheet of ORBI, the colony's AI, depicted as a small floating spherical robot with one big round cyan screen-eye, white and orange casing, tiny antenna. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `orbi-neutro.webp` | `public/assets/personagens/orbi-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | ORBI, a IA da colônia (mesma do Normaliza Aí), expressão neutra | ORBI, the colony's AI, depicted as a small floating spherical robot with one big round cyan screen-eye, white and orange casing, tiny antenna. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `orbi-comemorando.webp` | `public/assets/personagens/orbi-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | ORBI, a IA da colônia (mesma do Normaliza Aí), expressão comemorando | ORBI, the colony's AI, depicted as a small floating spherical robot with one big round cyan screen-eye, white and orange casing, tiny antenna. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `nadir-referencia.png` | `public/assets/personagens/nadir-referencia.png` | 1200 × 800 | PNG opaco | não aparece no jogo; serve para manter a consistência | FOLHA DE REFERÊNCIA: Comandante Nadir, comandante da Vega-3 (frente, perfil, costas e 3 expressões) | Character reference sheet of Commander Nadir, a woman in her late forties, very short grey hair, navy commander uniform with orange shoulder stripes, calm and serious, arms crossed. Show the same character three times in full body: front view, side view and back view, plus three small head close-ups with different expressions along the bottom. Plain light cream background (#F3E6C9), even lighting, no text labels. |
| ✅ | `nadir-neutro.webp` | `public/assets/personagens/nadir-neutro.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Comandante Nadir, comandante da Vega-3, expressão neutra | Commander Nadir, a woman in her late forties, very short grey hair, navy commander uniform with orange shoulder stripes, calm and serious, arms crossed. Calm neutral expression, slight friendly smile. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |
| ✅ | `nadir-comemorando.webp` | `public/assets/personagens/nadir-comemorando.webp` | 360 × 440 | PNG transparente | cena da fase (balões de fala), mapa e telas de resultado | Comandante Nadir, comandante da Vega-3, expressão comemorando | Commander Nadir, a woman in her late forties, very short grey hair, navy commander uniform with orange shoulder stripes, calm and serious, arms crossed. Celebrating, big open smile, one fist raised. Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, plain flat background in pure #00FF00 green for later removal (or transparent if supported). Use the attached reference sheet for consistency. |

### Figurinhas (pasta public/assets/figurinhas/) (72 de 72 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `clube-01.webp` | `public/assets/figurinhas/clube-01.webp` | 240 × 320 | PNG opaco | álbum clube, nº 1 (fase 1) | Figurinha: Seu Valdir, técnico | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Seu Valdir (see reference) on the sideline, shouting instructions. |
| ✅ | `clube-02.webp` | `public/assets/figurinhas/clube-02.webp` | 240 × 320 | PNG opaco | álbum clube, nº 2 (fase 1) | Figurinha: Dona Celeste, presidente | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Dona Celeste (see reference) in the club office, holding a folder. |
| ✅ | `clube-03.webp` | `public/assets/figurinhas/clube-03.webp` | 240 × 320 | PNG opaco | álbum clube, nº 3 (fase 2) | Figurinha: Tonhão, capitão | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Tonhao (see reference) posing with arms crossed on the pitch. |
| ✅ | `clube-04.webp` | `public/assets/figurinhas/clube-04.webp` | 240 × 320 | PNG opaco | álbum clube, nº 4 (fase 2) | Figurinha: Estádio Municipal de Vila Serena | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. small amateur stadium with one wooden covered stand, floodlights, hills behind. |
| ✅ | `clube-05.webp` | `public/assets/figurinhas/clube-05.webp` | 240 × 320 | PNG opaco | álbum clube, nº 5 (fase 3) | Figurinha: Rato, volante | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of a wiry young defensive midfielder nicknamed Rato, messy hair, green-and-yellow jersey. |
| ✅ | `clube-06.webp` | `public/assets/figurinhas/clube-06.webp` | 240 × 320 | PNG opaco | álbum clube, nº 6 (fase 3) | Figurinha: Colete de GPS | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a black GPS tracking vest for footballers lying on a wooden bench, a small device on the back. |
| ✅ | `clube-07.webp` | `public/assets/figurinhas/clube-07.webp` | 240 × 320 | PNG opaco | álbum clube, nº 7 (fase 4) | Figurinha: Paredão, goleiro | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of a huge goalkeeper nicknamed Paredao, orange goalkeeper jersey, big gloves. |
| ✅ | `clube-08.webp` | `public/assets/figurinhas/clube-08.webp` | 240 × 320 | PNG opaco | álbum clube, nº 8 (fase 4) | Figurinha: A balança | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. an old mechanical bathroom scale in a locker room, tiled wall. |
| ✅ | `clube-09.webp` | `public/assets/figurinhas/clube-09.webp` | 240 × 320 | PNG opaco | álbum clube, nº 9 (fase 5) | Figurinha: Seu Juvenal, sócio nº 1 | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of an elderly fan in a green cap holding a radio to his ear. |
| ✅ | `clube-10.webp` | `public/assets/figurinhas/clube-10.webp` | 240 × 320 | PNG opaco | álbum clube, nº 10 (fase 5) | Figurinha: Carteirinha de sócio | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a laminated membership card of a football club with an anteater emblem, no readable text. |
| ✅ | `clube-11.webp` | `public/assets/figurinhas/clube-11.webp` | 240 × 320 | PNG opaco | álbum clube, nº 11 (fase 6) | Figurinha: Bilheteria | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a small ticket booth window of an amateur stadium, paper tickets in a box. |
| ✅ | `clube-12.webp` | `public/assets/figurinhas/clube-12.webp` | 240 × 320 | PNG opaco | álbum clube, nº 12 (fase 6) | Figurinha: Uniforme novo | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a new green-and-yellow striped football jersey on a hanger, no logos. |
| ✅ | `clube-13.webp` | `public/assets/figurinhas/clube-13.webp` | 240 × 320 | PNG opaco | álbum clube, nº 13 (fase 7) | Figurinha: Calendário da Copa | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a paper wall calendar with match days circled in red, no readable text. |
| ✅ | `clube-14.webp` | `public/assets/figurinhas/clube-14.webp` | 240 × 320 | PNG opaco | álbum clube, nº 14 (fase 7) | Figurinha: Kombi do time | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. an old cream-and-green van with roof rack carrying kit bags, dusty road. |
| ✅ | `clube-15.webp` | `public/assets/figurinhas/clube-15.webp` | 240 × 320 | PNG opaco | álbum clube, nº 15 (fase 8) | Figurinha: Lateral Foguinho | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of a fast red-haired full-back nicknamed Foguinho, running. |
| ✅ | `clube-16.webp` | `public/assets/figurinhas/clube-16.webp` | 240 × 320 | PNG opaco | álbum clube, nº 16 (fase 8) | Figurinha: Zaga titular | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. group sticker of two central defenders side by side, arms crossed, serious. |
| ✅ | `clube-17.webp` | `public/assets/figurinhas/clube-17.webp` | 240 × 320 | PNG opaco | álbum clube, nº 17 (fase 9) | Figurinha: Mascote Tamanduá | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a cheerful person in a giant-anteater mascot costume waving, green scarf. |
| ✅ | `clube-18.webp` | `public/assets/figurinhas/clube-18.webp` | 240 × 320 | PNG opaco | álbum clube, nº 18 (fase 9) | Figurinha: Prancheta tática | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a tactics board with magnetic pieces and arrows drawn, no readable text. |
| ✅ | `clube-19.webp` | `public/assets/figurinhas/clube-19.webp` | 240 × 320 | PNG opaco | álbum clube, nº 19 (fase 10) | Figurinha: Artilheiro Bigode | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of a striker with a thick mustache nicknamed Bigode, celebrating. |
| ✅ | `clube-20.webp` | `public/assets/figurinhas/clube-20.webp` | 240 × 320 | PNG opaco | álbum clube, nº 20 (fase 10) | Figurinha: Scout | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a clipboard with a match scouting sheet, a pencil and a stopwatch, no readable text. |
| ✅ | `clube-21.webp` | `public/assets/figurinhas/clube-21.webp` | 240 × 320 | PNG opaco | álbum clube, nº 21 (fase 11) | Figurinha: Taça da Copa do Planalto | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a shiny silver-and-gold amateur cup trophy with two handles on a velvet stand. |
| ✅ | `clube-22.webp` | `public/assets/figurinhas/clube-22.webp` | 240 × 320 | PNG opaco | álbum clube, nº 22 (fase 11) | Figurinha: Elenco inscrito | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. team photo sticker: 11 players in two rows, green-and-yellow jerseys, faces small and generic. |
| ✅ | `clube-23.webp` | `public/assets/figurinhas/clube-23.webp` | 240 × 320 | PNG opaco | álbum clube, nº 23 (fase 12) | Figurinha: Escalação da final | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. locker room whiteboard with a formation drawn with magnets, kit bags below. |
| ✅ | `clube-24.webp` | `public/assets/figurinhas/clube-24.webp` | 240 × 320 | PNG opaco | álbum clube, nº 24 (fase 12) | Figurinha: Comemoração no vestiário | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. players celebrating in a locker room, water bottles spraying, confetti. |
| ✅ | `clube-b01.webp` | `public/assets/figurinhas/clube-b01.webp` | 240 × 320 | PNG opaco | álbum clube, nº 25 (brilhante da fase 1) | Figurinha BRILHANTE: A planilha do elenco | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a messy old spreadsheet printed on paper with coffee stains, a magnifying glass on top. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b02.webp` | `public/assets/figurinhas/clube-b02.webp` | 240 × 320 | PNG opaco | álbum clube, nº 26 (brilhante da fase 2) | Figurinha BRILHANTE: Torcida na chuva | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. small crowd of fans under umbrellas in a wooden stand, green flags. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b03.webp` | `public/assets/figurinhas/clube-b03.webp` | 240 × 320 | PNG opaco | álbum clube, nº 27 (brilhante da fase 3) | Figurinha BRILHANTE: Treino ao amanhecer | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. players jogging on a misty pitch at sunrise, long shadows. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b04.webp` | `public/assets/figurinhas/clube-b04.webp` | 240 × 320 | PNG opaco | álbum clube, nº 28 (brilhante da fase 4) | Figurinha BRILHANTE: Defesa de pênalti | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. goalkeeper in orange diving to save a penalty, ball touching the glove. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b05.webp` | `public/assets/figurinhas/clube-b05.webp` | 240 × 320 | PNG opaco | álbum clube, nº 29 (brilhante da fase 5) | Figurinha BRILHANTE: Bandeirão da torcida | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. huge green-and-yellow banner with an anteater drawing waved by fans. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b06.webp` | `public/assets/figurinhas/clube-b06.webp` | 240 × 320 | PNG opaco | álbum clube, nº 30 (brilhante da fase 6) | Figurinha BRILHANTE: Primeira vitória em casa | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. players hugging at the center of the pitch, fans cheering. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b07.webp` | `public/assets/figurinhas/clube-b07.webp` | 240 × 320 | PNG opaco | álbum clube, nº 31 (brilhante da fase 7) | Figurinha BRILHANTE: Viagem para Serra Azul | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. the team van on a mountain road with blue hills, sunset. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b08.webp` | `public/assets/figurinhas/clube-b08.webp` | 240 × 320 | PNG opaco | álbum clube, nº 32 (brilhante da fase 8) | Figurinha BRILHANTE: Golaço de falta | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. free kick curling over a wall of players into the top corner. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b09.webp` | `public/assets/figurinhas/clube-b09.webp` | 240 × 320 | PNG opaco | álbum clube, nº 33 (brilhante da fase 9) | Figurinha BRILHANTE: Virada contra o Carcará | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. player sliding on knees celebrating, scoreboard blurred in the back. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b10.webp` | `public/assets/figurinhas/clube-b10.webp` | 240 × 320 | PNG opaco | álbum clube, nº 34 (brilhante da fase 10) | Figurinha BRILHANTE: Hat-trick do Bigode | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. the mustached striker holding the match ball and three fingers up. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b11.webp` | `public/assets/figurinhas/clube-b11.webp` | 240 × 320 | PNG opaco | álbum clube, nº 35 (brilhante da fase 11) | Figurinha BRILHANTE: Classificação para a final | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. players jumping together, fireworks over the small stadium. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `clube-b12.webp` | `public/assets/figurinhas/clube-b12.webp` | 240 × 320 | PNG opaco | álbum clube, nº 36 (brilhante da fase 12) | Figurinha BRILHANTE: Tamanduá campeão! | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. captain lifting the cup with the whole team, confetti, golden light. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-01.webp` | `public/assets/figurinhas/vega3-01.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 1 (fase 1) | Figurinha: Comandante Nadir | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Commander Nadir (see reference) on the command deck. |
| ✅ | `vega3-02.webp` | `public/assets/figurinhas/vega3-02.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 2 (fase 1) | Figurinha: ORBI | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of ORBI (see reference) floating near a control panel. |
| ✅ | `vega3-03.webp` | `public/assets/figurinhas/vega3-03.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 3 (fase 2) | Figurinha: Ravi, engenheiro | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Ravi (see reference) fixing a pipe with a wrench. |
| ✅ | `vega3-04.webp` | `public/assets/figurinhas/vega3-04.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 4 (fase 2) | Figurinha: Almoxarifado | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. colony storage room with labeled crates (no readable text) on metal shelves. |
| ✅ | `vega3-05.webp` | `public/assets/figurinhas/vega3-05.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 5 (fase 3) | Figurinha: Estufa hidropônica | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. hydroponic greenhouse module with rows of green plants under purple grow lights. |
| ✅ | `vega3-06.webp` | `public/assets/figurinhas/vega3-06.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 6 (fase 3) | Figurinha: Canteiro 7 | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a single hydroponic bed with lettuce, a small number plate with no readable text. |
| ✅ | `vega3-07.webp` | `public/assets/figurinhas/vega3-07.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 7 (fase 4) | Figurinha: Dra. Iris, médica | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of the colony doctor, a woman with braided hair and a white coat over a jumpsuit. |
| ✅ | `vega3-08.webp` | `public/assets/figurinhas/vega3-08.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 8 (fase 4) | Figurinha: Enfermaria | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. small clean infirmary module with one bed and a heart monitor. |
| ✅ | `vega3-09.webp` | `public/assets/figurinhas/vega3-09.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 9 (fase 5) | Figurinha: Tainá, botânica | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Taina, a young botanist with freckles holding a seedling. |
| ✅ | `vega3-10.webp` | `public/assets/figurinhas/vega3-10.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 10 (fase 5) | Figurinha: Filtro de CO2 | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a cylindrical CO2 scrubber filter cartridge, metallic with orange stripes. |
| ✅ | `vega3-11.webp` | `public/assets/figurinhas/vega3-11.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 11 (fase 6) | Figurinha: Painéis solares | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. solar panel array on a rocky alien plain, ringed planet in the sky. |
| ✅ | `vega3-12.webp` | `public/assets/figurinhas/vega3-12.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 12 (fase 6) | Figurinha: Bateria principal | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. large battery bank with glowing charge indicators. |
| ✅ | `vega3-13.webp` | `public/assets/figurinhas/vega3-13.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 13 (fase 7) | Figurinha: Sonda Kepler-Ø | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a small deep-space probe with a dish antenna flying past a nebula. |
| ✅ | `vega3-14.webp` | `public/assets/figurinhas/vega3-14.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 14 (fase 7) | Figurinha: Antena de telemetria | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. tall telemetry dish antenna on the colony roof, stars above. |
| ✅ | `vega3-15.webp` | `public/assets/figurinhas/vega3-15.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 15 (fase 8) | Figurinha: Oto, técnico da estufa | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. portrait sticker of Oto, a cheerful bald greenhouse technician with gloves. |
| ✅ | `vega3-16.webp` | `public/assets/figurinhas/vega3-16.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 16 (fase 8) | Figurinha: Alface crespa | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a single curly lettuce head in a hydroponic cup, water droplets. |
| ✅ | `vega3-17.webp` | `public/assets/figurinhas/vega3-17.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 17 (fase 9) | Figurinha: Módulo M4 | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. exterior of a cylindrical habitat module with a big painted number four (only the digit). |
| ✅ | `vega3-18.webp` | `public/assets/figurinhas/vega3-18.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 18 (fase 9) | Figurinha: Painel de status | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. wall control panel with six round status lights, green, yellow and red. |
| ✅ | `vega3-19.webp` | `public/assets/figurinhas/vega3-19.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 19 (fase 10) | Figurinha: Sensor de oxigênio | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. small wall-mounted oxygen sensor device with a cyan display (no text). |
| ✅ | `vega3-20.webp` | `public/assets/figurinhas/vega3-20.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 20 (fase 10) | Figurinha: Termômetro do habitat | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a retro-futuristic dial thermometer on a metal wall. |
| ✅ | `vega3-21.webp` | `public/assets/figurinhas/vega3-21.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 21 (fase 11) | Figurinha: Cargueira Albatroz | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a bulky cargo spaceship with long wings landing on a pad, dust clouds. |
| ✅ | `vega3-22.webp` | `public/assets/figurinhas/vega3-22.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 22 (fase 11) | Figurinha: Peças do escudo | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. radiation shield panels stacked on a cart, hexagonal pattern. |
| ✅ | `vega3-23.webp` | `public/assets/figurinhas/vega3-23.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 23 (fase 12) | Figurinha: Abrigo do módulo seguro | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. crew members sitting together inside a shielded module, warm light. |
| ✅ | `vega3-24.webp` | `public/assets/figurinhas/vega3-24.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 24 (fase 12) | Figurinha: Aurora da tempestade | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a huge green and magenta aurora over the colony domes during a solar storm. |
| ✅ | `vega3-b01.webp` | `public/assets/figurinhas/vega3-b01.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 25 (brilhante da fase 1) | Figurinha BRILHANTE: Chegada à Vega-3 | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a shuttle approaching the colony domes on a red rocky planet. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b02.webp` | `public/assets/figurinhas/vega3-b02.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 26 (brilhante da fase 2) | Figurinha BRILHANTE: Café solúvel (raro) | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a single precious jar of instant coffee floating in a beam of light, comic reverence. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b03.webp` | `public/assets/figurinhas/vega3-b03.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 27 (brilhante da fase 3) | Figurinha BRILHANTE: Primeira colheita | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. a crew member holding a basket of fresh vegetables in the greenhouse. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b04.webp` | `public/assets/figurinhas/vega3-b04.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 28 (brilhante da fase 4) | Figurinha BRILHANTE: Tainá recuperada | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. Taina smiling and sitting up in the infirmary bed, giving a thumbs up. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b05.webp` | `public/assets/figurinhas/vega3-b05.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 29 (brilhante da fase 5) | Figurinha BRILHANTE: Rádio da colônia | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. an old-style radio transceiver with a coiled microphone on a console. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b06.webp` | `public/assets/figurinhas/vega3-b06.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 30 (brilhante da fase 6) | Figurinha BRILHANTE: A cafeteira do Ravi | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. an oversized improvised coffee machine with cables and a power gauge, steam. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b07.webp` | `public/assets/figurinhas/vega3-b07.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 31 (brilhante da fase 7) | Figurinha BRILHANTE: Alerta de tempestade | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. the command room bathed in red alert light, screens showing a sun flare. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b08.webp` | `public/assets/figurinhas/vega3-b08.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 32 (brilhante da fase 8) | Figurinha BRILHANTE: Jantar fresco | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. the crew eating fresh salad around a round table, laughing. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b09.webp` | `public/assets/figurinhas/vega3-b09.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 33 (brilhante da fase 9) | Figurinha BRILHANTE: Ravi no M6 | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. Ravi upside down inside a wall panel, only legs and a wrench visible, sparks. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b10.webp` | `public/assets/figurinhas/vega3-b10.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 34 (brilhante da fase 10) | Figurinha BRILHANTE: Pânico cancelado | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. ORBI with a relieved face (screen-eye shaped like a smile), crew applauding. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b11.webp` | `public/assets/figurinhas/vega3-b11.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 35 (brilhante da fase 11) | Figurinha BRILHANTE: Escudo instalado | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. crew in space suits installing hexagonal shield panels on a module. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |
| ✅ | `vega3-b12.webp` | `public/assets/figurinhas/vega3-b12.webp` | 240 × 320 | PNG opaco | álbum vega3, nº 36 (brilhante da fase 12) | Figurinha BRILHANTE: Vega-3 a salvo! | Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border (the frame is added by the game), subject centered. the whole crew celebrating outside the domes under a calm starry sky. Special edition card: add a subtle metallic foil feel with radiating light rays behind the subject and a few sparkles (no text). |

### Molduras, cantoneiras, texturas e pacotinho (pasta public/assets/ui/) (7 de 7 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `moldura-figurinha.webp` | `public/assets/ui/moldura-figurinha.webp` | 264 × 344 | PNG transparente | moldura de todas as figurinhas e cromos | Moldura de figurinha (centro vazio e transparente) | A vintage sticker card frame, 264x344 proportions, cream rounded border 12px with thin inner red line, slightly worn print texture, completely empty transparent center window. Flat front view, no text. |
| ✅ | `moldura-brilhante.webp` | `public/assets/ui/moldura-brilhante.webp` | 264 × 344 | PNG transparente | moldura das figurinhas brilhantes | Moldura metálica dourada (centro transparente) | A vintage sticker card frame with a shiny gold metallic foil border and subtle holographic rainbow sheen, empty transparent center window, flat front view, no text. |
| ✅ | `cantoneira.png` | `public/assets/ui/cantoneira.png` | 48 × 48 | PNG transparente | cantos das figurinhas coladas e dos painéis | Cantoneira de foto antiga (triângulo de papel) | A single old photo-corner mount, triangular, black paper with slight gloss, top-left corner orientation, flat. |
| ✅ | `textura-pagina-clube.webp` | `public/assets/ui/textura-pagina-clube.webp` | 512 × 512 | PNG opaco | fundo das páginas (narrativa do clube) | Textura de página de álbum (papel envelhecido, tons creme e verde) | Seamless tileable texture of aged album paper, cream with faint green halftone dot pattern, soft stains, no objects. |
| ✅ | `textura-pagina-vega3.webp` | `public/assets/ui/textura-pagina-vega3.webp` | 512 × 512 | PNG opaco | fundo das páginas (narrativa da Vega-3) | Textura de página de álbum (papel envelhecido, tons creme e azul-noite) | Seamless tileable texture of aged album paper, cream with faint navy-blue halftone dot pattern, soft stains, no objects. |
| ✅ | `pacotinho.webp` | `public/assets/ui/pacotinho.webp` | 300 × 420 | PNG transparente | tela de carregamento e ganho de figurinhas | Pacotinho de figurinhas fechado | A sealed paper sticker pack with crimped top and bottom edges, bright red and yellow with a halftone burst pattern and a simple broom-and-sparkle drawing, no text, front view. |
| ✅ | `pacotinho-aberto.webp` | `public/assets/ui/pacotinho-aberto.webp` | 300 × 420 | PNG transparente | tela de carregamento e ganho de figurinhas | Pacotinho aberto com figurinhas saindo | The same sticker pack torn open at the top with three blank sticker cards sliding out, front view, no text. |

### Capas dos álbuns (pasta public/assets/capas/) (2 de 2 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `album-clube.webp` | `public/assets/capas/album-clube.webp` | 600 × 820 | PNG opaco | tela inicial: escolha da narrativa do clube | Capa do álbum do clube (sem texto) | Cover of a 1980s football sticker album: an anteater mascot in a green-and-yellow jersey kicking a leather ball in a small stadium, bold diagonal sunburst background, no text or titles (the game adds them). |
| ✅ | `album-vega3.webp` | `public/assets/capas/album-vega3.webp` | 600 × 820 | PNG opaco | tela inicial: escolha da narrativa da Vega-3 | Capa do álbum da Vega-3 (sem texto) | Cover of a retro 1970s sci-fi sticker album: colony domes on a red rocky planet, a ringed planet and a small round robot (ORBI) in the sky, bold sunburst background, no text or titles. |

### Fundos das telas (pasta public/assets/fundos/) (6 de 6 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `titulo.webp` | `public/assets/fundos/titulo.webp` | 1920 × 1080 | PNG opaco | Fundo da tela inicial | Fundo da tela inicial | Wide 16:9 background illustration: a cluttered desk seen from above with an open sticker album, loose stickers, a coffee mug and a laptop with spreadsheet colors (no readable text), warm lamp light. Keep the center calm and low-contrast; no text. |
| ✅ | `clube-fase.webp` | `public/assets/fundos/clube-fase.webp` | 1920 × 1080 | PNG opaco | Fundo das fases do clube | Fundo das fases do clube | Wide 16:9 background illustration: an amateur football club office: wooden walls, pennants, a trophy shelf, a chalkboard, soft focus, muted so text stays readable. Keep the center calm and low-contrast; no text. |
| ✅ | `vega3-fase.webp` | `public/assets/fundos/vega3-fase.webp` | 1920 × 1080 | PNG opaco | Fundo das fases da Vega-3 | Fundo das fases da Vega-3 | Wide 16:9 background illustration: interior of a space colony lab module: rounded walls, screens, plants in tubes, soft focus, muted so text stays readable. Keep the center calm and low-contrast; no text. |
| ✅ | `clube-final.webp` | `public/assets/fundos/clube-final.webp` | 1920 × 1080 | PNG opaco | Tela de vitória do clube | Tela de vitória do clube | Wide 16:9 background illustration: night stadium with floodlights, confetti and fireworks, the small trophy glowing on a podium. Keep the center calm and low-contrast; no text. |
| ✅ | `vega3-final.webp` | `public/assets/fundos/vega3-final.webp` | 1920 × 1080 | PNG opaco | Tela de vitória da Vega-3 | Tela de vitória da Vega-3 | Wide 16:9 background illustration: the colony domes after the storm, calm sky with aurora fading, crew silhouettes waving. Keep the center calm and low-contrast; no text. |
| ✅ | `creditos.webp` | `public/assets/fundos/creditos.webp` | 1920 × 1080 | PNG opaco | Fundo dos créditos | Fundo dos créditos | Wide 16:9 background illustration: an open sticker album with every slot filled, shot from above on a wooden table. Keep the center calm and low-contrast; no text. |

### Ícones (pasta public/assets/icones/) (6 de 6 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `executar.png` | `public/assets/icones/executar.png` | 64 × 64 | PNG transparente | botões e mensagens da tela da fase | Ícone executar (rodar código) | Flat retro icon of a play triangle, thick dark outline, two flat colors from the palette, halftone shading, centered. |
| ✅ | `validar.png` | `public/assets/icones/validar.png` | 64 × 64 | PNG transparente | botões e mensagens da tela da fase | Ícone validar | Flat retro icon of a checkmark inside a rubber stamp, thick dark outline, two flat colors from the palette, halftone shading, centered. |
| ✅ | `dica.png` | `public/assets/icones/dica.png` | 64 × 64 | PNG transparente | botões e mensagens da tela da fase | Ícone dica | Flat retro icon of a light bulb, thick dark outline, two flat colors from the palette, halftone shading, centered. |
| ✅ | `info.png` | `public/assets/icones/info.png` | 64 × 64 | PNG transparente | botões e mensagens da tela da fase | Ícone info do DataFrame | Flat retro icon of a small table grid with a magnifying glass, thick dark outline, two flat colors from the palette, halftone shading, centered. |
| ✅ | `sucesso.png` | `public/assets/icones/sucesso.png` | 64 × 64 | PNG transparente | botões e mensagens da tela da fase | Ícone sucesso | Flat retro icon of a star burst with a check, thick dark outline, two flat colors from the palette, halftone shading, centered. |
| ✅ | `erro.png` | `public/assets/icones/erro.png` | 64 × 64 | PNG transparente | botões e mensagens da tela da fase | Ícone erro | Flat retro icon of a smudge with an X, like an ink stain, thick dark outline, two flat colors from the palette, halftone shading, centered. |

### Logo, card do site e favicon (pasta public/assets/) (3 de 3 prontas)

| Status | Arquivo | Caminho | Dimensões | Formato | Onde aparece | O que mostra | Prompt |
|---|---|---|---|---|---|---|---|
| ✅ | `logo.webp` | `public/assets/logo.webp` | 1000 × 750 | PNG transparente | tela inicial e créditos | Logo do jogo (pode ter o texto "Faxineiro de Dados") | Retro sports-album logo, 4:3 composition: the words "FAXINEIRO DE DADOS" in a bold condensed italic sports typeface, cream letters with a red outline and drop shadow, a broom sweeping spreadsheet cells behind the words. Exception to the no-text rule: this image must contain exactly this text, spelled correctly. |
| ✅ | `card-site.jpg` | `public/assets/card-site.jpg` | 1200 × 630 | PNG opaco | card do site pessoal e imagem de compartilhamento | Imagem do card (pode ter o título do jogo) | Promotional banner in retro sticker-album style: an open album with a few stickers (anteater mascot, robot ORBI, a broom), halftone background, and the title "Faxineiro de Dados" in condensed sports lettering on the left. |
| ✅ | `favicon.png` | `public/assets/favicon.png` | 64 × 64 | PNG transparente | aba do navegador | Favicon (vassoura sobre uma figurinha) | Tiny icon: a broom over a sticker card, very simple shapes, thick outline, readable at 16px. |

---

## D. Lista resumida (arquivo e dimensões; [x] = pronta)

```text
[x] personagens/clube-protagonista-referencia.png 1200x800
[x] personagens/clube-protagonista-neutro.webp    360x440  (transparente)
[x] personagens/clube-protagonista-concentrado.webp 360x440  (transparente)
[x] personagens/clube-protagonista-comemorando.webp 360x440  (transparente)
[x] personagens/clube-protagonista-frustrado.webp 360x440  (transparente)
[x] personagens/vega3-protagonista-referencia.png 1200x800
[x] personagens/vega3-protagonista-neutro.webp    360x440  (transparente)
[x] personagens/vega3-protagonista-concentrado.webp 360x440  (transparente)
[x] personagens/vega3-protagonista-comemorando.webp 360x440  (transparente)
[x] personagens/vega3-protagonista-frustrado.webp 360x440  (transparente)
[x] personagens/valdir-referencia.png             1200x800
[x] personagens/valdir-neutro.webp                360x440  (transparente)
[x] personagens/valdir-comemorando.webp           360x440  (transparente)
[x] personagens/tonhao-referencia.png             1200x800
[x] personagens/tonhao-neutro.webp                360x440  (transparente)
[x] personagens/tonhao-comemorando.webp           360x440  (transparente)
[x] personagens/celeste-referencia.png            1200x800
[x] personagens/celeste-neutro.webp               360x440  (transparente)
[x] personagens/celeste-comemorando.webp          360x440  (transparente)
[x] personagens/ravi-referencia.png               1200x800
[x] personagens/ravi-neutro.webp                  360x440  (transparente)
[x] personagens/ravi-comemorando.webp             360x440  (transparente)
[x] personagens/orbi-referencia.png               1200x800
[x] personagens/orbi-neutro.webp                  360x440  (transparente)
[x] personagens/orbi-comemorando.webp             360x440  (transparente)
[x] personagens/nadir-referencia.png              1200x800
[x] personagens/nadir-neutro.webp                 360x440  (transparente)
[x] personagens/nadir-comemorando.webp            360x440  (transparente)
[x] figurinhas/clube-01.webp                      240x320
[x] figurinhas/clube-02.webp                      240x320
[x] figurinhas/clube-03.webp                      240x320
[x] figurinhas/clube-04.webp                      240x320
[x] figurinhas/clube-05.webp                      240x320
[x] figurinhas/clube-06.webp                      240x320
[x] figurinhas/clube-07.webp                      240x320
[x] figurinhas/clube-08.webp                      240x320
[x] figurinhas/clube-09.webp                      240x320
[x] figurinhas/clube-10.webp                      240x320
[x] figurinhas/clube-11.webp                      240x320
[x] figurinhas/clube-12.webp                      240x320
[x] figurinhas/clube-13.webp                      240x320
[x] figurinhas/clube-14.webp                      240x320
[x] figurinhas/clube-15.webp                      240x320
[x] figurinhas/clube-16.webp                      240x320
[x] figurinhas/clube-17.webp                      240x320
[x] figurinhas/clube-18.webp                      240x320
[x] figurinhas/clube-19.webp                      240x320
[x] figurinhas/clube-20.webp                      240x320
[x] figurinhas/clube-21.webp                      240x320
[x] figurinhas/clube-22.webp                      240x320
[x] figurinhas/clube-23.webp                      240x320
[x] figurinhas/clube-24.webp                      240x320
[x] figurinhas/clube-b01.webp                     240x320
[x] figurinhas/clube-b02.webp                     240x320
[x] figurinhas/clube-b03.webp                     240x320
[x] figurinhas/clube-b04.webp                     240x320
[x] figurinhas/clube-b05.webp                     240x320
[x] figurinhas/clube-b06.webp                     240x320
[x] figurinhas/clube-b07.webp                     240x320
[x] figurinhas/clube-b08.webp                     240x320
[x] figurinhas/clube-b09.webp                     240x320
[x] figurinhas/clube-b10.webp                     240x320
[x] figurinhas/clube-b11.webp                     240x320
[x] figurinhas/clube-b12.webp                     240x320
[x] figurinhas/vega3-01.webp                      240x320
[x] figurinhas/vega3-02.webp                      240x320
[x] figurinhas/vega3-03.webp                      240x320
[x] figurinhas/vega3-04.webp                      240x320
[x] figurinhas/vega3-05.webp                      240x320
[x] figurinhas/vega3-06.webp                      240x320
[x] figurinhas/vega3-07.webp                      240x320
[x] figurinhas/vega3-08.webp                      240x320
[x] figurinhas/vega3-09.webp                      240x320
[x] figurinhas/vega3-10.webp                      240x320
[x] figurinhas/vega3-11.webp                      240x320
[x] figurinhas/vega3-12.webp                      240x320
[x] figurinhas/vega3-13.webp                      240x320
[x] figurinhas/vega3-14.webp                      240x320
[x] figurinhas/vega3-15.webp                      240x320
[x] figurinhas/vega3-16.webp                      240x320
[x] figurinhas/vega3-17.webp                      240x320
[x] figurinhas/vega3-18.webp                      240x320
[x] figurinhas/vega3-19.webp                      240x320
[x] figurinhas/vega3-20.webp                      240x320
[x] figurinhas/vega3-21.webp                      240x320
[x] figurinhas/vega3-22.webp                      240x320
[x] figurinhas/vega3-23.webp                      240x320
[x] figurinhas/vega3-24.webp                      240x320
[x] figurinhas/vega3-b01.webp                     240x320
[x] figurinhas/vega3-b02.webp                     240x320
[x] figurinhas/vega3-b03.webp                     240x320
[x] figurinhas/vega3-b04.webp                     240x320
[x] figurinhas/vega3-b05.webp                     240x320
[x] figurinhas/vega3-b06.webp                     240x320
[x] figurinhas/vega3-b07.webp                     240x320
[x] figurinhas/vega3-b08.webp                     240x320
[x] figurinhas/vega3-b09.webp                     240x320
[x] figurinhas/vega3-b10.webp                     240x320
[x] figurinhas/vega3-b11.webp                     240x320
[x] figurinhas/vega3-b12.webp                     240x320
[x] ui/moldura-figurinha.webp                     264x344  (transparente)
[x] ui/moldura-brilhante.webp                     264x344  (transparente)
[x] ui/cantoneira.png                             48x48  (transparente)
[x] ui/textura-pagina-clube.webp                  512x512
[x] ui/textura-pagina-vega3.webp                  512x512
[x] ui/pacotinho.webp                             300x420  (transparente)
[x] ui/pacotinho-aberto.webp                      300x420  (transparente)
[x] capas/album-clube.webp                        600x820
[x] capas/album-vega3.webp                        600x820
[x] fundos/titulo.webp                            1920x1080
[x] fundos/clube-fase.webp                        1920x1080
[x] fundos/vega3-fase.webp                        1920x1080
[x] fundos/clube-final.webp                       1920x1080
[x] fundos/vega3-final.webp                       1920x1080
[x] fundos/creditos.webp                          1920x1080
[x] icones/executar.png                           64x64  (transparente)
[x] icones/validar.png                            64x64  (transparente)
[x] icones/dica.png                               64x64  (transparente)
[x] icones/info.png                               64x64  (transparente)
[x] icones/sucesso.png                            64x64  (transparente)
[x] icones/erro.png                               64x64  (transparente)
[x] logo.webp                                     1000x750  (transparente)
[x] card-site.jpg                                 1200x630
[x] favicon.png                                   64x64  (transparente)
```
