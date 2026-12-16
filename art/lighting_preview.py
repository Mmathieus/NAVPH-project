"""
Preview of the light model in a tunnel, the reference for lighting in Unity.

Run from the repo root: python art/lighting_preview.py
Writes art/previews/lighting.png and art/previews/lighting_flicker.gif.
Light sources are plain markers, the miner and the torch sprite are not part of this preview.
"""
import heapq
import math
import random

from PIL import Image

import blocks
import palette
import sprites

SCALE = 3
COLUMNS, ROWS = 30, 14

# Radius and falloff in blocks from GDD chapter 4, the rest as tuned in the game
TORCH_RADIUS = 4
LAMP_RADIUS = 5
FALLOFF_BLOCKS = 1
FALLOFF_LEVEL = 0.5
# Brightness by rock blocks the light passed through before reaching a cell, past the last level is darkness.
# An exposed block has none in front of it, a tunnel behind a wall of 1 block has one.
ROCK_LEVELS = (1.0, 0.55, 0.3)
# Torch and lamp share one warm tint of the palette LAMP color
WARM_TINT = 0.3
# Share of brightness a light loses at the deepest flicker, as in the game
FLICKER = 0.08


def tunnel():
    """Dug cells of the scene: stairs down from the left, a tunnel 2 blocks high, a room 3 blocks high, a corridor below."""
    dug = set()
    for x in range(9, 28):
        dug |= {(x, 8), (x, 9)}
    for x in range(18, 24):
        dug.add((x, 7))
    # Behind a floor of 1 block -> the lamp has to light it only dimly
    for x in range(18, 25):
        dug.add((x, 11))
    for step in range(6):
        for height in range(3):
            dug.add((8 - step, 7 - step + height))
    return dug


DUG = tunnel()
TORCH_CELL = (10, 8)
# Feet of the miner, the body covers this cell and the one above
MINER_CELL = (21, 9)
# Center x, center y, radius, color, tint, flicker phase
LIGHTS = (
    (TORCH_CELL[0] + 0.5, TORCH_CELL[1] + 0.5, TORCH_RADIUS, palette.LAMP, WARM_TINT, 0.0),
    (MINER_CELL[0] + 0.5, MINER_CELL[1] - 0.5, LAMP_RADIUS, palette.LAMP, WARM_TINT, 1.7),
)


def layer(y):
    return "Sandstone" if y < 7 else "Limestone"


def rock_depths(center_x, center_y, radius):
    """Fewest rock blocks the light passes through before each cell, the cell itself does not count."""
    start = (int(center_x), int(center_y))
    best = {start: 0}
    queue = [(0, start)]
    while queue:
        depth, (x, y) = heapq.heappop(queue)
        if depth > best[(x, y)]:
            continue
        for next_x, next_y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            inside = 0 <= next_x < COLUMNS and 0 <= next_y < ROWS
            if not inside or math.hypot(next_x + 0.5 - center_x, next_y + 0.5 - center_y) > radius + FALLOFF_BLOCKS:
                continue
            next_depth = depth + ((x, y) not in DUG)
            if next_depth < best.get((next_x, next_y), len(ROCK_LEVELS)):
                best[(next_x, next_y)] = next_depth
                heapq.heappush(queue, (next_depth, (next_x, next_y)))
    return best


DEPTHS = [rock_depths(*light[:3]) for light in LIGHTS]


def tint_of(color, strength):
    """Factor of each channel for light tinted by a color at a strength from 0 to 1, the brightest channel stays 1."""
    channels = palette.hex_to_rgb(color)
    return tuple(1 - strength + strength * channel / max(channels) for channel in channels)


def light_at(x, y, frame):
    """Brightness of a cell and the tint of its strongest light."""
    best, tint = 0.0, (1.0, 1.0, 1.0)
    for (center_x, center_y, radius, color, strength, phase), depths in zip(LIGHTS, DEPTHS):
        depth = depths.get((x, y), len(ROCK_LEVELS))
        if depth >= len(ROCK_LEVELS):
            continue
        distance = math.hypot(x + 0.5 - center_x, y + 0.5 - center_y)
        step = 1.0 if distance <= radius else FALLOFF_LEVEL if distance <= radius + FALLOFF_BLOCKS else 0.0
        # Only brightness flickers, the edges of the steps stay put
        flicker = 1 - FLICKER * (0.5 + 0.5 * math.sin(frame * 1.9 + phase)) * (0.6 + 0.4 * math.sin(frame * 3.3 + phase))
        level = step * ROCK_LEVELS[depth] * flicker
        if level > best:
            best, tint = level, tint_of(color, strength)
    return best, tint


def side_mask(x, y, want_dug):
    """Sides whose neighbor is dug, or solid when want_dug is false, as the bits of blocks.SIDES."""
    mask = 0
    for bit, (offset_x, offset_y) in zip(blocks.SIDES, ((0, -1), (1, 0), (0, 1), (-1, 0))):
        neighbor = (x + offset_x, y + offset_y)
        inside = 0 <= neighbor[0] < COLUMNS and 0 <= neighbor[1] < ROWS
        if inside and (neighbor in DUG) == want_dug:
            mask |= bit
    return mask


def cell_image(x, y, frame, rocks, darkness, edges, variant):
    """Block of a cell with its overlays at its light, darkness where no light reaches."""
    tiles, walls = rocks[layer(y)]
    dark = darkness[(x * 3 + y * 5) % blocks.VARIANTS]
    level, tint = light_at(x, y, frame)
    if level <= 0:
        return dark.copy()
    if (x, y) in DUG:
        image = walls[variant[(x, y)]].copy()
        image.alpha_composite(edges["BackWallShadow"][side_mask(x, y, False)])
    else:
        image = tiles[variant[(x, y)]].copy()
        image.alpha_composite(edges["RockEdge"][side_mask(x, y, True)])
    lit = Image.new("RGBA", image.size)
    lit.putdata([
        (round(red * level * tint[0]), round(green * level * tint[1]), round(blue * level * tint[2]), 255)
        for red, green, blue, _ in image.get_flattened_data()
    ])
    # A dimmer cell shows more of the darkness texture, so the steps join the darkness smoothly
    return Image.blend(lit, dark, min(0.75, (1 - level) * 0.7)) if level < 0.9 else lit


def markers(image):
    """Torch and miner as plain shapes in their palette colors."""
    size = sprites.SIZE
    torch_x, torch_y = TORCH_CELL[0] * size + 7, TORCH_CELL[1] * size + 4
    image.paste(palette.hex_to_rgb(palette.WOOD), (torch_x, torch_y + 4, torch_x + 2, torch_y + 11))
    image.paste(palette.hex_to_rgb(palette.TORCH), (torch_x - 1, torch_y, torch_x + 3, torch_y + 4))
    miner_x, miner_y = MINER_CELL[0] * size + 4, (MINER_CELL[1] - 1) * size + 2
    image.paste(palette.hex_to_rgb(palette.MINER), (miner_x, miner_y, miner_x + 8, miner_y + 30))
    image.paste(palette.hex_to_rgb(palette.LAMP), (miner_x + 5, miner_y + 2, miner_x + 8, miner_y + 5))


def scene(frame, rocks, darkness, edges, variant):
    """The tunnel at a frame of the flicker with the markers, scaled up by SCALE."""
    size = sprites.SIZE
    image = Image.new("RGBA", (COLUMNS * size, ROWS * size))
    for y in range(ROWS):
        for x in range(COLUMNS):
            image.paste(cell_image(x, y, frame, rocks, darkness, edges, variant), (x * size, y * size))
    markers(image)
    return image.resize((image.width * SCALE, image.height * SCALE), Image.NEAREST).convert("RGB")


if __name__ == "__main__":
    built = (blocks.build(), blocks.build_darkness(), blocks.build_edges())
    source = random.Random(4)
    cell_variants = {(x, y): source.randrange(blocks.VARIANTS) for x in range(COLUMNS) for y in range(ROWS)}
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    scene(0, *built, cell_variants).save(sprites.PREVIEWS / "lighting.png")
    frames = [scene(frame, *built, cell_variants).quantize(255) for frame in range(10)]
    frames[0].save(
        sprites.PREVIEWS / "lighting_flicker.gif",
        save_all=True,
        append_images=frames[1:],
        duration=110,
        loop=0
    )
