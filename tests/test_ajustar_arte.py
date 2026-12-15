"""Remoção do fundo verde em tools/ajustar_arte.py (pula se o Pillow não estiver instalado)."""
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("PIL")
from PIL import Image  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import ajustar_arte as aa  # noqa: E402


def test_fundo_some_e_roupa_verde_fica():
    a = np.zeros((100, 100, 3), dtype=np.uint8)
    a[:] = (0, 255, 1)                    # fundo chroma
    a[20:80, 20:80] = (40, 130, 60)       # "roupa" verde-escura
    a[45:55, 45:55] = (0, 250, 5)         # vão de verde puro preso dentro do personagem
    a[20:80, 20:22] = (40, 30, 20)        # contorno
    out = np.asarray(aa.tirar_verde(Image.fromarray(a)))
    assert out[5, 5, 3] == 0              # fundo transparente
    assert out[30, 60, 3] == 255          # roupa verde continua opaca
    assert out[50, 50, 3] < 30            # vão de verde puro some


def test_nomes_unicos_na_lista_de_arte():
    assert len(aa.POR_NOME) == len(aa.ARTE)
