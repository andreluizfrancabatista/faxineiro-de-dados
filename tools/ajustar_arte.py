"""
Faxineiro de Dados - transforma a arte gerada (JPEG do Gemini) nos arquivos do jogo.

FLUXO
  1. Gere a imagem no Gemini e baixe com o NOME FINAL do arquivo, em qualquer
     formato (.jpeg, .jpg, .png ou .webp), na pasta arte/entrada/.
     Ex.: arte/entrada/valdir-neutro.jpeg, arte/entrada/clube-07.jpg
     Não precisa escolher a pasta certa: o nome basta. Qualquer outra subpasta
     de arte/ também é lida (arte/novas/, arte/figurinhas/, arte/substituicoes/...),
     menos arte/originais/. Uma imagem com o nome de outra que já existe a
     substitui, e o original antigo é trocado pelo novo.
  2. Rode:  python3 tools/ajustar_arte.py
     Para cada arquivo da entrada, o script:
       - descobre o destino pelo nome (lista em tools/arte.py);
       - nas imagens que devem ser TRANSPARENTES, remove o fundo verde #00FF00
         (inclusive o contorno esverdeado que a compressão JPEG deixa); se o
         fundo não for verde mas for liso (ex.: creme atrás de um ícone), remove
         a área dessa cor ligada às bordas;
       - nas figurinhas, apara a borda creme que o Gemini às vezes desenha (o
         jogo já põe a moldura);
       - encaixa nas dimensões finais sem distorcer (opacas: recorte central;
         transparentes: reduzidas e centralizadas, personagens alinhados embaixo);
       - grava o PNG em public/assets/<pasta>/<nome>.png;
       - move o original para arte/originais/ (para refazer depois, se precisar).
     Depois, ajusta também os PNGs que já estão em public/assets/ mas fora do
     tamanho (por exemplo, os que passaram pelo remove.bg do Canva) e atualiza a
     marcação de imagens prontas (✅/⬜) no SPRITES.md.
  3. Confira o resultado no jogo e faça commit e push.

OPÇÕES
  --refazer nome1 nome2 ...  reprocessa a partir de arte/originais/ (ex.: depois de
                             mudar a tolerância do verde)
  --tolerancia N             quão verde um pixel precisa ser para contar como fundo
                             (padrão 70; diminua se sobrar fundo verde, aumente se o
                             recorte "comer" partes verdes na borda do personagem).
                             Roupas verdes DENTRO do personagem nunca somem: só o
                             verde ligado às bordas da imagem é removido.
  --pendentes                só lista as imagens que ainda são placeholders

Folhas de referência (*-referencia) só são convertidas para PNG, sem recorte:
elas não aparecem no jogo, servem para anexar nas gerações seguintes.

Requer Pillow e NumPy:  pip install pillow numpy
"""
import argparse
import difflib
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arte import ARTE  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "public" / "assets"
REFERENCIAS = RAIZ / "arte" / "referencias"
ENTRADA = RAIZ / "arte" / "entrada"
ORIGINAIS = RAIZ / "arte" / "originais"
# pastas antigas/alternativas que também são lidas (e esvaziadas)
ENTRADAS_EXTRAS = [RAIZ / "public" / "arte" / "entrada", RAIZ / "arte" / "figurinhas", RAIZ / "arte" / "substituicoes"]
EXTENSOES = {".jpg", ".jpeg", ".png", ".webp"}
MARCA_PLACEHOLDER = "faxineiro:placeholder"

POR_NOME = {Path(a["caminho"]).stem: a for a in ARTE}


def destino_de(item):
    """Onde a imagem final fica: public/assets/... ou, para folhas de referência, arte/referencias/."""
    if item.get("referencia"):
        return REFERENCIAS / Path(item["caminho"]).name
    return DEST / item["caminho"]


def eh_placeholder(caminho):
    try:
        with Image.open(caminho) as im:
            if MARCA_PLACEHOLDER in im.info:
                return True
            return MARCA_PLACEHOLDER in str(im.getexif().get(0x010E, ""))
    except OSError:
        return True


# ------------------------------------------------------------ fundo verde
def tirar_verde(img, tolerancia=70):
    """
    Remove o fundo verde-chroma (pensado para JPEG do Gemini).

    Some o verde ligado à borda da imagem (preenchimento a partir das bordas) e
    o verde puro em qualquer lugar (vãos entre braço e corpo); roupas e objetos
    verdes mais escuros dentro do personagem ficam intactos. Numa faixa fina
    em volta do recorte, a borda fica semitransparente e perde o tom esverdeado
    que a compressão JPEG deixa.
    """
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    excesso = g - np.maximum(r, b)          # quanto o verde passa do maior entre vermelho e azul
    chroma = (excesso >= tolerancia) & (g > 150)

    # 1. fundo = pixels de verde-chroma conectados à borda
    mascara = Image.fromarray(np.where(chroma, 255, 0).astype(np.uint8), "L").copy()  # copy: fromarray pode ser só leitura
    w, h = mascara.size
    m = mascara.load()
    bordas = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
             [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    for xy in bordas:
        if m[xy] == 255:
            ImageDraw.floodfill(mascara, xy, 128)
    # verde PURO (como #00FF00) também é fundo mesmo se estiver "preso", por
    # exemplo no vão entre o braço e o corpo; verdes de roupa são bem mais escuros
    puro = (g >= 200) & (r <= 90) & (b <= 90)
    fundo = (np.asarray(mascara) == 128) | puro

    # 2. faixa de transição: 3 px em volta do fundo
    faixa_img = Image.fromarray(np.where(fundo, 255, 0).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(7))
    faixa = (np.asarray(faixa_img) == 255) & ~fundo

    macio = tolerancia * 0.3
    frac = np.clip((excesso - macio) / (tolerancia - macio), 0, 1)
    alfa = np.full(r.shape, 255, dtype=np.float32)
    alfa[fundo] = 0
    alfa[faixa] = 255 * (1 - frac[faixa])
    g2 = g.copy()
    tira = faixa & (excesso > 0)
    g2[tira] = np.maximum(r, b)[tira]       # remove o "vazamento" de verde na borda

    rgba = np.dstack([r, g2, b, alfa]).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    out.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return out


def cor_da_borda(img):
    """Cor mediana da moldura de 4 px da imagem (o fundo, quando é liso)."""
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    borda = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    return np.median(borda, axis=0)


def tirar_fundo_liso(img, cor, tolerancia=38):
    """
    Remove um fundo liso de qualquer cor (ex.: o creme que o Gemini põe atrás dos
    ícones): some só a área dessa cor LIGADA às bordas, com borda suave.
    """
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    dist = np.sqrt(((a - cor) ** 2).sum(axis=2))
    perto = dist <= tolerancia
    mascara = Image.fromarray(np.where(perto, 255, 0).astype(np.uint8), "L").copy()
    w, h = mascara.size
    m = mascara.load()
    for xy in [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
              [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]:
        if m[xy] == 255:
            ImageDraw.floodfill(mascara, xy, 128)
    fundo = np.asarray(mascara) == 128
    faixa = (np.asarray(Image.fromarray(np.where(fundo, 255, 0).astype(np.uint8), "L")
                        .filter(ImageFilter.MaxFilter(5))) == 255) & ~fundo
    alfa = np.full(dist.shape, 255, dtype=np.float32)
    alfa[fundo] = 0
    alfa[faixa] = np.clip((dist[faixa] - tolerancia) / tolerancia, 0, 1) * 255
    rgba = np.dstack([a, alfa]).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    out.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return out


def tirar_fundo(img, tolerancia):
    """Fundo verde-chroma (padrão dos prompts) ou, se não for verde, o fundo liso da cor das bordas."""
    cor = cor_da_borda(img)
    r, g, b = cor
    if g - max(r, b) >= tolerancia:
        return tirar_verde(img, tolerancia)
    return tirar_fundo_liso(img, cor)


# ------------------------------------------------------------ encaixe
def encaixar(img, w, h, transparente, embaixo):
    if not transparente:
        img = img.convert("RGB")
        esc = max(w / img.width, h / img.height)
        img = img.resize((round(img.width * esc), round(img.height * esc)), Image.LANCZOS)
        x, y = (img.width - w) // 2, (img.height - h) // 2
        return img.crop((x, y, x + w, y + h))
    img = img.convert("RGBA")
    caixa = img.getchannel("A").point(lambda a: 255 if a > 16 else 0).getbbox()
    if caixa:
        img = img.crop(caixa)
    esc = min(w / img.width, h / img.height)
    img = img.resize((max(1, round(img.width * esc)), max(1, round(img.height * esc))), Image.LANCZOS)
    tela = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = (w - img.width) // 2
    y = h - img.height if embaixo else (h - img.height) // 2
    tela.paste(img, (x, y), img)
    return tela


def aparar_moldura_creme(img, max_frac=0.09):
    """
    Figurinhas: o Gemini às vezes desenha uma borda creme em volta da ilustração.
    Como o jogo já põe a moldura, essa borda é aparada (linhas/colunas das pontas
    que são creme e quase lisas; no máximo 9% de cada lado). Céu azul não é creme.
    """
    a = np.asarray(img.convert("RGB")).astype(np.int16)

    def creme(linha):
        r, g, b = linha[:, 0], linha[:, 1], linha[:, 2]
        eh = (r > 170) & (r - b > 12) & (r >= g - 5)
        return eh.mean() > 0.85 and linha.std(axis=0).max() < 30

    def contar(seq):
        n = 0
        for linha in seq:
            if not creme(linha):
                break
            n += 1
        return n

    h, w = a.shape[:2]
    lim_h, lim_w = int(h * max_frac), int(w * max_frac)
    topo = min(lim_h, contar(a[i] for i in range(h)))
    baixo = min(lim_h, contar(a[h - 1 - i] for i in range(h)))
    esq = min(lim_w, contar(a[:, j] for j in range(w)))
    dir_ = min(lim_w, contar(a[:, w - 1 - j] for j in range(w)))
    # borda costuma ter um filete escuro logo depois do creme: corta mais 1% junto
    extra_h, extra_w = (int(h * 0.01) if topo or baixo else 0), (int(w * 0.01) if esq or dir_ else 0)
    caixa = (esq + (extra_w if esq else 0), topo + (extra_h if topo else 0),
             w - dir_ - (extra_w if dir_ else 0), h - baixo - (extra_h if baixo else 0))
    return img.crop(caixa) if caixa != (0, 0, w, h) else img


def processar(img, item, tolerancia):
    w, h, transp = item["largura"], item["altura"], item["transparente"]
    if "referencia" in item["caminho"]:
        return img.convert("RGB")  # só converte: não aparece no jogo
    if transp:
        tem_alfa = img.mode in ("RGBA", "LA") and img.getextrema()[-1][0] < 255
        if not tem_alfa:
            img = tirar_fundo(img, tolerancia)
    if item["caminho"].startswith("figurinhas/"):
        img = aparar_moldura_creme(img)
    embaixo = item["caminho"].startswith("personagens/")
    return encaixar(img, w, h, transp, embaixo)


def salvar(img, item):
    destino = destino_de(item)
    destino.parent.mkdir(parents=True, exist_ok=True)
    ext = destino.suffix.lower()
    if ext == ".webp":
        img.save(destino, "WEBP", quality=85, alpha_quality=90, method=6)
    elif ext in (".jpg", ".jpeg"):
        img.convert("RGB").save(destino, "JPEG", quality=85, optimize=True, progressive=True)
    else:
        img.save(destino, "PNG", optimize=True)
    # remove a versão antiga em outro formato (ex.: o .png que virou .webp)
    for antigo in destino.parent.glob(destino.stem + ".*"):
        if antigo != destino and antigo.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg"}:
            antigo.unlink()
    return destino


# ------------------------------------------------------------ etapas
def da_entrada(tolerancia):
    feitos, desconhecidos = [], []
    # arte/entrada/ e QUALQUER outra subpasta de arte/ (novas, figurinhas, substituicoes...),
    # menos arte/originais/, que guarda o que já foi processado
    outras = sorted(p for p in (RAIZ / "arte").iterdir() if p.is_dir() and p not in (ENTRADA, ORIGINAIS)) \
        if (RAIZ / "arte").exists() else []
    pastas = [ENTRADA] + outras + [p for p in ENTRADAS_EXTRAS if p.exists()]
    for pasta in pastas:
        if not pasta.exists():
            continue
        for arq in sorted(pasta.iterdir()):
            if arq.suffix.lower() not in EXTENSOES:
                continue
            item = POR_NOME.get(arq.stem)
            if not item:
                desconhecidos.append(arq)
                continue
            with Image.open(arq) as im:
                im.load()
                destino = salvar(processar(im, item, tolerancia), item)
            ORIGINAIS.mkdir(parents=True, exist_ok=True)
            for antigo in ORIGINAIS.glob(arq.stem + ".*"):
                antigo.unlink()
            shutil.move(str(arq), ORIGINAIS / arq.name)
            feitos.append(destino.relative_to(RAIZ))
    return feitos, desconhecidos


def refazer(nomes, tolerancia):
    feitos = []
    for nome in nomes:
        item = POR_NOME.get(nome)
        origs = list(ORIGINAIS.glob(nome + ".*"))
        if not item or not origs:
            print(f"  ! sem original para {nome} em arte/originais/")
            continue
        with Image.open(origs[0]) as im:
            im.load()
            feitos.append(salvar(processar(im, item, tolerancia), item).relative_to(RAIZ))
    return feitos


def ja_em_assets(tolerancia):
    """
    Imagens colocadas direto em public/assets/ (ex.: PNG saído do Canva): ajusta o
    tamanho e converte para o formato final (ex.: .png -> .webp). Folhas de
    referência que estejam em public/ vão para arte/referencias/.
    """
    feitos = []
    for item in ARTE:
        final = destino_de(item)
        pasta_publica = DEST / Path(item["caminho"]).parent
        candidatos = [p for p in pasta_publica.glob(Path(item["caminho"]).stem + ".*")
                      if p.suffix.lower() in {".png", ".webp", ".jpg", ".jpeg"}]
        for atual in candidatos:
            if atual == final:
                with Image.open(atual) as im:
                    if im.size == (item["largura"], item["altura"]) or item.get("referencia"):
                        continue
            if eh_placeholder(atual) and atual != final:
                atual.unlink()          # placeholder no formato antigo: só apaga
                continue
            with Image.open(atual) as im:
                im.load()
                img = im if (item.get("referencia") or im.size == (item["largura"], item["altura"])) \
                    else processar(im, item, tolerancia)
                if item.get("referencia"):
                    img = img.convert("RGB")
            salvar(img, item)
            if atual.exists() and atual != final:
                atual.unlink()
            feitos.append(final.relative_to(RAIZ))
    return feitos


def pendentes():
    return [a for a in ARTE if not destino_de(a).exists() or eh_placeholder(destino_de(a))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refazer", nargs="+", metavar="NOME")
    ap.add_argument("--tolerancia", type=int, default=70)
    ap.add_argument("--pendentes", action="store_true")
    args = ap.parse_args()

    if not args.pendentes:
        if args.refazer:
            feitos = refazer(args.refazer, args.tolerancia)
            desconhecidos = []
        else:
            feitos, desconhecidos = da_entrada(args.tolerancia)
            feitos += ja_em_assets(args.tolerancia)
        for f in feitos:
            print(f"  ok  {f}")
        for arq in desconhecidos:
            sugestao = difflib.get_close_matches(arq.stem, POR_NOME, n=1)
            dica = f" (você quis dizer {sugestao[0]}?)" if sugestao else ""
            print(f"  ?   nome não reconhecido: {arq.name}{dica} - ficou em {arq.parent.relative_to(RAIZ)}/")
        print(f"{len(feitos)} imagem(ns) processada(s).")

    if not args.pendentes:
        import gerar_sprites_md
        gerar_sprites_md.main()   # atualiza a marcação ✅/⬜ do SPRITES.md
    falta = pendentes()
    print(f"Ainda são placeholder: {len(falta)} de {len(ARTE)} imagens.")
    if args.pendentes:
        for a in falta:
            print(f"  {Path(a['caminho']).stem}")


if __name__ == "__main__":
    main()
