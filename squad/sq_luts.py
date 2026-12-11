"""Color grading com LUTs 3D (.cube) originais para o motor da squad."""
import os
from PIL import Image, ImageFilter

from sq_common import ErroSquad

LUTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "luts")
_CACHE = {}

LUTS_DISPONIVEIS = (
    "cinema_quente",
    "filme_35mm",
    "noturno_neon",
    "editorial_luxo",
    "fresh_natural",
    "varejo_vibrante",
    "golden_hour",
    "pb_cinema",
)


def lut_path(nome):
    if not nome or nome == "nenhum":
        return None
    if nome not in LUTS_DISPONIVEIS:
        raise ErroSquad(f"lut invalido: {nome}. Use: {', '.join(LUTS_DISPONIVEIS)}")
    p = os.path.join(LUTS_DIR, f"{nome}.cube")
    if not os.path.isfile(p):
        raise ErroSquad(f"arquivo LUT nao encontrado: {p}")
    return p


def _load_lut(nome):
    if nome in _CACHE:
        return _CACHE[nome]
    p = lut_path(nome)
    if not p:
        return None
    size = 0
    table = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("TITLE") or s.startswith("DOMAIN"):
                continue
            if s.startswith("LUT_3D_SIZE"):
                size = int(s.split()[1])
                continue
            parts = s.split()
            if len(parts) == 3:
                table.append((float(parts[0]), float(parts[1]), float(parts[2])))
    lut = ImageFilter.Color3DLUT(size, table)
    _CACHE[nome] = lut
    return lut


def apply_lut_pil(img, nome, forca=0.72):
    """Aplica o LUT .cube a uma imagem Pillow preservando alfa."""
    if not nome or nome == "nenhum" or forca <= 0:
        return img
    lut = _load_lut(nome)
    if lut is None:
        return img
    alfa = img.getchannel("A") if "A" in img.getbands() else None
    rgb = img.convert("RGB")
    graded = rgb.filter(lut)
    s = max(0.0, min(1.0, float(forca)))
    out = Image.blend(rgb, graded, s) if s < 0.999 else graded
    if alfa is not None:
        out = out.convert("RGBA")
        out.putalpha(alfa)
    return out


def ffmpeg_lut_vf(nome):
    p = lut_path(nome)
    if not p:
        return None
    escaped = p.replace("\\", "/").replace(":", "\\:")
    return f"lut3d=file='{escaped}'"
