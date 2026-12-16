"""
Block sprites of Meine Mine, 16 x 16 px, with a preview.

Run from the repo root: python art/blocks.py
Sheets go to MeineMine/Assets/Sprites/Blocks/, frames side by side, Unity slices them by 16 x 16.
Every rock has a sheet of 3 variants, a sheet of its back wall and a sheet of its rubble.
Foundation, grass and darkness have 3 variants each.
Edge overlays have 16 frames, one for each combination of sides.
The crack overlay has 3 variants at the first stage of the warning, then the same 3 grown at the second.
The dig crack overlay has the same 3 variants at each of its 4 stages, one after another.
The preview goes to art/previews/blocks.png.
"""
import math
import random
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SIZE = sprites.SIZE
VARIANTS = 3
SPRITES = sprites.SPRITES / "Blocks"


def new_tones(tone=BASE):
    return [[tone] * SIZE for _ in range(SIZE)]


def sprinkle(tones, random_source, tone, share, margin=0):
    """Sets a random share of the pixels to the tone, a margin of pixels along the sides stays."""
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
    """Light gray and smooth: soft light patches and shallow pits, sometimes a crack or a fossil shell."""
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


# The largest chunks of a rubble tile keep the look of their rock, the rest is rubble gray
ROCK_CHUNKS = 3


def rubble_chunks(random_source):
    """Angular chunks of different sizes as cells of a tiling Voronoi pattern, the chunk of each pixel or None in a gap."""
    chunks = []
    for x, y in spread_points(random_source, 9, 4):
        tone = random_source.choices((DARK, BASE, LIGHT), (25, 50, 25))[0]
        # Subtracted from the distance to the chunk -> a larger bonus grows a larger chunk
        chunks.append((x, y, tone, random_source.uniform(0, 1.6)))
    owner = {}
    for y in range(SIZE):
        for x in range(SIZE):
            first, second = sorted(
                (math.hypot(wrapped_distance(x + 0.5, chunk_x), wrapped_distance(y + 0.5, chunk_y)) - bonus, index)
                for index, (chunk_x, chunk_y, _, bonus) in enumerate(chunks)
            )[:2]
            # A pixel almost as close to the second chunk as to the first lies in the gap between them
            owner[(x, y)] = None if second[0] - first[0] < 1.1 else first[1]
    return chunks, owner


def rubble(layout, rock_tones, rock_colors):
    """Loose broken rock: gray chunks parted by dark gaps, the largest chunks keep the look of the rock they broke off."""
    chunks, owner = layout
    rock_chunks = {index for index, _ in Counter(index for index in owner.values() if index is not None).most_common(ROCK_CHUNKS)}
    gray = palette.ramp(palette.RUBBLE, 1.3)
    pixels = []
    for y in range(SIZE):
        for x in range(SIZE):
            index = owner[(x, y)]
            if index is None:
                pixels.append(gray[DARKEST])
                continue
            # Lit from above like soil clods, the top edge of a chunk catches light and its bottom edge sits in shadow
            shift = (owner[(x, (y - 1) % SIZE)] is None) - (owner[(x, (y + 1) % SIZE)] is None)
            if index in rock_chunks:
                pixels.append(palette.tone(rock_colors, rock_tones[y][x] + shift))
            else:
                pixels.append(gray[chunks[index][2] + shift])
    image = Image.new("RGBA", (SIZE, SIZE))
    image.putdata(pixels)
    return image


def build_rubble():
    """Rubble of every rock with the same chunks, {rock name: variants}."""
    # Own random sources -> a change to rubble leaves the rocks as they are
    random_source = random.Random("Rubble")
    layouts = [rubble_chunks(random_source) for _ in range(VARIANTS)]
    rubble_of = {}
    for name, (generate, color) in ROCKS.items():
        rock_source = random.Random(f"{name}Rubble")
        rubble_of[name] = [rubble(layout, generate(rock_source), palette.ramp(color)) for layout in layouts]
    return rubble_of


def foundation(random_source):
    """Cast concrete under the buildings, one even color with a few small pores."""
    tones = new_tones()
    for _ in range(6):
        tones[random_source.randrange(SIZE)][random_source.randrange(SIZE)] = DARK
    return render(tones, palette.ramp(palette.FOUNDATION, 0.8))


def build_foundation():
    random_source = random.Random("Foundation")
    return [foundation(random_source) for _ in range(VARIANTS)]


# Color outside the GDD palette, picked for the grass here
GRASS = "6FA83A"


def grass(random_source):
    """Soil at the surface under a strip of grass, blade tips stand out against the background."""
    soil_colors = palette.ramp(palette.SOIL)
    image = render(soil(random_source), soil_colors)
    colors = palette.ramp(GRASS)
    for x in range(SIZE):
        depth = random_source.choice((3, 4, 4, 5))
        # A gap between blade tips shows the background behind
        top = 1 if random_source.random() < 0.4 else 0
        image.putpixel((x, 0), (0, 0, 0, 0))
        # Every column is a blade of its own tone, its tip catches light and its root sits in shadow
        blade = random_source.choice((DARK, BASE, BASE, LIGHT))
        for y in range(top, depth):
            image.putpixel((x, y), colors[LIGHTEST if y == top else DARK if y == depth - 1 else blade])
        # Grass casts a shadow on the soil right under it
        image.putpixel((x, depth), soil_colors[DARKEST])
    return image


def build_grass():
    random_source = random.Random("Grass")
    return [grass(random_source) for _ in range(VARIANTS)]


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

# Back wall of a dug cell, the bit is set where the neighbor is solid.
# Rock overhead casts the deepest shadow, walls a shorter one, the floor only a thin line.
BACK_WALL_SHADOW = {
    TOP: [(EDGE_DARK, 200), (EDGE_DARK, 130), (EDGE_DARK, 70), (EDGE_DARK, 30)],
    RIGHT: [(EDGE_DARK, 140), (EDGE_DARK, 60)],
    BOTTOM: [(EDGE_DARK, 90)],
    LEFT: [(EDGE_DARK, 140), (EDGE_DARK, 60)],
}

# Rock next to a dug cell, the bit is set where the neighbor is dug.
# A dark rim parts rock from the dug cell, then a floor catches light and a ceiling darkens on its underside.
ROCK_EDGE = {
    TOP: [(EDGE_DARK, 170), (EDGE_LIGHT, 120), (EDGE_LIGHT, 40)],
    RIGHT: [(EDGE_DARK, 150), (EDGE_LIGHT, 55)],
    BOTTOM: [(EDGE_DARK, 170), (EDGE_DARK, 80)],
    LEFT: [(EDGE_DARK, 150), (EDGE_LIGHT, 55)],
}


def edge_frame(mask, bands):
    """Transparent overlay with bands along the sides in the mask, from the side inwards, the stronger band wins in a corner."""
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


# Steps of a crack drawn at the first stage, half the block, the second stage draws all of them
FIRST_STAGE_STEPS = 7


def crack_walk(random_source, start, length, first_step, shifts):
    """Crack walking up a row per step, every sideways shift fills the row too, so the line never breaks into a checker."""
    (x, y), cells = start, {}
    for step in range(first_step, first_step + length):
        cells.setdefault((x, y), step)
        x = min(SIZE - 2, max(1, x + random_source.choice(shifts)))
        cells.setdefault((x, y), step)
        y -= 1
        if y < 1:
            break
    return cells


def crack_cells(random_source):
    """Cracks climbing from the underside of a ceiling block, every cell with the step it appears at."""
    start = random_source.randrange(4, 12)
    main = crack_walk(random_source, (start, SIZE - 1), random_source.randrange(12, 15), 0, (-1, 0, 0, 1))
    # At the second stage a branch splits off the first crack and another crack opens beside it
    side = random_source.choice((-1, 1))
    fork = next(cell for cell, step in main.items() if step == 4)
    branch = crack_walk(random_source, fork, random_source.randrange(3, 6), FIRST_STAGE_STEPS, (side, side, 0))
    beside = random_source.choice([x for x in range(2, SIZE - 2) if abs(x - start) >= 4])
    second = crack_walk(random_source, (beside, SIZE - 1), random_source.randrange(5, 8), FIRST_STAGE_STEPS, (-1, 0, 0, 1))
    return second | branch | main


def crack_frame(cells):
    """Dark crack with a light lip on its right, so it reads as cut into the rock."""
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    for x, y in cells:
        if (x + 1, y) not in cells and x + 1 < SIZE:
            image.putpixel((x + 1, y), EDGE_LIGHT + (90,))
    for x, y in cells:
        image.putpixel((x, y), EDGE_DARK + (220,))
    return image


def build_cracks():
    """3 variants at the first stage, then the same 3 grown further at the second stage."""
    random_source = random.Random("Crack")
    variants = [crack_cells(random_source) for _ in range(VARIANTS)]
    first = [crack_frame({cell for cell, step in cells.items() if step < FIRST_STAGE_STEPS}) for cells in variants]
    # The grown crack gapes wider where it started
    second = [crack_frame(set(cells) | {(x + 1, y) for (x, y), step in cells.items() if step < 3}) for cells in variants]
    return first + second


# Last step drawn at each stage of a dig crack, the last stage also forks two arms
DIG_CRACK_STAGES = (2, 4, 6, 12)
# Steps each arm waits before it opens, two opposite arms open at the first stage
DIG_CRACK_ARM_DELAYS = (0, 2, 0, 3)


def dig_crack_cells(random_source):
    """Cracks radiating from near the middle of a block being dug, every cell with the step it appears at."""
    center = (random_source.randrange(6, 10), random_source.randrange(6, 10))
    turn = random_source.uniform(0, 2 * math.pi)
    cells = {center: 0}

    def mark(cell, step):
        # The earliest step wins -> a fork never delays an arm that crosses it
        cells[cell] = min(cells.get(cell, step), step)

    for arm, delay in enumerate(DIG_CRACK_ARM_DELAYS):
        angle = turn + arm * 2 * math.pi / len(DIG_CRACK_ARM_DELAYS) + random_source.uniform(-0.35, 0.35)
        direction_x, direction_y = math.cos(angle), math.sin(angle)
        wander = 0.0
        previous = center
        for distance in range(1, 10):
            wander += random_source.choice((-0.4, 0, 0, 0, 0.4))
            x = round(center[0] + direction_x * distance - direction_y * wander)
            y = round(center[1] + direction_y * distance + direction_x * wander)
            # Stops 1 px before the edge -> unlike a crack of the ceiling, it never runs into the neighbor
            if not (1 <= x <= SIZE - 2 and 1 <= y <= SIZE - 2):
                break
            # One pixel at a time, a diagonal move fills the corner too -> the line never breaks or turns into a checker
            while previous != (x, y):
                next_x = previous[0] + (x > previous[0]) - (x < previous[0])
                next_y = previous[1] + (y > previous[1]) - (y < previous[1])
                if next_x != previous[0] and next_y != previous[1]:
                    mark((next_x, previous[1]), delay + distance)
                mark((next_x, next_y), delay + distance)
                previous = (next_x, next_y)
            if distance == 4 and arm < 2:
                side = random_source.choice((-1, 1))
                for fork_step in range(1, 3):
                    fork_x = round(x + (direction_x - side * direction_y) * fork_step * 0.75)
                    fork_y = round(y + (direction_y + side * direction_x) * fork_step * 0.75)
                    if 1 <= fork_x <= SIZE - 2 and 1 <= fork_y <= SIZE - 2:
                        mark((fork_x, fork_y), DIG_CRACK_STAGES[-1])
    return cells


def build_dig_cracks():
    """4 stages one after another, each with the same 3 variants -> a block keeps its crack as it grows."""
    random_source = random.Random("DigCrack")
    variants = [dig_crack_cells(random_source) for _ in range(VARIANTS)]
    return [crack_frame({cell for cell, step in cells.items() if step <= limit}) for limit in DIG_CRACK_STAGES for cells in variants]


def save(rocks):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, (tiles, walls) in rocks.items():
        sprites.save_sprite(sprites.sheet(tiles), SPRITES / f"{name}.png")
        sprites.save_sprite(sprites.sheet(walls), SPRITES / f"{name}BackWall.png")
    for name, variants in build_rubble().items():
        sprites.save_sprite(sprites.sheet(variants), SPRITES / f"{name}Rubble.png")
    sprites.save_sprite(sprites.sheet(build_foundation()), SPRITES / "Foundation.png")
    sprites.save_sprite(sprites.sheet(build_grass()), SPRITES / "Grass.png")
    sprites.save_sprite(sprites.sheet(build_darkness()), SPRITES / "Darkness.png")
    for name, frames in build_edges().items():
        sprites.save_sprite(sprites.sheet(frames), SPRITES / f"{name}.png")
    sprites.save_sprite(sprites.sheet(build_cracks()), SPRITES / "Crack.png")
    sprites.save_sprite(sprites.sheet(build_dig_cracks()), SPRITES / "DigCrack.png")


def preview(rocks):
    """Catalog of variants and walls, then a world slice at the game's 3x scale: surface, tunnels, cracks, collapse, foundation."""
    scale = 6
    label_width = 150
    font = ImageFont.load_default(14)
    background = sprites.PREVIEW_BACKGROUND
    rubble = build_rubble()
    foundation_tiles = build_foundation()
    grass_tiles = build_grass()
    cracks = build_cracks()
    dig_cracks = build_dig_cracks()
    # Cracks of the ceiling, then of a block being dug, on a soil, a limestone and a granite tile.
    # A stage left of the gap, the next one right of it.
    cracked = []
    for index, crack in enumerate(cracks + dig_cracks):
        tile = rocks[("Soil", "Limestone", "Granite")[index % VARIANTS]][0][0].copy()
        tile.alpha_composite(crack)
        cracked.append(tile)
    # Rubble of a rock left of the gap, the rock it broke off right of it
    catalog_rows = list(rocks.items()) + [(f"{name}Rubble", (rubble[name], tiles)) for name, (tiles, _) in rocks.items()] + [
        ("Foundation", (foundation_tiles, [])),
        ("Grass", (grass_tiles, [])),
        ("Crack", (cracked[:VARIANTS], cracked[VARIANTS:2 * VARIANTS])),
        ("DigCrack 1, 2", (cracked[2 * VARIANTS:3 * VARIANTS], cracked[3 * VARIANTS:4 * VARIANTS])),
        ("DigCrack 3, 4", (cracked[4 * VARIANTS:5 * VARIANTS], cracked[5 * VARIANTS:])),
    ]
    catalog = Image.new("RGB", (label_width + 7 * (SIZE * scale + 8), 16 + len(catalog_rows) * (SIZE * scale + 12)), background)
    draw = ImageDraw.Draw(catalog)
    for row, (name, (tiles, walls)) in enumerate(catalog_rows):
        top = 16 + row * (SIZE * scale + 12)
        draw.text((16, top + SIZE * scale // 2 - 8), name, font=font, fill=sprites.PREVIEW_LABEL)
        for column, tile in enumerate(tiles + [None] + walls):
            if tile is not None:
                big = tile.resize((SIZE * scale, SIZE * scale), Image.NEAREST)
                catalog.paste(big, (label_width + column * (SIZE * scale + 8), top), big)

    # Darkness, then every edge frame laid over a mid gray so its bands show
    scale_small = 3
    rows_of_extras = [("Darkness", build_darkness())] + list(build_edges().items())
    extras = Image.new("RGB", (label_width + 16 * (SIZE * scale_small + 6), len(rows_of_extras) * (SIZE * scale_small + 12)), background)
    extras_draw = ImageDraw.Draw(extras)
    for row, (name, frames) in enumerate(rows_of_extras):
        top = row * (SIZE * scale_small + 12)
        extras_draw.text((16, top + SIZE * scale_small // 2 - 8), name, font=font, fill=sprites.PREVIEW_LABEL)
        for column, frame in enumerate(frames):
            under = Image.new("RGBA", (SIZE, SIZE), (128, 124, 120, 255))
            under.alpha_composite(frame)
            big = under.resize((SIZE * scale_small, SIZE * scale_small), Image.NEAREST)
            extras.paste(big, (label_width + column * (SIZE * scale_small + 6), top))
    joined = Image.new("RGB", (max(catalog.width, extras.width), catalog.height + extras.height), background)
    joined.paste(catalog, (0, 0))
    joined.paste(extras, (0, catalog.height))
    catalog = joined

    # World slice 40 x 22 blocks under a row of sky, rows of each rock and a stair tunnel through all of them
    columns, rows = 40, 22
    layer_rows = [("Soil", 5), ("Sandstone", 6), ("Limestone", 6), ("Granite", 5)]
    layer_of_row = [name for name, count in layer_rows for _ in range(count)]

    # From column 29 on the boundary of limestone waves 3 rows up, the ceiling of the upper tunnel lies on it
    def layer_at(x, y):
        return "Limestone" if x >= 29 and 8 <= y < 11 else layer_of_row[y]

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
    # Collapses in both tunnels, a ceiling block crushed into rubble of its rock that fills the tunnel under it.
    # The lower one fills the tunnel down into granite with limestone rubble.
    # The upper one falls from both rocks of the boundary, each column from its own block.
    collapse = {}
    for span, ceiling, floor in ((range(27, 30), 15, 17), (range(27, 31), 8, 11)):
        for x in span:
            for y in range(ceiling, floor + 1):
                collapse[(x, y)] = layer_at(x, ceiling)
    # Foundation under a building, from the surface down
    under_building = {(x, y) for x in range(28, 38) for y in range(3)}
    world = Image.new("RGBA", (columns * SIZE, (rows + 1) * SIZE), palette.hex_to_rgb(palette.SKY) + (255,))
    for y in range(rows):
        for x in range(columns):
            tiles, walls = rocks[layer_at(x, y)]
            if (x, y) in collapse:
                source = rubble[collapse[(x, y)]]
            elif (x, y) in under_building:
                source = foundation_tiles
            elif (x, y) in dug:
                source = walls
            else:
                source = grass_tiles if y == 0 else tiles
            world.alpha_composite(source[random_source.randrange(VARIANTS)], (x * SIZE, (y + 1) * SIZE))
    # Two cracking groups in the ceiling of the lower tunnel, one at the first stage and one at the second
    for (x, y), frame in (((21, 15), 0), ((22, 15), 1), ((31, 15), VARIANTS + 2), ((32, 15), VARIANTS)):
        world.alpha_composite(cracks[frame], (x * SIZE, (y + 1) * SIZE))
    # The end of the lower tunnel is being dug, its crack at the third stage
    world.alpha_composite(dig_cracks[2 * VARIANTS], (34 * SIZE, 17 * SIZE))
    world = world.resize((world.width * 3, world.height * 3), Image.NEAREST).convert("RGB")

    result = Image.new("RGB", (max(catalog.width, world.width), catalog.height + world.height + 16), background)
    result.paste(catalog, (0, 0))
    result.paste(world, (0, catalog.height + 16))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "blocks.png")


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built)
