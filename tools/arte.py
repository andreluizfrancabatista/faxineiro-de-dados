"""
Faxineiro de Dados - lista ÚNICA de todas as imagens do jogo.

Usada por:
  tools/gerar_placeholders.py  -> cria os PNGs provisórios (nome + dimensões);
  tools/gerar_sprites_md.py    -> monta a tabela de SPRITES.md com os prompts.

Cada item: caminho (dentro de public/assets/), largura, altura, transparente,
onde aparece, o que mostra (pt) e o prompt (en).
"""

ARTE = []


def add(caminho, w, h, transp, onde, oque, prompt):
    ARTE.append({"caminho": caminho, "largura": w, "altura": h, "transparente": transp,
                 "onde": onde, "oque": oque, "prompt": prompt})


# ---------------------------------------------------------------- personagens
BUSTO = ("Half-body portrait, facing slightly left, centered, head and shoulders filling the upper two thirds, "
         "plain flat background in pure #00FF00 green for later removal (or transparent if supported).")
EXPR = {
    "neutro": ("neutra", "calm neutral expression, slight friendly smile"),
    "concentrado": ("concentrada", "focused expression, eyebrows slightly lowered, looking at something off-frame, one hand near the chin"),
    "comemorando": ("comemorando", "celebrating, big open smile, one fist raised"),
    "frustrado": ("frustrada", "frustrated expression, hand on forehead, lips pressed, but still light-hearted, not sad"),
}

PERSONAGENS = {
    "clube-protagonista": ("Protagonista do clube (cientista de dados do Tamanduá F.C.)",
                           "a young adult data scientist of ambiguous gender, short curly dark hair, round glasses, "
                           "wearing the club's green-and-yellow training jacket over a white t-shirt, a lanyard with a "
                           "club staff badge (no readable text), holding a worn clipboard with a laptop sticker",
                           ["neutro", "concentrado", "comemorando", "frustrado"]),
    "vega3-protagonista": ("Kai, protagonista da Vega-3 (nova cientista de dados da colônia)",
                           "Kai, a young woman data scientist on a space colony, straight black hair in a short "
                           "ponytail, warm brown skin, orange-and-navy colony jumpsuit with a round mission patch "
                           "(no text), a small tablet clipped to the sleeve",
                           ["neutro", "concentrado", "comemorando", "frustrado"]),
    "valdir": ("Seu Valdir, técnico do Tamanduá", "Seu Valdir, a stocky man in his sixties, grey mustache, flat cap, "
               "old tracksuit in faded green, whistle around the neck, holding a tactics board", ["neutro", "comemorando"]),
    "tonhao": ("Tonhão, capitão do Tamanduá", "Tonhao, a tall broad-shouldered amateur footballer in his thirties, "
               "shaved head, captain armband, green-and-yellow striped jersey with no logos", ["neutro", "comemorando"]),
    "celeste": ("Dona Celeste, presidente do clube", "Dona Celeste, a sharp woman in her fifties, silver bob haircut, "
                "reading glasses on a chain, blazer with a small green pin shaped like an anteater", ["neutro", "comemorando"]),
    "ravi": ("Ravi, engenheiro da colônia (mesmo personagem do Normaliza Aí)",
             "Ravi, the colony engineer: man in his thirties, short dark hair, light beard, grey engineer coveralls "
             "with tool belt, a wrench in the hand, friendly tired eyes", ["neutro", "comemorando"]),
    "orbi": ("ORBI, a IA da colônia (mesma do Normaliza Aí)",
             "ORBI, the colony's AI, depicted as a small floating spherical robot with one big round cyan screen-eye, "
             "white and orange casing, tiny antenna", ["neutro", "comemorando"]),
    "nadir": ("Comandante Nadir, comandante da Vega-3",
              "Commander Nadir, a woman in her late forties, very short grey hair, navy commander uniform with "
              "orange shoulder stripes, calm and serious, arms crossed", ["neutro", "comemorando"]),
}

for chave, (desc_pt, desc_en, exprs) in PERSONAGENS.items():
    add(f"personagens/{chave}-referencia.png", 1200, 800, False, "não aparece no jogo; serve para manter a consistência",
        f"FOLHA DE REFERÊNCIA: {desc_pt} (frente, perfil, costas e 3 expressões)",
        f"Character reference sheet of {desc_en}. Show the same character three times in full body: front view, "
        "side view and back view, plus three small head close-ups with different expressions along the bottom. "
        "Plain light cream background (#F3E6C9), even lighting, no text labels.")
    for e in exprs:
        pt, en = EXPR[e]
        add(f"personagens/{chave}-{e}.png", 360, 440, True, "cena da fase (balões de fala), mapa e telas de resultado",
            f"{desc_pt}, expressão {pt}",
            f"{desc_en}. {en.capitalize()}. {BUSTO} Use the attached reference sheet for consistency.")

# ---------------------------------------------------------------- figurinhas
FIG = {
    "clube": [
        ("Seu Valdir, técnico", "portrait sticker of Seu Valdir (see reference) on the sideline, shouting instructions"),
        ("Dona Celeste, presidente", "portrait sticker of Dona Celeste (see reference) in the club office, holding a folder"),
        ("Tonhão, capitão", "portrait sticker of Tonhao (see reference) posing with arms crossed on the pitch"),
        ("Estádio Municipal de Vila Serena", "small amateur stadium with one wooden covered stand, floodlights, hills behind"),
        ("Rato, volante", "portrait sticker of a wiry young defensive midfielder nicknamed Rato, messy hair, green-and-yellow jersey"),
        ("Colete de GPS", "a black GPS tracking vest for footballers lying on a wooden bench, a small device on the back"),
        ("Paredão, goleiro", "portrait sticker of a huge goalkeeper nicknamed Paredao, orange goalkeeper jersey, big gloves"),
        ("A balança", "an old mechanical bathroom scale in a locker room, tiled wall"),
        ("Seu Juvenal, sócio nº 1", "portrait sticker of an elderly fan in a green cap holding a radio to his ear"),
        ("Carteirinha de sócio", "a laminated membership card of a football club with an anteater emblem, no readable text"),
        ("Bilheteria", "a small ticket booth window of an amateur stadium, paper tickets in a box"),
        ("Uniforme novo", "a new green-and-yellow striped football jersey on a hanger, no logos"),
        ("Calendário da Copa", "a paper wall calendar with match days circled in red, no readable text"),
        ("Kombi do time", "an old cream-and-green van with roof rack carrying kit bags, dusty road"),
        ("Lateral Foguinho", "portrait sticker of a fast red-haired full-back nicknamed Foguinho, running"),
        ("Zaga titular", "group sticker of two central defenders side by side, arms crossed, serious"),
        ("Mascote Tamanduá", "a cheerful person in a giant-anteater mascot costume waving, green scarf"),
        ("Prancheta tática", "a tactics board with magnetic pieces and arrows drawn, no readable text"),
        ("Artilheiro Bigode", "portrait sticker of a striker with a thick mustache nicknamed Bigode, celebrating"),
        ("Scout", "a clipboard with a match scouting sheet, a pencil and a stopwatch, no readable text"),
        ("Taça da Copa do Planalto", "a shiny silver-and-gold amateur cup trophy with two handles on a velvet stand"),
        ("Elenco inscrito", "team photo sticker: 11 players in two rows, green-and-yellow jerseys, faces small and generic"),
        ("Escalação da final", "locker room whiteboard with a formation drawn with magnets, kit bags below"),
        ("Comemoração no vestiário", "players celebrating in a locker room, water bottles spraying, confetti"),
    ],
    "clube-b": [
        ("A planilha do elenco", "a messy old spreadsheet printed on paper with coffee stains, a magnifying glass on top"),
        ("Torcida na chuva", "small crowd of fans under umbrellas in a wooden stand, green flags"),
        ("Treino ao amanhecer", "players jogging on a misty pitch at sunrise, long shadows"),
        ("Defesa de pênalti", "goalkeeper in orange diving to save a penalty, ball touching the glove"),
        ("Bandeirão da torcida", "huge green-and-yellow banner with an anteater drawing waved by fans"),
        ("Primeira vitória em casa", "players hugging at the center of the pitch, fans cheering"),
        ("Viagem para Serra Azul", "the team van on a mountain road with blue hills, sunset"),
        ("Golaço de falta", "free kick curling over a wall of players into the top corner"),
        ("Virada contra o Carcará", "player sliding on knees celebrating, scoreboard blurred in the back"),
        ("Hat-trick do Bigode", "the mustached striker holding the match ball and three fingers up"),
        ("Classificação para a final", "players jumping together, fireworks over the small stadium"),
        ("Tamanduá campeão!", "captain lifting the cup with the whole team, confetti, golden light"),
    ],
    "vega3": [
        ("Comandante Nadir", "portrait sticker of Commander Nadir (see reference) on the command deck"),
        ("ORBI", "portrait sticker of ORBI (see reference) floating near a control panel"),
        ("Ravi, engenheiro", "portrait sticker of Ravi (see reference) fixing a pipe with a wrench"),
        ("Almoxarifado", "colony storage room with labeled crates (no readable text) on metal shelves"),
        ("Estufa hidropônica", "hydroponic greenhouse module with rows of green plants under purple grow lights"),
        ("Canteiro 7", "a single hydroponic bed with lettuce, a small number plate with no readable text"),
        ("Dra. Iris, médica", "portrait sticker of the colony doctor, a woman with braided hair and a white coat over a jumpsuit"),
        ("Enfermaria", "small clean infirmary module with one bed and a heart monitor"),
        ("Tainá, botânica", "portrait sticker of Taina, a young botanist with freckles holding a seedling"),
        ("Filtro de CO2", "a cylindrical CO2 scrubber filter cartridge, metallic with orange stripes"),
        ("Painéis solares", "solar panel array on a rocky alien plain, ringed planet in the sky"),
        ("Bateria principal", "large battery bank with glowing charge indicators"),
        ("Sonda Kepler-Ø", "a small deep-space probe with a dish antenna flying past a nebula"),
        ("Antena de telemetria", "tall telemetry dish antenna on the colony roof, stars above"),
        ("Oto, técnico da estufa", "portrait sticker of Oto, a cheerful bald greenhouse technician with gloves"),
        ("Alface crespa", "a single curly lettuce head in a hydroponic cup, water droplets"),
        ("Módulo M4", "exterior of a cylindrical habitat module with a big painted number four (only the digit)"),
        ("Painel de status", "wall control panel with six round status lights, green, yellow and red"),
        ("Sensor de oxigênio", "small wall-mounted oxygen sensor device with a cyan display (no text)"),
        ("Termômetro do habitat", "a retro-futuristic dial thermometer on a metal wall"),
        ("Cargueira Albatroz", "a bulky cargo spaceship with long wings landing on a pad, dust clouds"),
        ("Peças do escudo", "radiation shield panels stacked on a cart, hexagonal pattern"),
        ("Abrigo do módulo seguro", "crew members sitting together inside a shielded module, warm light"),
        ("Aurora da tempestade", "a huge green and magenta aurora over the colony domes during a solar storm"),
    ],
    "vega3-b": [
        ("Chegada à Vega-3", "a shuttle approaching the colony domes on a red rocky planet"),
        ("Café solúvel (raro)", "a single precious jar of instant coffee floating in a beam of light, comic reverence"),
        ("Primeira colheita", "a crew member holding a basket of fresh vegetables in the greenhouse"),
        ("Tainá recuperada", "Taina smiling and sitting up in the infirmary bed, giving a thumbs up"),
        ("Rádio da colônia", "an old-style radio transceiver with a coiled microphone on a console"),
        ("A cafeteira do Ravi", "an oversized improvised coffee machine with cables and a power gauge, steam"),
        ("Alerta de tempestade", "the command room bathed in red alert light, screens showing a sun flare"),
        ("Jantar fresco", "the crew eating fresh salad around a round table, laughing"),
        ("Ravi no M6", "Ravi upside down inside a wall panel, only legs and a wrench visible, sparks"),
        ("Pânico cancelado", "ORBI with a relieved face (screen-eye shaped like a smile), crew applauding"),
        ("Escudo instalado", "crew in space suits installing hexagonal shield panels on a module"),
        ("Vega-3 a salvo!", "the whole crew celebrating outside the domes under a calm starry sky"),
    ],
}

STICKER = ("Vintage football-sticker style illustration, portrait orientation 3:4, full-bleed artwork with no border "
           "(the frame is added by the game), subject centered. ")

for narr in ("clube", "vega3"):
    for i, (nome, p) in enumerate(FIG[narr], start=1):
        fase = (i + 1) // 2
        add(f"figurinhas/{narr}-{i:02d}.png", 240, 320, False, f"álbum {narr}, nº {i} (fase {fase})",
            f"Figurinha: {nome}",
            STICKER + p + ".")
    for i, (nome, p) in enumerate(FIG[narr + "-b"], start=1):
        add(f"figurinhas/{narr}-b{i:02d}.png", 240, 320, False, f"álbum {narr}, nº {24 + i} (brilhante da fase {i})",
            f"Figurinha BRILHANTE: {nome}",
            STICKER + p + ". Special edition card: add a subtle metallic foil feel with radiating light rays behind the "
            "subject and a few sparkles (no text).")

# ---------------------------------------------------------------- interface
add("ui/moldura-figurinha.png", 264, 344, True, "moldura de todas as figurinhas e cromos",
    "Moldura de figurinha (centro vazio e transparente)",
    "A vintage sticker card frame, 264x344 proportions, cream rounded border 12px with thin inner red line, slightly "
    "worn print texture, completely empty transparent center window. Flat front view, no text.")
add("ui/moldura-brilhante.png", 264, 344, True, "moldura das figurinhas brilhantes",
    "Moldura metálica dourada (centro transparente)",
    "A vintage sticker card frame with a shiny gold metallic foil border and subtle holographic rainbow sheen, empty "
    "transparent center window, flat front view, no text.")
add("ui/cantoneira.png", 48, 48, True, "cantos das figurinhas coladas e dos painéis",
    "Cantoneira de foto antiga (triângulo de papel)",
    "A single old photo-corner mount, triangular, black paper with slight gloss, top-left corner orientation, flat.")
add("ui/textura-pagina-clube.png", 512, 512, False, "fundo das páginas (narrativa do clube)",
    "Textura de página de álbum (papel envelhecido, tons creme e verde)",
    "Seamless tileable texture of aged album paper, cream with faint green halftone dot pattern, soft stains, no objects.")
add("ui/textura-pagina-vega3.png", 512, 512, False, "fundo das páginas (narrativa da Vega-3)",
    "Textura de página de álbum (papel envelhecido, tons creme e azul-noite)",
    "Seamless tileable texture of aged album paper, cream with faint navy-blue halftone dot pattern, soft stains, no objects.")
add("ui/pacotinho.png", 300, 420, True, "tela de carregamento e ganho de figurinhas", "Pacotinho de figurinhas fechado",
    "A sealed paper sticker pack with crimped top and bottom edges, bright red and yellow with a halftone burst pattern "
    "and a simple broom-and-sparkle drawing, no text, front view.")
add("ui/pacotinho-aberto.png", 300, 420, True, "tela de carregamento e ganho de figurinhas",
    "Pacotinho aberto com figurinhas saindo",
    "The same sticker pack torn open at the top with three blank sticker cards sliding out, front view, no text.")
add("capas/album-clube.png", 600, 820, False, "tela inicial: escolha da narrativa do clube",
    "Capa do álbum do clube (sem texto)",
    "Cover of a 1980s football sticker album: an anteater mascot in a green-and-yellow jersey kicking a leather ball "
    "in a small stadium, bold diagonal sunburst background, no text or titles (the game adds them).")
add("capas/album-vega3.png", 600, 820, False, "tela inicial: escolha da narrativa da Vega-3",
    "Capa do álbum da Vega-3 (sem texto)",
    "Cover of a retro 1970s sci-fi sticker album: colony domes on a red rocky planet, a ringed planet and a small round "
    "robot (ORBI) in the sky, bold sunburst background, no text or titles.")
for nome, oque, p in [
    ("titulo", "Fundo da tela inicial", "a cluttered desk seen from above with an open sticker album, loose stickers, "
     "a coffee mug and a laptop with spreadsheet colors (no readable text), warm lamp light"),
    ("clube-fase", "Fundo das fases do clube", "an amateur football club office: wooden walls, pennants, a trophy shelf, "
     "a chalkboard, soft focus, muted so text stays readable"),
    ("vega3-fase", "Fundo das fases da Vega-3", "interior of a space colony lab module: rounded walls, screens, plants in "
     "tubes, soft focus, muted so text stays readable"),
    ("clube-final", "Tela de vitória do clube", "night stadium with floodlights, confetti and fireworks, the small "
     "trophy glowing on a podium"),
    ("vega3-final", "Tela de vitória da Vega-3", "the colony domes after the storm, calm sky with aurora fading, crew "
     "silhouettes waving"),
    ("creditos", "Fundo dos créditos", "an open sticker album with every slot filled, shot from above on a wooden table"),
]:
    add(f"fundos/{nome}.png", 1920, 1080, False, oque, oque,
        "Wide 16:9 background illustration: " + p + ". Keep the center calm and low-contrast; no text.")
for nome, oque, p in [
    ("executar", "Ícone executar (rodar código)", "a play triangle"),
    ("validar", "Ícone validar", "a checkmark inside a rubber stamp"),
    ("dica", "Ícone dica", "a light bulb"),
    ("info", "Ícone info do DataFrame", "a small table grid with a magnifying glass"),
    ("sucesso", "Ícone sucesso", "a star burst with a check"),
    ("erro", "Ícone erro", "a smudge with an X, like an ink stain"),
]:
    add(f"icones/{nome}.png", 64, 64, True, "botões e mensagens da tela da fase", oque,
        f"Flat retro icon of {p}, thick dark outline, two flat colors from the palette, halftone shading, centered.")
add("logo.png", 1000, 750, True, "tela inicial e créditos", "Logo do jogo (pode ter o texto \"Faxineiro de Dados\")",
    "Retro sports-album logo, 4:3 composition: the words \"FAXINEIRO DE DADOS\" in a bold condensed italic sports typeface, cream "
    "letters with a red outline and drop shadow, a broom sweeping spreadsheet cells behind the words. "
    "Exception to the no-text rule: this image must contain exactly this text, spelled correctly.")
add("card-site.png", 1200, 630, False, "card do site pessoal e imagem de compartilhamento",
    "Imagem do card (pode ter o título do jogo)",
    "Promotional banner in retro sticker-album style: an open album with a few stickers (anteater mascot, robot ORBI, "
    "a broom), halftone background, and the title \"Faxineiro de Dados\" in condensed sports lettering on the left.")
add("favicon.png", 64, 64, True, "aba do navegador", "Favicon (vassoura sobre uma figurinha)",
    "Tiny icon: a broom over a sticker card, very simple shapes, thick outline, readable at 16px.")


# ---------------------------------------------------------------- formato e destino
# Formatos finais (o tools/ajustar_arte.py converte o que vier do Gemini):
#   - WebP para quase tudo: 5 a 10 vezes menor que PNG, com ou sem transparência;
#   - PNG para ícones, favicon e cantoneira (pequenos e nítidos);
#   - JPEG para o card do site (imagem de compartilhamento: redes sociais leem melhor JPEG).
# Folhas de referência não aparecem no jogo: ficam em arte/referencias/ (fora do git e do site).
def _formato(caminho):
    if caminho.startswith("icones/") or caminho in ("favicon.png", "ui/cantoneira.png"):
        return "png"
    if caminho == "card-site.png":
        return "jpg"
    return "webp"


for _item in ARTE:
    _item["referencia"] = "referencia" in _item["caminho"]
    _item["caminho"] = _item["caminho"].rsplit(".", 1)[0] + "." + ("png" if _item["referencia"] else _formato(_item["caminho"]))
