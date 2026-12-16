"""
Key image of the GDD, a slice of the mine under the surface built from the game sprites and lit by the light model.

Run from the repo root: python art/key_image.py
Writes docs/gdd/figures/key_image.png, scaled up by a whole number so the pixels stay sharp in the PDF.
The miner took the stairs down from the surface and digs copper at the end of a tunnel, its ceiling cracks.
The slice lies beside the buildings, the stairs start past the foundation, which cannot be dug.
The light model and its numbers come from lighting_preview.py, daylight is added here.
"""
import heapq
import math
import random

from PIL import Image

import blocks
import lighting_preview
import miner
import ores
import palette
import sprites
import supplies

SIZE = sprites.SIZE
SCALE = 6
OUTPUT = sprites.REPOSITORY / "docs" / "gdd" / "figures" / "key_image.png"

# Columns count from the stairs entrance, rows of sky lie above the surface
COLUMNS, SKY_ROWS, DEPTHS = 32, 2, 25

# Depth where sandstone starts under each column, the soil boundary waves
SOIL_DEPTH = [8] * 13 + [9] * 7 + [8] * 5 + [7] * 7

# Stairs 3 blocks high, each step one block lower, then a tunnel 2 blocks high on the floor at depth 22
DUG = {(column, depth) for column in range(22) for depth in range(max(0, column - 2), column + 1)}
DUG |= {(column, depth) for column in range(22, 29) for depth in (20, 21)}

# Coal near the middle torch and under the tunnel, copper at the face of the tunnel
ORE_CELLS = {
    **dict.fromkeys(((10, 13), (11, 13), (11, 14), (14, 9), (15, 9), (15, 10), (25, 23), (26, 23), (26, 24)), "Coal"),
    **dict.fromkeys(((29, 20), (29, 21), (29, 22), (28, 22), (30, 21), (30, 22)), "CopperOre"),
}

# Column, depth of the lowest cell and height in blocks.
# Every third column in soil and every fifth in sandstone, as far as the stability of the rock lets the ceiling hang.
SUPPORTS = ((3, 3, 3), (6, 6, 3), (9, 9, 3), (14, 14, 3), (19, 19, 3), (22, 21, 2))
# Torches every 7 steps, so their lights meet along the whole stairs
TORCH_CELLS = ((5, 4), (12, 11), (19, 18))
# Feet of the miner, the body covers this cell and the one above
MINER_CELL = (28, 21)
# The tunnel is 6 blocks wide past the last support, its two middle ceiling blocks crack and shed dust
CRACKED = ((25, 19), (26, 19))
# Specks of dust: column and depth of the cell, then x and y of the speck in it
DUST = ((25, 20, 9, 3), (26, 20, 4, 9), (25, 21, 12, 1), (26, 21, 7, 12))

# Daylight is full down to depth 3 and gone at depth 5, it fades in the same steps as the light in rock
DAYLIGHT_LEVELS = (1.0, 1.0, 1.0) + lighting_preview.ROCK_LEVELS[1:]

# Sprites the scene is built from, the same ones the game uses
ROCKS = blocks.build()
DARKNESS = blocks.build_darkness()
GRASS = blocks.build_grass()
EDGES = blocks.build_edges()
CRACKS = blocks.build_cracks()
ORES = ores.build()
SUPPLIES = supplies.build()


def lights():
    """Center column, center depth, radius, color and tint of every light, the lamp shines from the head of the miner."""
    return tuple(
        (column + 0.5, depth + 0.5, lighting_preview.TORCH_RADIUS, palette.LAMP, lighting_preview.WARM_TINT)
        for column, depth in TORCH_CELLS
    ) + (
        (MINER_CELL[0] + 0.5, MINER_CELL[1] - 0.5, lighting_preview.LAMP_RADIUS, palette.LAMP, lighting_preview.WARM_TINT),
    )


def layer(column, depth):
    return "Soil" if depth < SOIL_DEPTH[column] else "Sandstone"


def inside(column, depth):
    return 0 <= column < COLUMNS and 0 <= depth < DEPTHS


def rock_depths(center_x, center_y, radius):
    """Fewest rock blocks the light passes through before each cell, as in lighting_preview.py."""
    start = (int(center_x), int(center_y))
    best = {start: 0}
    queue = [(0, start)]
    reach = radius + lighting_preview.FALLOFF_BLOCKS
    while queue:
        rock, (column, depth) = heapq.heappop(queue)
        if rock > best[(column, depth)]:
            continue
        for next_column, next_depth in ((column + 1, depth), (column - 1, depth), (column, depth + 1), (column, depth - 1)):
            if not inside(next_column, next_depth) or math.hypot(next_column + 0.5 - center_x, next_depth + 0.5 - center_y) > reach:
                continue
            next_rock = rock + ((column, depth) not in DUG)
            if next_rock < best.get((next_column, next_depth), len(lighting_preview.ROCK_LEVELS)):
                best[(next_column, next_depth)] = next_rock
                heapq.heappush(queue, (next_rock, (next_column, next_depth)))
    return best


def light_at(column, depth, light_sources, rock_by_light):
    """Brightness of a cell and the tint of its strongest light, daylight has no tint."""
    best = DAYLIGHT_LEVELS[depth] if depth < len(DAYLIGHT_LEVELS) else 0.0
    tint = (1.0, 1.0, 1.0)
    for (center_x, center_y, radius, color, strength), rocks in zip(light_sources, rock_by_light):
        rock = rocks.get((column, depth), len(lighting_preview.ROCK_LEVELS))
        if rock >= len(lighting_preview.ROCK_LEVELS):
            continue
        distance = math.hypot(column + 0.5 - center_x, depth + 0.5 - center_y)
        if distance <= radius:
            step = 1.0
        elif distance <= radius + lighting_preview.FALLOFF_BLOCKS:
            step = lighting_preview.FALLOFF_LEVEL
        else:
            continue
        level = step * lighting_preview.ROCK_LEVELS[rock]
        if level > best:
            best, tint = level, lighting_preview.tint_of(color, strength)
    return best, tint


def side_mask(column, depth, wanted):
    """Sides whose neighbor passes the test, as the bits of blocks.SIDES."""
    mask = 0
    for bit, (offset_x, offset_y) in zip(blocks.SIDES, ((0, -1), (1, 0), (0, 1), (-1, 0))):
        if wanted(column + offset_x, depth + offset_y):
            mask |= bit
    return mask


def is_dug(column, depth):
    return (column, depth) in DUG


def is_solid(column, depth):
    return inside(column, depth) and (column, depth) not in DUG


def cell_image(column, depth, variant):
    """Unlit block of a cell with its overlays."""
    tiles, walls = ROCKS[layer(column, depth)]
    if (column, depth) in DUG:
        image = walls[variant].copy()
        image.alpha_composite(EDGES["BackWallShadow"][side_mask(column, depth, is_solid)])
        return image
    image = (GRASS[variant] if depth == 0 else tiles[variant]).copy()
    if (column, depth) in ORE_CELLS:
        image.alpha_composite(ORES[ORE_CELLS[(column, depth)]][variant])
    image.alpha_composite(EDGES["RockEdge"][side_mask(column, depth, is_dug)])
    if (column, depth) in CRACKED:
        # Second stage of the warning, the ceiling can fall any moment
        image.alpha_composite(CRACKS[blocks.VARIANTS + variant])
    return image


def objects(image):
    """Supports, torches and the miner over the blocks, a sprite stands at the bottom center of its frame."""
    for column, depth, height in SUPPORTS:
        image.alpha_composite(SUPPLIES["Support"][height - 1], (column * SIZE, (SKY_ROWS + depth - 2) * SIZE))
    for column, depth in TORCH_CELLS:
        image.alpha_composite(SUPPLIES["Torch"][0], (column * SIZE, (SKY_ROWS + depth) * SIZE))
    # Miner frames are 48 px wide with the feet at the bottom center, so a frame starts a block left of its column
    corner = ((MINER_CELL[0] - 1) * SIZE, (SKY_ROWS + MINER_CELL[1] - 2) * SIZE)
    image.alpha_composite(miner.legs(miner.POSES["Idle"][0]), corner)
    image.alpha_composite(miner.body(miner.POSES["DigSide"][1], 1), corner)
    # Dust is a particle effect in Unity, a few specks of rubble here
    dust = palette.ramp(palette.RUBBLE)[palette.LIGHT]
    for column, depth, x, y in DUST:
        image.paste(dust, (column * SIZE + x, (SKY_ROWS + depth) * SIZE + y, column * SIZE + x + 2, (SKY_ROWS + depth) * SIZE + y + 2))


def lit(block, darkness, level, tint):
    """Block at a light level, the same way as cell_image in lighting_preview.py."""
    if level <= 0:
        return darkness.copy()
    image = Image.new("RGBA", block.size)
    image.putdata([
        (round(red * level * tint[0]), round(green * level * tint[1]), round(blue * level * tint[2]), 255)
        for red, green, blue, _ in block.get_flattened_data()
    ])
    return Image.blend(image, darkness, min(0.75, (1 - level) * 0.7)) if level < 0.9 else image


def scene():
    """The slice with its objects, every cell toned by its light, scaled up by SCALE."""
    variants = random.Random(8)
    image = Image.new("RGBA", (COLUMNS * SIZE, (SKY_ROWS + DEPTHS) * SIZE), palette.hex_to_rgb(palette.SKY) + (255,))
    for depth in range(DEPTHS):
        for column in range(COLUMNS):
            block = cell_image(column, depth, variants.randrange(blocks.VARIANTS))
            image.alpha_composite(block, (column * SIZE, (SKY_ROWS + depth) * SIZE))
    objects(image)
    # Light tones each whole cell, the objects in it too, an unlit cell shows only darkness
    light_sources = lights()
    rock_by_light = [rock_depths(*light[:3]) for light in light_sources]
    for depth in range(DEPTHS):
        for column in range(COLUMNS):
            box = (column * SIZE, (SKY_ROWS + depth) * SIZE, (column + 1) * SIZE, (SKY_ROWS + depth + 1) * SIZE)
            dark = DARKNESS[(column * 3 + depth * 5) % blocks.VARIANTS]
            image.paste(lit(image.crop(box), dark, *light_at(column, depth, light_sources, rock_by_light)), box[:2])
    return image.resize((image.width * SCALE, image.height * SCALE), Image.NEAREST)


if __name__ == "__main__":
    sprites.save_sprite(scene(), OUTPUT)
