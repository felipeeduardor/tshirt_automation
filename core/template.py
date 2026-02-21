"""
Geração de template base de camiseta com Pillow.
Cria áreas demarcadas para frente, costas e mangas.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
TEMPLATES_DIR.mkdir(exist_ok=True)

# Dimensões padrão (pixels a 300dpi equivalente)
CANVAS_W = 2400
CANVAS_H = 3200

# Áreas da camiseta (x, y, largura, altura)
AREAS = {
    "front":        (600,  400, 1200, 1400),
    "back":         (600,  400, 1200, 1400),
    "left_sleeve":  (100,  500,  450,  700),
    "right_sleeve": (1850, 500,  450,  700),
}

COLORS = {
    "bg":           (240, 240, 245),
    "shirt":        (255, 255, 255),
    "area":         (200, 220, 255, 180),
    "border":       (100, 130, 220),
    "text":         (80,  100, 180),
    "bleed":        (255, 200, 200, 120),
}


def draw_tshirt_shape(draw: ImageDraw.Draw, color=(255, 255, 255)):
    """Desenha silhueta básica de camiseta."""
    # Corpo
    body = [(500, 600), (1900, 600), (1900, 2800), (500, 2800)]
    draw.polygon(body, fill=color, outline=(180, 180, 180), width=3)

    # Gola
    neck = [(950, 600), (1450, 600), (1400, 400), (1000, 400)]
    draw.polygon(neck, fill=(220, 220, 220), outline=(180, 180, 180), width=2)

    # Manga esquerda
    left_sleeve = [(100, 600), (550, 600), (550, 1300), (100, 1200)]
    draw.polygon(left_sleeve, fill=color, outline=(180, 180, 180), width=3)

    # Manga direita
    right_sleeve = [(1850, 600), (2300, 600), (2300, 1200), (1850, 1300)]
    draw.polygon(right_sleeve, fill=color, outline=(180, 180, 180), width=3)


def create_template(piece: str = "front", shirt_color=(255, 255, 255)) -> Path:
    """
    Cria template para uma peça da camiseta.
    piece: 'front', 'back', 'left_sleeve', 'right_sleeve'
    Retorna path do arquivo gerado.
    """
    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), COLORS["bg"])
    draw = ImageDraw.Draw(img, "RGBA")

    # Silhueta
    draw_tshirt_shape(draw, color=shirt_color)

    # Área de impressão (com sangria)
    ax, ay, aw, ah = AREAS.get(piece, AREAS["front"])

    # Sangria (bleed) — 50px extra em volta
    bleed = 50
    draw.rectangle(
        [ax - bleed, ay - bleed, ax + aw + bleed, ay + ah + bleed],
        fill=COLORS["bleed"],
        outline=(220, 150, 150),
        width=2,
    )

    # Área segura de impressão
    draw.rectangle(
        [ax, ay, ax + aw, ay + ah],
        fill=COLORS["area"],
        outline=COLORS["border"],
        width=4,
    )

    # Label
    try:
        font = ImageFont.truetype("arial.ttf", 60)
        font_small = ImageFont.truetype("arial.ttf", 36)
    except Exception:
        font = ImageFont.load_default()
        font_small = font

    label = piece.replace("_", " ").upper()
    draw.text((ax + 20, ay + 20), label, fill=COLORS["text"], font=font)
    draw.text(
        (ax + 20, ay + 90),
        f"Área: {aw}x{ah}px | Sangria: {bleed}px",
        fill=COLORS["text"],
        font=font_small,
    )

    out_path = TEMPLATES_DIR / f"template_{piece}.png"
    img.save(out_path, "PNG")
    return out_path


def create_all_templates(shirt_color=(255, 255, 255)) -> dict:
    """Cria todos os templates e retorna dict com paths."""
    paths = {}
    for piece in AREAS:
        paths[piece] = create_template(piece, shirt_color)
    return paths
