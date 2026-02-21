"""
Aplica arte recebida nas áreas definidas do template.
"""
from PIL import Image
from pathlib import Path
from .template import AREAS, CANVAS_W, CANVAS_H, create_template

OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def fit_art(art: Image.Image, area_w: int, area_h: int) -> Image.Image:
    """Redimensiona a arte mantendo proporção para caber na área."""
    art = art.convert("RGBA")
    art.thumbnail((area_w, area_h), Image.LANCZOS)
    return art


def apply_art_to_piece(
    art_path: str | Path,
    piece: str = "front",
    shirt_color=(255, 255, 255),
    output_name: str = None,
) -> Path:
    """
    Aplica arte em uma peça da camiseta.
    Retorna path do arquivo gerado.
    """
    template_path = create_template(piece, shirt_color)
    template = Image.open(template_path).convert("RGBA")

    art = Image.open(art_path).convert("RGBA")

    ax, ay, aw, ah = AREAS.get(piece, AREAS["front"])
    art_resized = fit_art(art, aw, ah)

    # Centralizar arte na área
    art_w, art_h = art_resized.size
    paste_x = ax + (aw - art_w) // 2
    paste_y = ay + (ah - art_h) // 2

    template.paste(art_resized, (paste_x, paste_y), art_resized)

    name = output_name or f"output_{piece}.png"
    out_path = OUTPUT_DIR / name
    template.save(out_path, "PNG")
    return out_path


def apply_art_to_all(
    art_path: str | Path,
    shirt_color=(255, 255, 255),
    job_name: str = "job",
) -> dict:
    """
    Aplica arte em todas as peças.
    Retorna dict com paths dos arquivos gerados.
    """
    results = {}
    for piece in AREAS:
        out_name = f"{job_name}_{piece}.png"
        results[piece] = apply_art_to_piece(art_path, piece, shirt_color, out_name)
    return results
