"""
Faxineiro de Dados - gera as imagens provisórias (placeholders).

Cada imagem é um retângulo com o nome do arquivo e as dimensões escritos.
Substitua o arquivo pela arte final COM O MESMO NOME e as mesmas dimensões.

Uso: python3 tools/gerar_placeholders.py [--forcar]
Sem --forcar, não sobrescreve arquivos que já existem (sua arte fica a salvo).
Requer Pillow (pip install pillow).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from PIL.PngImagePlugin import PngInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arte import ARTE  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "public" / "assets"


def fonte(tam):
    for nome in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(nome, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def placeholder(item):
    w, h = item["largura"], item["altura"]
    if item["transparente"]:
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        fundo = (214, 196, 160, 170)
    else:
        img = Image.new("RGBA", (w, h), (214, 196, 160, 255))
        fundo = None
    d = ImageDraw.Draw(img)
    moldura = "moldura" in item["caminho"]
    if moldura:  # centro transparente: só a borda e o nome embaixo, para não cobrir a figurinha
        d.rectangle([0, 0, w - 1, h - 1], outline=(200, 60, 40, 255), width=12)
        f = fonte(11)
        texto = f"{Path(item['caminho']).name} {w}x{h}"
        d.rectangle([12, h - 30, w - 12, h - 12], fill=(243, 230, 201, 255))
        d.text((16, h - 28), texto, font=f, fill=(60, 40, 30, 255))
        return img
    if fundo:
        d.rectangle([0, 0, w - 1, h - 1], fill=fundo)
    passo = max(8, min(w, h) // 12)
    for x in range(0, w, passo):
        for y in range(0, h, passo):
            d.ellipse([x + passo // 3, y + passo // 3, x + passo // 3 + 2, y + passo // 3 + 2], fill=(150, 120, 90, 120))
    d.rectangle([0, 0, w - 1, h - 1], outline=(90, 60, 40, 255), width=max(1, min(w, h) // 60))
    nome = Path(item["caminho"]).name
    dims = f"{w}x{h}"
    tam = max(7, min(w // max(10, len(nome) // 1), h // 6, 40))
    f1, f2 = fonte(tam), fonte(max(7, int(tam * 0.9)))
    for texto, f, dy in ((nome, f1, -tam // 2 - 2), (dims, f2, tam // 2 + 2)):
        bw = d.textlength(texto, font=f)
        d.text(((w - bw) / 2, h / 2 + dy - tam / 2), texto, font=f, fill=(60, 40, 30, 255))
    return img


def main():
    forcar = "--forcar" in sys.argv
    n = 0
    for item in ARTE:
        destino = (RAIZ / "arte" / "referencias" / Path(item["caminho"]).name) if item.get("referencia") \
            else DEST / item["caminho"]
        if destino.exists() and not forcar:
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        # marca "faxineiro:placeholder": tools/ajustar_arte.py usa para listar o que falta
        img = placeholder(item)
        if destino.suffix == ".png":
            info = PngInfo()
            info.add_text("faxineiro:placeholder", "1")
            img.save(destino, pnginfo=info)
        else:
            exif = Image.Exif()
            exif[0x010E] = "faxineiro:placeholder"
            (img if destino.suffix == ".webp" else img.convert("RGB")).save(destino, exif=exif.tobytes())
        n += 1
    print(f"{n} placeholders gerados ({len(ARTE)} imagens na lista)")


if __name__ == "__main__":
    main()
