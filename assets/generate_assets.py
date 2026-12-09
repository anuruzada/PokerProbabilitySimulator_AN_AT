"""Generate and validate procedural poker visual assets."""

from pathlib import Path
import hashlib
import random
import tempfile

from PIL import Image, ImageDraw, ImageOps


ROOT = Path(__file__).resolve().parent
CARD_DIR = ROOT / "cards"
TABLE_DIR = ROOT / "table"

SUITS = ("hearts", "diamonds", "clubs", "spades")
RANKS = range(2, 15)
RANK_NAMES = {11: "J", 12: "Q", 13: "K", 14: "A"}

FACE = "#F9F7EF"
BORDER = "#B9B8AE"
RED = "#B32636"
BLACK = "#202622"
GREEN = "#163D30"
GOLD = "#D3BD87"

SCALE = 4
RESAMPLE = Image.Resampling.LANCZOS

GLYPHS = {
    "0": [[(0.2, 0), (0.8, 0), (1, 0.2), (1, 0.8),
           (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0)]],
    "1": [[(0.15, 0.2), (0.5, 0), (0.5, 1)],
          [(0.1, 1), (0.9, 1)]],
    "2": [[(0, 0.2), (0.2, 0), (0.8, 0), (1, 0.2),
           (1, 0.4), (0, 1), (1, 1)]],
    "3": [[(0, 0), (0.8, 0), (1, 0.2), (0.8, 0.5),
           (0.35, 0.5)],
          [(0.8, 0.5), (1, 0.7), (1, 0.85),
           (0.8, 1), (0, 1)]],
    "4": [[(0.75, 1), (0.75, 0), (0, 0.65), (1, 0.65)]],
    "5": [[(1, 0), (0, 0), (0, 0.5), (0.8, 0.5),
           (1, 0.7), (1, 0.85), (0.8, 1), (0, 1)]],
    "6": [[(0.9, 0), (0.25, 0), (0, 0.3), (0, 0.8),
           (0.2, 1), (0.8, 1), (1, 0.8), (1, 0.6),
           (0.8, 0.45), (0, 0.45)]],
    "7": [[(0, 0), (1, 0), (0.3, 1)]],
    "8": [[(0.2, 0), (0.8, 0), (1, 0.2), (0.8, 0.5),
           (0.2, 0.5), (0, 0.2), (0.2, 0)],
          [(0.2, 0.5), (0, 0.7), (0.2, 1), (0.8, 1),
           (1, 0.7), (0.8, 0.5)]],
    "9": [[(1, 0.55), (0.2, 0.55), (0, 0.35), (0, 0.2),
           (0.2, 0), (0.8, 0), (1, 0.2), (1, 0.8),
           (0.8, 1), (0.1, 1)]],
    "J": [[(0.25, 0), (1, 0), (1, 0.8), (0.8, 1),
           (0.2, 1), (0, 0.8)]],
    "Q": [[(0.2, 0), (0.8, 0), (1, 0.2), (1, 0.8),
           (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2),
           (0.2, 0)],
          [(0.6, 0.65), (1.05, 1.05)]],
    "K": [[(0, 0), (0, 1)],
          [(1, 0), (0, 0.55), (1, 1)]],
    "A": [[(0, 1), (0.5, 0), (1, 1)],
          [(0.22, 0.6), (0.78, 0.6)]]
}


def scaled_box(coords):
    """Convert drawing coordinates to the supersampled resolution."""
    return tuple(round(value * SCALE) for value in coords)


def new_card():
    """Create a transparent canvas for a playing card."""
    return Image.new(
        "RGBA",
        (200 * SCALE, 280 * SCALE),
        (0, 0, 0, 0)
    )


def rounded(draw, coords, radius, fill=None,
            outline=None, width=1):
    """Draw a rounded rectangle at the scaled resolution."""
    draw.rounded_rectangle(
        scaled_box(coords),
        radius=round(radius * SCALE),
        fill=fill,
        outline=outline,
        width=max(1, round(width * SCALE))
    )


def line(draw, points, color, width=1):
    """Draw connected lines with rounded endpoints."""
    points = [
        (round(x * SCALE), round(y * SCALE))
        for x, y in points
    ]

    stroke = max(1, round(width * SCALE))

    draw.line(points, fill=color, width=stroke, joint="curve")

    radius = stroke / 2

    for x, y in points:
        draw.ellipse(
            (x - radius, y - radius, x + radius, y + radius),
            fill=color
        )


def draw_rank(draw, text, cx, cy, height, color):
    """Draw a card rank using custom geometric lettering."""
    width = height * 0.58
    spacing = height * 0.21

    total_width = (
        len(text) * width + (len(text) - 1) * spacing
    )

    left = cx - total_width / 2
    top = cy - height / 2

    for index, character in enumerate(text):

        offset = left + index * (width + spacing)

        for path in GLYPHS[character]:

            points = [
                (offset + x * width, top + y * height)
                for x, y in path
            ]

            line(draw, points, color, height * 0.105)


def draw_suit(draw, suit, cx, cy, size, color,
              upside_down=False):
    """Draw a conventional playing card suit symbol."""
    def point(x, y):
        """Transform normalized suit coordinates into image coordinates."""
        if upside_down:
            x, y = -x, -y

        return (
            round((cx + x * size) * SCALE),
            round((cy + y * size) * SCALE)
        )

    def polygon(points):
        """Draw a polygon using transformed suit coordinates."""
        draw.polygon(
            [point(x, y) for x, y in points],
            fill=color
        )

    def circle(x, y, radius):
        """Draw a circle within the suit symbol."""
        center_x, center_y = point(x, y)
        radius = radius * size * SCALE

        draw.ellipse(
            (
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius
            ),
            fill=color
        )

    if suit == "hearts":

        circle(-0.23, -0.17, 0.27)
        circle(0.23, -0.17, 0.27)

        polygon([
            (-0.49, -0.07),
            (0.49, -0.07),
            (0, 0.52)
        ])

    elif suit == "diamonds":

        polygon([
            (0, -0.53),
            (0.42, 0),
            (0, 0.53),
            (-0.42, 0)
        ])

    elif suit == "spades":

        polygon([
            (0, -0.53),
            (-0.48, 0.02),
            (0.48, 0.02)
        ])

        circle(-0.23, 0.06, 0.25)
        circle(0.23, 0.06, 0.25)

        polygon([
            (-0.08, 0.13),
            (0.08, 0.13),
            (0.24, 0.51),
            (-0.24, 0.51)
        ])

    elif suit == "clubs":

        circle(0, -0.25, 0.26)
        circle(-0.25, 0.08, 0.25)
        circle(0.25, 0.08, 0.25)

        polygon([
            (-0.08, 0.12),
            (0.08, 0.12),
            (0.24, 0.51),
            (-0.24, 0.51)
        ])


def pip_positions(rank):
    """Return the pip arrangement for a numerical card rank."""
    if rank == 2:
        return [(100, 70), (100, 210)]

    if rank == 3:
        return [(100, 70), (100, 140), (100, 210)]

    if rank in (4, 5):
        positions = [
            (68, 65), (132, 65),
            (68, 215), (132, 215)
        ]

        if rank == 5:
            positions.append((100, 140))

        return positions

    if rank in (6, 7, 8):
        positions = [
            (x, y)
            for y in (65, 140, 215)
            for x in (68, 132)
        ]

        if rank >= 7:
            positions.append((100, 102))

        if rank == 8:
            positions.append((100, 178))

        return positions

    positions = [
        (x, y)
        for y in (57, 112, 168, 223)
        for x in (68, 132)
    ]

    if rank == 9:
        positions.append((100, 140))

    if rank == 10:
        positions.extend([(100, 84), (100, 196)])

    return positions


def create_card(rank, suit):
    """Create a playing card image for the given rank and suit."""
    image = new_card()
    draw = ImageDraw.Draw(image)

    color = RED if suit in ("hearts", "diamonds") else BLACK
    label = RANK_NAMES.get(rank, str(rank))

    rounded(
        draw, (2, 2, 198, 278),
        radius=15,
        fill=FACE,
        outline=BORDER,
        width=1.5
    )

    corner = new_card()
    corner_draw = ImageDraw.Draw(corner)

    draw_rank(corner_draw, label, 24, 27, 25, color)
    draw_suit(corner_draw, suit, 24, 54, 19, color)

    image.alpha_composite(corner)
    image.alpha_composite(corner.rotate(180))

    draw = ImageDraw.Draw(image)

    if rank == 14:

        draw_suit(draw, suit, 100, 140, 105, color)

    elif rank in (11, 12, 13):

        rounded(
            draw, (49, 67, 151, 213),
            radius=12,
            outline=color,
            width=1.5
        )

        rounded(
            draw, (56, 74, 144, 206),
            radius=8,
            outline=BORDER,
            width=1
        )

        draw_rank(draw, label, 100, 119, 55, color)
        draw_suit(draw, suit, 100, 176, 39, color)

    else:

        for x, y in pip_positions(rank):

            draw_suit(
                draw, suit, x, y, 29, color,
                upside_down=y > 140
            )

    return image.resize((200, 280), RESAMPLE)


def create_card_back():
    """Create the geometric face-down card design."""
    image = new_card()
    draw = ImageDraw.Draw(image)

    rounded(draw, (2, 2, 198, 278), 15, FACE, BORDER, 1.5)
    rounded(draw, (9, 9, 191, 271), 11, GREEN)
    rounded(draw, (17, 17, 183, 263), 7, outline=GOLD, width=2)

    for y in range(30, 251, 20):

        for x in range(30, 171, 20):

            line(
                draw,
                [
                    (x, y - 8),
                    (x + 8, y),
                    (x, y + 8),
                    (x - 8, y),
                    (x, y - 8)
                ],
                GOLD,
                0.8
            )

    draw.ellipse(
        scaled_box((60, 100, 140, 180)),
        fill=GREEN,
        outline=GOLD,
        width=2 * SCALE
    )

    line(
        draw,
        [(100, 111), (129, 140), (100, 169),
         (71, 140), (100, 111)],
        GOLD,
        2
    )

    draw.ellipse(
        scaled_box((88, 128, 112, 152)),
        outline=GOLD,
        width=2 * SCALE
    )

    return image.resize((200, 280), RESAMPLE)


def create_empty_card():
    """Create a transparent placeholder for card selection."""
    image = new_card()
    draw = ImageDraw.Draw(image)

    rounded(
        draw, (4, 4, 196, 276),
        radius=15,
        fill=(255, 255, 255, 12)
    )

    color = (224, 235, 222, 200)

    for x in range(20, 180, 20):

        line(draw, [(x, 6), (x + 12, 6)], color, 2.5)
        line(draw, [(x, 274), (x + 12, 274)], color, 2.5)

    for y in range(20, 260, 20):

        line(draw, [(6, y), (6, y + 12)], color, 2.5)
        line(draw, [(194, y), (194, y + 12)], color, 2.5)

    corners = [
        ((6, 6, 34, 34), 180, 270),
        ((166, 6, 194, 34), 270, 360),
        ((166, 246, 194, 274), 0, 90),
        ((6, 246, 34, 274), 90, 180)
    ]

    for bounds, start, end in corners:

        draw.arc(
            scaled_box(bounds),
            start=start,
            end=end,
            fill=color,
            width=round(2.5 * SCALE)
        )

    line(draw, [(80, 140), (120, 140)], color, 2.5)
    line(draw, [(100, 120), (100, 160)], color, 2.5)

    return image.resize((200, 280), RESAMPLE)


def create_table():
    """Create the textured poker table background."""
    image = Image.new("RGB", (1200, 800), "#181D1A")
    draw = ImageDraw.Draw(image)

    layers = [
        ((24, 52, 1176, 764), 350, "#101411"),
        ((24, 36, 1176, 748), 350, "#76543D"),
        ((31, 43, 1169, 741), 344, "#4F3528"),
        ((44, 56, 1156, 728), 330, "#684A36"),
        ((57, 69, 1143, 715), 317, "#30251F"),
        ((68, 80, 1132, 704), 306, "#182A21"),
        ((82, 94, 1118, 690), 292, "#22583F")
    ]

    for bounds, radius, color in layers:

        draw.rounded_rectangle(
            bounds,
            radius=radius,
            fill=color
        )

    rng = random.Random(42)

    noise = Image.frombytes(
        "L",
        (600, 400),
        bytes(rng.randrange(256) for _ in range(600 * 400))
    )

    felt = ImageOps.colorize(
        noise,
        black="#194E37",
        white="#286247"
    ).resize((1200, 800), RESAMPLE)

    mask = Image.new("L", (1200, 800), 0)

    ImageDraw.Draw(mask).rounded_rectangle(
        (85, 97, 1115, 687),
        radius=289,
        fill=255
    )

    image.paste(felt, (0, 0), mask)

    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (105, 117, 1095, 667),
        radius=270,
        outline="#60816B",
        width=2
    )

    return image


def validate_assets():
    """Verify asset coverage, dimensions, formats and uniqueness."""
    expected_cards = {
        f"{rank}_{suit}.png"
        for suit in SUITS
        for rank in RANKS
    }

    expected_cards.update({
        "card_back.png",
        "empty_card.png"
    })

    actual_cards = {
        path.name for path in CARD_DIR.glob("*.png")
    }

    assert actual_cards == expected_cards, (
        f"Missing: {expected_cards - actual_cards}; "
        f"Unexpected: {actual_cards - expected_cards}"
    )

    hashes = set()

    for filename in sorted(expected_cards):

        path = CARD_DIR / filename

        with Image.open(path) as image:

            image.load()

            assert image.format == "PNG", filename
            assert image.size == (200, 280), filename
            assert image.mode == "RGBA", filename
            assert image.getpixel((0, 0))[3] == 0, filename

            if filename == "empty_card.png":
                assert image.getpixel((100, 100))[3] < 255
            else:
                assert image.getpixel((100, 140))[3] == 255

            digest = hashlib.sha256(image.tobytes()).hexdigest()

            assert digest not in hashes, (
                f"Duplicate image: {filename}"
            )

            hashes.add(digest)

    table_path = TABLE_DIR / "poker_table.png"

    with Image.open(table_path) as image:

        image.load()

        assert image.format == "PNG"
        assert image.size == (1200, 800)
        assert image.mode in ("RGB", "RGBA")

    expected_paths = {
        CARD_DIR / filename
        for filename in expected_cards
    }

    expected_paths.add(table_path)

    assert set(ROOT.rglob("*.png")) == expected_paths

    print("52 unique card faces verified")
    print("Card back and empty slot verified")
    print("Table dimensions verified")
    print("PNG format, color modes and transparency verified")
    print("All 55 PNG assets passed validation")


def create_previews():
    """Generate temporary contact sheet and table previews."""
    preview_dir = Path(
        tempfile.mkdtemp(prefix="poker_asset_previews_")
    )

    sheet = Image.new(
        "RGB",
        (13 * 72 + 12, 5 * 100 + 12),
        "#28523F"
    )

    for row, suit in enumerate(SUITS):

        for column, rank in enumerate(RANKS):

            with Image.open(
                CARD_DIR / f"{rank}_{suit}.png"
            ) as card:

                card = card.resize((60, 84), RESAMPLE)

                sheet.paste(
                    card,
                    (12 + column * 72, 12 + row * 100),
                    card
                )

    for column, filename in enumerate(
        ("card_back.png", "empty_card.png")
    ):

        with Image.open(CARD_DIR / filename) as card:

            card = card.resize((60, 84), RESAMPLE)

            sheet.paste(
                card,
                (12 + column * 72, 412),
                card
            )

    sheet.save(preview_dir / "contact_sheet.png")

    with Image.open(TABLE_DIR / "poker_table.png") as image:

        table = image.convert("RGBA")

    community = [
        "12_spades.png",
        "11_spades.png",
        "10_spades.png",
        "2_hearts.png",
        "3_clubs.png"
    ]

    hero = ["14_spades.png", "13_spades.png"]

    for index, filename in enumerate(community):

        with Image.open(CARD_DIR / filename) as card:

            card = card.resize((100, 140), RESAMPLE)

            table.alpha_composite(
                card,
                (310 + index * 120, 235)
            )

    for index, filename in enumerate(hero):

        with Image.open(CARD_DIR / filename) as card:

            card = card.resize((100, 140), RESAMPLE)

            table.alpha_composite(
                card,
                (490 + index * 120, 445)
            )

    table.save(preview_dir / "table_preview.png")

    print(f"\nContact sheet: {preview_dir / 'contact_sheet.png'}")
    print(f"Table preview: {preview_dir / 'table_preview.png'}")
    print(f'\nOpen previews with: open "{preview_dir}"')


def main():
    """Generate, validate and preview the complete asset pack."""
    CARD_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    if any(ROOT.rglob("*.png")):
        raise FileExistsError(
            "PNG assets already exist. "
            "Back them up before regenerating."
        )

    for suit in SUITS:

        for rank in RANKS:

            card = create_card(rank, suit)

            card.save(
                CARD_DIR / f"{rank}_{suit}.png",
                optimize=True
            )

    create_card_back().save(
        CARD_DIR / "card_back.png",
        optimize=True
    )

    create_empty_card().save(
        CARD_DIR / "empty_card.png",
        optimize=True
    )

    create_table().save(
        TABLE_DIR / "poker_table.png",
        optimize=True
    )

    validate_assets()
    create_previews()

    print("\nAsset generation complete.")


if __name__ == "__main__":
    main()
