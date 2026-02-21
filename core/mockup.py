"""
Geração de mockup flat com todas as peças lado a lado.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

PIECE_LABELS = {
    "front": "FRENTE",
    "back": "COSTAS",
    "left_sleeve": "MANGA ESQ.",
    "right_sleeve": "MANGA DIR.",
}


def generate_mockup(piece_paths: dict, job_name: str = "job") -> Path:
    """
    Gera mockup flat com as 4 peças lado a lado.
    piece_paths: dict com keys 'front', 'back', 'left_sleeve', 'right_sleeve'
    """
    thumb_w, thumb_h = 600, 800
    padding = 40
    label_h = 60
    cols = 2
    rows = 2

    total_w = cols * thumb_w + (cols + 1) * padding
    total_h = rows * (thumb_h + label_h) + (rows + 1) * padding + 80  # 80 para título

    mockup = Image.new("RGB", (total_w, total_h), (245, 245, 250))
    draw = ImageDraw.Draw(mockup)

    try:
        font_title = ImageFont.truetype("arial.ttf", 44)
        font_label = ImageFont.truetype("arial.ttf", 30)
    except Exception:
        font_title = ImageFont.load_default()
        font_label = font_title

    # Título
    draw.text((padding, 20), f"MOCKUP — {job_name.upper()}", fill=(40, 40, 80), font=font_title)

    pieces = ["front", "back", "left_sleeve", "right_sleeve"]
    for idx, piece in enumerate(pieces):
        col = idx % cols
        row = idx // cols

        x = padding + col * (thumb_w + padding)
        y = 80 + padding + row * (thumb_h + label_h + padding)

        # Fundo branco da peça
        draw.rectangle([x - 4, y - 4, x + thumb_w + 4, y + thumb_h + 4],
                       fill=(255, 255, 255), outline=(180, 180, 200), width=2)

        if piece in piece_paths and Path(piece_paths[piece]).exists():
            img = Image.open(piece_paths[piece]).convert("RGB")
            img.thumbnail((thumb_w, thumb_h), Image.LANCZOS)
            iw, ih = img.size
            px = x + (thumb_w - iw) // 2
            py = y + (thumb_h - ih) // 2
            mockup.paste(img, (px, py))

        # Label
        label = PIECE_LABELS.get(piece, piece)
        draw.text((x + 10, y + thumb_h + 8), label, fill=(60, 80, 160), font=font_label)

    out_path = OUTPUT_DIR / f"{job_name}_mockup.png"
    mockup.save(out_path, "PNG")
    return out_path
