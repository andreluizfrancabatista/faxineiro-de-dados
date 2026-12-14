"""
Faxineiro de Dados - ajusta a arte gerada às dimensões finais.

Para cada imagem de tools/arte.py que existir em public/assets/:
  - se a imagem deve ser TRANSPARENTE e veio sem transparência, remove o fundo
    verde #00FF00 (com tolerância) e suaviza a borda;
  - encaixa nas dimensões finais SEM distorcer: imagens opacas são recortadas
    pelo centro (cobrem tudo); transparentes são reduzidas e centralizadas
    (personagens alinhados embaixo);
  - não mexe em placeholders nem em imagens que já estão no tamanho certo.

Uso: python3 tools/ajustar_arte.py      (requer: pip install pillow)
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arte import ARTE  # noqa: E402

DEST = Path(__file__).resolve().parent.parent / "public" / "assets"


def tirar_verde(img, tol=90):
    img = img.convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if g > 150 and g - max(r, b) > tol:
                px[x, y] = (0, 0, 0, 0)
            elif g > max(r, b) + 30:  # borda esverdeada: puxa o verde para baixo
                px[x, y] = (r, max(r, b), b, a)
    alfa = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(alfa)
    return img


def encaixar(img, w, h, transparente, embaixo):
    if not transparente:
        img = img.convert("RGB")
        esc = max(w / img.width, h / img.height)
        img = img.resize((round(img.width * esc), round(img.height * esc)), Image.LANCZOS)
        x, y = (img.width - w) // 2, (img.height - h) // 2
        return img.crop((x, y, x + w, y + h))
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    esc = min(w / img.width, h / img.height)
    img = img.resize((max(1, round(img.width * esc)), max(1, round(img.height * esc))), Image.LANCZOS)
    tela = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = (w - img.width) // 2
    y = h - img.height if embaixo else (h - img.height) // 2
    tela.paste(img, (x, y), img)
    return tela


def main():
    n = 0
    for item in ARTE:
        caminho = DEST / item["caminho"]
        if not caminho.exists():
            continue
        img = Image.open(caminho)
        w, h, transp = item["largura"], item["altura"], item["transparente"]
        precisa_alfa = transp and img.mode != "RGBA"
        if img.size == (w, h) and not precisa_alfa:
            continue
        if transp and (img.mode != "RGBA" or img.getextrema()[3][0] == 255):
            img = tirar_verde(img)
        embaixo = item["caminho"].startswith("personagens/") and "referencia" not in item["caminho"]
        encaixar(img, w, h, transp, embaixo).save(caminho)
        n += 1
        print("ajustada:", item["caminho"])
    print(f"{n} imagem(ns) ajustada(s)")


if __name__ == "__main__":
    main()
