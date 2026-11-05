"""Block sprites of Meine Mine, 16 x 16 px, with a preview.

Run from the repo root: python art/blocks.py
Sheets go to MeineMine/Assets/Sprites/Blocks/, frames side by side, Unity slices them by 16 x 16.
Every rock has a sheet of 3 variants and a sheet of its back wall, darkness has 3 variants.
Edge overlays have 16 frames, one for each combination of sides.
The preview goes to art/previews/blocks.png.
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import palette

SIZE = 16
VARIANTS = 3
REPOSITORY = Path(__file__).resolve().parent.parent
SPRITES = REPOSITORY / "MeineMine" / "Assets" / "Sprites" / "Blocks"
PREVIEWS = REPOSITORY / "art" / "previews"

# Tone indices into a ramp from palette.ramp, 2 is the base colour
DARKEST, DARK, BASE, LIGHT, LIGHTEST = range(5)


def new_tones(tone=BASE):
    return [[tone] * SIZE for _ in range(SIZE)]


def sprinkle(tones, random_source, tone, share, margin=0):
    for y in range(margin, SIZE - margin):
        for x in range(margin, SIZE - margin):
            if random_source.random() < share:
                tones[y][x] = tone


def wrapped_distance(a, b):
    """Distance on a tile that wraps around, so a feature cut by one edge goes on at the opposite edge."""
    difference = abs(a - b) % SIZE
    return min(difference, SIZE - difference)


def blob(random_source, center_x, center_y, radius_x, radius_y):
    """Irregular lump as a set of cells, an ellipse with ragged edges, wrapped around the tile."""
    cells = set()
    for y in range(SIZE):
        for x in range(SIZE):
            distance = (wrapped_distance(x, center_x) / radius_x) ** 2 + (wrapped_distance(y, center_y) / radius_y) ** 2
            if distance < 1 - random_source.uniform(-0.25, 0.25):
                cells.add((x, y))
    return cells


def shade_lump(tones, cells, body, highlight, shadow):
    """Lit from above: top edge light, a shadow cast under the lump."""
    for x, y in cells:
        tones[y][x] = body
    for x, y in cells:
        if (x, (y - 1) % SIZE) not in cells:
            tones[y][x] = highlight
    for x, y in cells:
        if (x, (y + 1) % SIZE) not in cells:
            tones[(y + 1) % SIZE][x] = shadow


def spread_points(random_source, count, spacing):
    """Points over the whole wrapped tile, at least spacing apart."""
    points = []
    while len(points) < count:
        x, y = random_source.uniform(0, SIZE), random_source.uniform(0, SIZE)
        if all(wrapped_distance(x, other_x) + wrapped_distance(y, other_y) > spacing for other_x, other_y in points):
            points.append((x, y))
    return points


def soil(random_source):
    """Brown and crumbly: soft clods with cast shadows over the whole tile and a pebble."""
    tones = new_tones()
    sprinkle(tones, random_source, DARK, 0.06)
    for x, y in spread_points(random_source, 5, 6):
        cells = blob(random_source, x, y, random_source.uniform(1.5, 2.6), random_source.uniform(1.0, 1.6))
        shade_lump(tones, cells, BASE, LIGHT, DARK)
    x, y = random_source.randrange(SIZE), random_source.randrange(SIZE)
    for offset_x, offset_y, tone in ((0, 0, LIGHTEST), (1, 0, LIGHT), (0, 1, DARK), (1, 1, DARKEST)):
        tones[(y + offset_y) % SIZE][(x + offset_x) % SIZE] = tone
    return tones


# Bedding lines of sandstone sit in the same rows in every variant, so layers run on across tiles
SANDSTONE_LINES = (4, 11)


def sandstone(random_source):
    """Yellowish and layered: two calm bands split by bedding lines that wave and break inside the tile."""
    tones = new_tones()
    for y in range(SIZE):
        band = sum(y > line for line in SANDSTONE_LINES) % 2
        for x in range(SIZE):
            tones[y][x] = LIGHT if band else BASE
    sprinkle(tones, random_source, DARK, 0.025, 1)
    for line in SANDSTONE_LINES:
        rows = [line] * SIZE
        start = random_source.randrange(3, 8)
        step = random_source.choice((-1, 1))
        for x in range(start, start + random_source.randrange(3, 6)):
            rows[x] = line + step
        gap = random_source.randrange(2, 12)
        for x, y in enumerate(rows):
            if x in (gap, gap + 1):
                continue
            tones[y][x] = DARK
            tones[y + 1][x] = LIGHTEST if tones[y + 1][x] == LIGHT else LIGHT
    # Short thin lens of darker sand inside a band
    x, y = random_source.randrange(2, 9), random_source.choice((1, 2, 7, 8, 13, 14))
    for offset in range(random_source.randrange(3, 6)):
        tones[y][x + offset] = DARK if tones[y][x + offset] == BASE else BASE
    return tones


def limestone(random_source):
    """Light grey and smooth: soft light patches and shallow pits, sometimes a crack or a fossil shell."""
    tones = new_tones()
    for x, y in spread_points(random_source, 3, 7):
        for cell_x, cell_y in blob(random_source, x, y, random_source.uniform(2.0, 3.2), random_source.uniform(1.2, 1.8)):
            tones[cell_y][cell_x] = LIGHT
    for x, y in spread_points(random_source, 4, 5):
        tones[int(y)][int(x)] = DARK
        tones[(int(y) + 1) % SIZE][(int(x) + 1) % SIZE] = LIGHTEST
    feature = random_source.choice(("crack", "fossil", None))
    if feature == "crack":
        # Engraved into the rock, dark line with a light lower edge
        x, y = random_source.randrange(3, 9), random_source.randrange(2, 5)
        for _ in range(random_source.randrange(5, 8)):
            tones[y][x] = DARK
            if tones[y + 1][x] != DARK:
                tones[y + 1][x] = LIGHTEST
            x = min(13, x + random_source.choice((0, 1, 1, 2)))
            y = min(13, y + 1)
    if feature == "fossil":
        center_x, center_y = random_source.randrange(2, 10), random_source.randrange(2, 11)
        for offset_x, offset_y, tone in ((1, 0, DARK), (2, 0, DARK), (3, 0, DARK), (0, 1, DARK), (1, 1, LIGHTEST),
                                         (2, 1, LIGHT), (3, 1, LIGHT), (4, 1, DARK), (0, 2, DARK), (1, 2, LIGHT),
                                         (2, 2, DARK), (4, 2, DARK), (1, 3, DARK), (2, 3, DARK), (3, 3, DARK)):
            tones[center_y + offset_y][center_x + offset_x] = tone
    return tones


def granite(random_source):
    """Dark and grainy: chunky crystals as cells of a tiling Voronoi pattern, so a tile repeats seamlessly."""
    seeds = []
    for _ in range(18):
        tone = random_source.choices((DARKEST, DARK, BASE, LIGHT), (10, 30, 45, 15))[0]
        seeds.append((random_source.uniform(0, SIZE), random_source.uniform(0, SIZE), tone))
    tones = new_tones()
    owner = {}
    for y in range(SIZE):
        for x in range(SIZE):
            nearest = min(
                range(len(seeds)),
                key=lambda index: min(
                    (x - seeds[index][0] - shift_x) ** 2 + (y - seeds[index][1] - shift_y) ** 2
                    for shift_x in (-SIZE, 0, SIZE)
                    for shift_y in (-SIZE, 0, SIZE)
                )
            )
            owner[(x, y)] = nearest
            tones[y][x] = seeds[nearest][2]
    # Crystal faces catch light on their top left edge
    for (x, y), index in owner.items():
        above, left = owner[(x, (y - 1) % SIZE)], owner[((x - 1) % SIZE, y)]
        if seeds[index][2] >= BASE and above != index and left != index:
            tones[y][x] = min(LIGHTEST, seeds[index][2] + 1)
    # Specks of light feldspar and black mica
    for _ in range(4):
        tones[random_source.randrange(SIZE)][random_source.randrange(SIZE)] = random_source.choice((LIGHTEST, DARKEST))
    return tones


ROCKS = {
    "Soil": (soil, palette.SOIL),
    "Sandstone": (sandstone, palette.SANDSTONE),
    "Limestone": (limestone, palette.LIMESTONE),
    "Granite": (granite, palette.GRANITE),
}


def render(tones, colors):
    image = Image.new("RGBA", (SIZE, SIZE))
    image.putdata([colors[tone] for row in tones for tone in row])
    return image


def sheet(tiles):
    image = Image.new("RGBA", (SIZE * len(tiles), SIZE))
    for index, tile in enumerate(tiles):
        image.paste(tile, (index * SIZE, 0))
    return image


def save_sprite(image, path):
    """Writes the sprite only when its pixels changed."""
    if path.exists():
        with Image.open(path) as saved:
            # Another computer compresses the same pixels into other PNG bytes -> git would show an unchanged sprite as changed
            if saved.size == image.size and saved.convert("RGBA").tobytes() == image.tobytes():
                return
    image.save(path)


def build():
    """Renders every rock and its back wall, returns {name: (tiles, back walls)}."""
    random_source = random.Random(16)
    rocks = {}
    for name, (generate, color) in ROCKS.items():
        variants = [generate(random_source) for _ in range(VARIANTS)]
        rocks[name] = (
            [render(tones, palette.ramp(color)) for tones in variants],
            [render(tones, palette.back_wall_ramp(color)) for tones in variants],
        )
    return rocks


def darkness(random_source):
    """Unlit cell, the same for every rock and every dug cell, so darkness tells nothing about the block."""
    tones = new_tones()
    for x, y in spread_points(random_source, 4, 7):
        cells = blob(random_source, x, y, random_source.uniform(2.5, 3.5), random_source.uniform(1.6, 2.2))
        shade_lump(tones, cells, BASE, LIGHT, DARK)
    return render(tones, palette.ramp(palette.DARKNESS, 0.35))


def build_darkness():
    random_source = random.Random(5)
    return [darkness(random_source) for _ in range(VARIANTS)]


# Sides of a cell as bits, an edge sheet has one frame for each of the 16 combinations in this order
TOP, RIGHT, BOTTOM, LEFT = 1, 2, 4, 8
SIDES = (TOP, RIGHT, BOTTOM, LEFT)
EDGE_LIGHT = (255, 244, 224)
EDGE_DARK = palette.hex_to_rgb(palette.DARKNESS)

# Back wall of a dug cell, the bit is set where the neighbour is solid
# Rock overhead casts the deepest shadow, walls a shorter one, the floor only a thin line
BACK_WALL_SHADOW = {
    TOP: [(EDGE_DARK, 200), (EDGE_DARK, 130), (EDGE_DARK, 70), (EDGE_DARK, 30)],
    RIGHT: [(EDGE_DARK, 140), (EDGE_DARK, 60)],
    BOTTOM: [(EDGE_DARK, 90)],
    LEFT: [(EDGE_DARK, 140), (EDGE_DARK, 60)],
}

# Rock next to a dug cell, the bit is set where the neighbour is dug
# A dark rim parts rock from the dug cell, then a floor catches light and a ceiling darkens on its underside
ROCK_EDGE = {
    TOP: [(EDGE_DARK, 170), (EDGE_LIGHT, 120), (EDGE_LIGHT, 40)],
    RIGHT: [(EDGE_DARK, 150), (EDGE_LIGHT, 55)],
    BOTTOM: [(EDGE_DARK, 170), (EDGE_DARK, 80)],
    LEFT: [(EDGE_DARK, 150), (EDGE_LIGHT, 55)],
}


def edge_frame(mask, bands):
    """Transparent overlay with bands of colour along the sides in the mask, the stronger band wins in a corner."""
    pixels = {}
    for side in SIDES:
        if not mask & side:
            continue
        for depth, (color, alpha) in enumerate(bands[side]):
            for along in range(SIZE):
                x, y = {
                    TOP: (along, depth),
                    RIGHT: (SIZE - 1 - depth, along),
                    BOTTOM: (along, SIZE - 1 - depth),
                    LEFT: (depth, along),
                }[side]
                if alpha > pixels.get((x, y), (None, 0))[1]:
                    pixels[(x, y)] = (color, alpha)
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for (x, y), (color, alpha) in pixels.items():
        image.putpixel((x, y), color + (alpha,))
    return image


def build_edges():
    return {
        "BackWallShadow": [edge_frame(mask, BACK_WALL_SHADOW) for mask in range(16)],
        "RockEdge": [edge_frame(mask, ROCK_EDGE) for mask in range(16)],
    }


def save(rocks):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, (tiles, walls) in rocks.items():
        save_sprite(sheet(tiles), SPRITES / f"{name}.png")
        save_sprite(sheet(walls), SPRITES / f"{name}BackWall.png")
    save_sprite(sheet(build_darkness()), SPRITES / "Darkness.png")
    for name, frames in build_edges().items():
        save_sprite(sheet(frames), SPRITES / f"{name}.png")


def preview(rocks):
    """Catalog of variants and walls, then a slice of the world with a tunnel at the game's 3x scale."""
    scale = 6
    label_width = 150
    font = ImageFont.load_default(14)
    background = (24, 22, 26)
    catalog = Image.new("RGB", (label_width + 7 * (SIZE * scale + 8), 16 + len(rocks) * (SIZE * scale + 12)), background)
    draw = ImageDraw.Draw(catalog)
    for row, (name, (tiles, walls)) in enumerate(rocks.items()):
        top = 16 + row * (SIZE * scale + 12)
        draw.text((16, top + SIZE * scale // 2 - 8), name, font=font, fill=(220, 214, 204))
        for column, tile in enumerate(tiles + [None] + walls):
            if tile is not None:
                big = tile.resize((SIZE * scale, SIZE * scale), Image.NEAREST)
                catalog.paste(big, (label_width + column * (SIZE * scale + 8), top))

    # Darkness, then every edge frame laid over a mid grey so its bands show
    scale_small = 3
    rows_of_extras = [("Darkness", build_darkness())] + list(build_edges().items())
    extras = Image.new("RGB", (label_width + 16 * (SIZE * scale_small + 6), len(rows_of_extras) * (SIZE * scale_small + 12)), background)
    extras_draw = ImageDraw.Draw(extras)
    for row, (name, frames) in enumerate(rows_of_extras):
        top = row * (SIZE * scale_small + 12)
        extras_draw.text((16, top + SIZE * scale_small // 2 - 8), name, font=font, fill=(220, 214, 204))
        for column, frame in enumerate(frames):
            under = Image.new("RGBA", (SIZE, SIZE), (128, 124, 120, 255))
            under.alpha_composite(frame)
            big = under.resize((SIZE * scale_small, SIZE * scale_small), Image.NEAREST)
            extras.paste(big, (label_width + column * (SIZE * scale_small + 6), top))
    joined = Image.new("RGB", (max(catalog.width, extras.width), catalog.height + extras.height), background)
    joined.paste(catalog, (0, 0))
    joined.paste(extras, (0, catalog.height))
    catalog = joined

    # World slice 40 x 22 blocks, the camera view, rows of each rock and a stair tunnel through all of them
    columns, rows = 40, 22
    layer_rows = [("Soil", 5), ("Sandstone", 6), ("Limestone", 6), ("Granite", 5)]
    layer_of_row = [name for name, count in layer_rows for _ in range(count)]
    random_source = random.Random(3)
    dug = set()
    for step in range(16):
        for height in range(3):
            dug.add((4 + step, 1 + step + height))
    for x in range(20, 34):
        for y in (16, 17):
            dug.add((x, y))
    for x in range(26, 32):
        for y in range(9, 12):
            dug.add((x, y))
    world = Image.new("RGBA", (columns * SIZE, rows * SIZE))
    for y in range(rows):
        for x in range(columns):
            tiles, walls = rocks[layer_of_row[y]]
            source = walls if (x, y) in dug else tiles
            world.paste(source[random_source.randrange(VARIANTS)], (x * SIZE, y * SIZE))
    world = world.resize((columns * SIZE * 3, rows * SIZE * 3), Image.NEAREST).convert("RGB")

    result = Image.new("RGB", (max(catalog.width, world.width), catalog.height + world.height + 16), background)
    result.paste(catalog, (0, 0))
    result.paste(world, (0, catalog.height + 16))
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(PREVIEWS / "blocks.png")


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built)
