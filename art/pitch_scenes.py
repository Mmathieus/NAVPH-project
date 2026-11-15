"""
Pictures for the Idea Pitch slides: scenes of one concrete moment of the game each, and the key image widened for the title slide.

Run from the repo root: python art/pitch_scenes.py
Writes art/previews/pitch_*.gif and art/previews/pitch_title.png, docs/pitch/pitch.py puts them on the slides.
Scenes are built from the game sprites and lit by the light model.
The light model and its numbers come from lighting_preview.py, the sprites and the lighting of a cell from key_image.py.
"""
import heapq
import math
import random
from typing import Callable, NamedTuple

from PIL import Image

import blocks
import key_image
import lighting_preview
import miner
import palette
import sprites

SIZE = sprites.SIZE
MINER = miner.build()
TORCH_FRAMES = key_image.SUPPLIES["Torch"]
# Columns of untouched ground on each side of the key image, with them the title picture is nearly as wide as the premise
TITLE_MARGIN = 19
# Colour and tint of a light
TORCH_LIGHT = (palette.TORCH, lighting_preview.TORCH_TINT)
LAMP_LIGHT = (palette.LAMP, lighting_preview.LAMP_TINT)


class Scene(NamedTuple):
    """Cells count x from the left and y from the top."""
    name: str
    scale: int
    columns: int
    rock_rows: tuple  # rock of every row
    dug: set
    frames: int
    duration: int  # ms a frame lasts
    miner: Callable  # tick -> left and top pixel of the cell under the feet, legs sprite, body sprite
    ores: dict = {}
    cracked: tuple = ()
    supports: tuple = ()  # x, y of the floor cell, height in blocks
    torches: tuple = ()
    ladders: tuple = ()
    lamp: tuple = LAMP_LIGHT  # a scene with one hue of light gives the lamp the light of a torch
    lamp_flicker: float = lighting_preview.FLICKER  # 0 keeps the lamp steady, so a miner who stands does not blink


def standing(x, y):
    """Miner who stands on a cell, the idle frame changes every 6 ticks."""
    return lambda tick: (x * SIZE, y * SIZE, MINER["MinerLegsIdle"][0], MINER["MinerBodyIdlePickaxe1"][tick // 6 % 2])


def digging(x, y):
    """Miner who stands on a cell and swings the pickaxe."""
    return lambda tick: (x * SIZE, y * SIZE, MINER["MinerLegsIdle"][0], MINER["MinerBodyDigPickaxe1"][tick % 3])


def walking(y, start, step):
    """Miner who walks to the right along a row, start and step in pixels."""
    return lambda tick: (start + step * tick, y * SIZE, MINER["MinerLegsWalk"][tick % 8], MINER["MinerBodyWalkPickaxe1"][tick % 8])


def climbing(x, bottom, top, step):
    """Miner who climbs a ladder from the bottom cell to the top one and back down, step in pixels."""
    ticks = (bottom - top) * SIZE // step
    return lambda tick: (
        x * SIZE,
        bottom * SIZE - step * (ticks - abs(ticks - tick)),
        MINER["MinerLegsClimb"][tick % 4],
        MINER["MinerBodyClimb"][tick % 4]
    )


SCENES = (
    # Torch behind, lamp ahead and darkness between them, the ceiling cracks where the lamp barely reaches
    # The miner stands a block away from gold, which lies in granite only
    Scene(
        "darkness",
        scale=3,
        columns=22,
        rock_rows=("Limestone",) * 4 + ("Granite",) * 8,
        dug={(x, y) for x in range(18) for y in (6, 7)},
        frames=12,
        duration=130,
        miner=standing(16, 7),
        ores=dict.fromkeys(((18, 6), (18, 7), (19, 7), (19, 6), (18, 8), (20, 7)), "GoldOre"),
        cracked=((10, 5), (11, 5), (12, 5)),
        supports=((5, 7, 2),),
        torches=((2, 6),),
        lamp=TORCH_LIGHT,
        lamp_flicker=0
    ),
    # Copper at the face of a tunnel
    Scene(
        "dig",
        scale=4,
        columns=9,
        rock_rows=("Sandstone",) * 9,
        dug={(x, y) for x in range(5) for y in (4, 5)},
        frames=12,
        duration=130,
        miner=digging(4, 5),
        ores=dict.fromkeys(((5, 4), (5, 5), (6, 5), (6, 4), (5, 6), (7, 5)), "CopperOre"),
        supports=((1, 5, 2),)
    ),
    # Ladder shaft between two tunnels
    Scene(
        "climb",
        scale=4,
        columns=8,
        rock_rows=("Soil",) * 4 + ("Sandstone",) * 5,
        dug={(x, y) for x in range(3, 8) for y in (1, 2)} | {(3, y) for y in range(3, 8)} | {(x, y) for x in range(4) for y in (6, 7)},
        frames=40,
        duration=120,
        miner=climbing(3, 7, 2, 4),
        ores=dict.fromkeys(((5, 4), (6, 4), (6, 5), (0, 3), (1, 3)), "Coal"),
        torches=((6, 1),),
        ladders=tuple((3, y) for y in range(2, 8))
    ),
    # Tunnel secured by supports and torches, the miner enters and leaves outside the picture so the loop has no jump
    Scene(
        "walk",
        scale=4,
        columns=12,
        rock_rows=("Granite",) * 9,
        dug={(x, y) for x in range(12) for y in (4, 5)},
        frames=40,
        duration=90,
        miner=walking(5, -32, 6),
        ores=dict.fromkeys(((4, 6), (5, 6), (5, 7), (9, 3), (10, 3), (10, 2)), "GoldOre"),
        supports=((1, 5, 2), (5, 5, 2), (9, 5, 2)),
        torches=((3, 4), (7, 4)),
        lamp=TORCH_LIGHT
    ),
)


def solid(scene, x, y):
    return 0 <= x < scene.columns and 0 <= y < len(scene.rock_rows) and (x, y) not in scene.dug


def side_mask(x, y, wanted):
    """Sides whose neighbour passes the test, as the bits of blocks.SIDES."""
    mask = 0
    for bit, (offset_x, offset_y) in zip(blocks.SIDES, ((0, -1), (1, 0), (0, 1), (-1, 0))):
        if wanted(x + offset_x, y + offset_y):
            mask |= bit
    return mask


def block(scene, x, y, variant):
    """Unlit block of a cell with its overlays, as cell_image in key_image.py."""
    tiles, walls = key_image.ROCKS[scene.rock_rows[y]]
    if (x, y) in scene.dug:
        image = walls[variant].copy()
        image.alpha_composite(key_image.EDGES["BackWallShadow"][side_mask(x, y, lambda *cell: solid(scene, *cell))])
        return image
    image = tiles[variant].copy()
    if (x, y) in scene.ores:
        image.alpha_composite(key_image.ORES[scene.ores[(x, y)]][variant])
    image.alpha_composite(key_image.EDGES["RockEdge"][side_mask(x, y, lambda *cell: cell in scene.dug)])
    if (x, y) in scene.cracked:
        # Second stage of the warning, the ceiling can fall any moment
        image.alpha_composite(key_image.CRACKS[blocks.VARIANTS + variant])
    return image


def still(scene):
    """Blocks, ladders and supports, the part of the scene that never moves."""
    variants = random.Random(scene.name)
    image = Image.new("RGBA", (scene.columns * SIZE, len(scene.rock_rows) * SIZE))
    for y in range(len(scene.rock_rows)):
        for x in range(scene.columns):
            image.paste(block(scene, x, y, variants.randrange(blocks.VARIANTS)), (x * SIZE, y * SIZE))
    for x, y in scene.ladders:
        image.alpha_composite(key_image.SUPPLIES["Ladder"][0], (x * SIZE, y * SIZE))
    for x, y, height in scene.supports:
        # A support frame is 3 blocks tall and stands at its bottom
        image.alpha_composite(key_image.SUPPLIES["Support"][height - 1], (x * SIZE, (y - 2) * SIZE))
    return image


def stamp(image, sprite, left, top):
    """Composite a sprite, the part outside the picture is cut off."""
    box = (max(left, 0), max(top, 0), min(left + sprite.width, image.width), min(top + sprite.height, image.height))
    if box[0] < box[2] and box[1] < box[3]:
        image.alpha_composite(sprite.crop((box[0] - left, box[1] - top, box[2] - left, box[3] - top)), box[:2])


def rock_depths(scene, center_x, center_y, radius):
    """Fewest rock blocks the light passes through before each cell, as in lighting_preview.py."""
    start = (math.floor(center_x), math.floor(center_y))
    if not (0 <= start[0] < scene.columns and 0 <= start[1] < len(scene.rock_rows)):
        # A lamp outside the picture lights nothing in it
        return {}
    best = {start: 0}
    queue = [(0, start)]
    while queue:
        rock, (x, y) = heapq.heappop(queue)
        if rock > best[(x, y)]:
            continue
        for next_x, next_y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            inside = 0 <= next_x < scene.columns and 0 <= next_y < len(scene.rock_rows)
            if not inside or math.hypot(next_x + 0.5 - center_x, next_y + 0.5 - center_y) > radius + lighting_preview.FALLOFF_BLOCKS:
                continue
            next_rock = rock + ((x, y) not in scene.dug)
            if next_rock < best.get((next_x, next_y), len(lighting_preview.ROCK_LEVELS)):
                best[(next_x, next_y)] = next_rock
                heapq.heappush(queue, (next_rock, (next_x, next_y)))
    return best


def flicker(scene, tick, phase, strength):
    """Brightness of a light at a tick, whole waves fit the loop so the GIF repeats without a jump."""
    turn = math.tau * tick / scene.frames
    fast = 0.5 + 0.5 * math.sin(scene.frames // 3 * turn + 1.7 * phase)
    return 1 - strength * fast * (0.6 + 0.4 * math.sin(scene.frames // 5 * turn + 1.7 * phase))


def light_at(scene, x, y, lights, reach, tick):
    """Brightness of a cell and the tint of its strongest light, every light flickers on its own."""
    best, tint = 0.0, (1.0, 1.0, 1.0)
    for index, ((center_x, center_y, radius, color, strength, wavering), rocks) in enumerate(zip(lights, reach)):
        rock = rocks.get((x, y), len(lighting_preview.ROCK_LEVELS))
        distance = math.hypot(x + 0.5 - center_x, y + 0.5 - center_y)
        if rock >= len(lighting_preview.ROCK_LEVELS) or distance > radius + lighting_preview.FALLOFF_BLOCKS:
            continue
        step = 1.0 if distance <= radius else lighting_preview.FALLOFF_LEVEL
        level = step * lighting_preview.ROCK_LEVELS[rock] * flicker(scene, tick, index, wavering)
        if level > best:
            best, tint = level, lighting_preview.tint_of(color, strength)
    return best, tint


def frame(scene, background, tick):
    image = background.copy()
    for index, (x, y) in enumerate(scene.torches):
        # Neighbouring torches burn out of step
        image.alpha_composite(TORCH_FRAMES[(tick + index) % len(TORCH_FRAMES)], (x * SIZE, y * SIZE))
    left, top, legs, body = scene.miner(tick)
    for sprite in (legs, body):
        # Miner frames are 48 px wide with the feet at the bottom centre, so a frame starts a block left of its cell
        stamp(image, sprite, left - SIZE, top - 2 * SIZE)
    # The lamp shines from the head of the miner
    lights = [
        (x + 0.5, y + 0.5, lighting_preview.TORCH_RADIUS, *TORCH_LIGHT, lighting_preview.FLICKER)
        for x, y in scene.torches
    ]
    lights.append((left / SIZE + 0.5, top / SIZE - 0.5, lighting_preview.LAMP_RADIUS, *scene.lamp, scene.lamp_flicker))
    reach = [rock_depths(scene, *light[:3]) for light in lights]
    # Light tones each whole cell, the objects in it too, an unlit cell shows only darkness
    for y in range(len(scene.rock_rows)):
        for x in range(scene.columns):
            box = (x * SIZE, y * SIZE, (x + 1) * SIZE, (y + 1) * SIZE)
            dark = key_image.DARKNESS[(x * 3 + y * 5) % blocks.VARIANTS]
            image.paste(key_image.lit(image.crop(box), dark, *light_at(scene, x, y, lights, reach, tick)), box[:2])
    return image.convert("RGB")


def animation(scene):
    """Frames of a scene in one palette, enlarged to its scale."""
    background = still(scene)
    frames = [frame(scene, background, tick) for tick in range(scene.frames)]
    # With a palette of its own every frame would shift the colours a little, so a miner who stands would blink
    strip = Image.new("RGB", (frames[0].width * len(frames), frames[0].height))
    for index, picture in enumerate(frames):
        strip.paste(picture, (index * picture.width, 0))
    palette_source = strip.quantize(255)
    return [
        picture.quantize(palette=palette_source, dither=Image.Dither.NONE).resize(
            (picture.width * scene.scale, picture.height * scene.scale),
            Image.NEAREST
        )
        for picture in frames
    ]


def ground(first_column, columns):
    """Untouched ground under the sky as wide as the columns, at the height and scale of the key image."""
    variants = random.Random(first_column)
    image = Image.new(
        "RGBA",
        (columns * SIZE, (key_image.SKY_ROWS + key_image.DEPTHS) * SIZE),
        palette.hex_to_rgb(palette.SKY) + (255,)
    )
    for depth in range(key_image.DEPTHS):
        for column in range(first_column, first_column + columns):
            # Daylight ends above the sandstone, so every block that shows is grass or soil
            tiles = key_image.GRASS if depth == 0 else key_image.ROCKS["Soil"][0]
            level = key_image.DAYLIGHT_LEVELS[depth] if depth < len(key_image.DAYLIGHT_LEVELS) else 0.0
            dark = key_image.DARKNESS[(column * 3 + depth * 5) % blocks.VARIANTS]
            image.paste(
                key_image.lit(tiles[variants.randrange(blocks.VARIANTS)], dark, level, (1.0, 1.0, 1.0)),
                ((column - first_column) * SIZE, (key_image.SKY_ROWS + depth) * SIZE)
            )
    return image.resize((image.width * key_image.SCALE, image.height * key_image.SCALE), Image.NEAREST)


def title():
    """Key image of the GDD between two stretches of untouched ground."""
    # No light of the key image reaches past its sides, so the ground beside it needs daylight only
    parts = (ground(-TITLE_MARGIN, TITLE_MARGIN), key_image.scene(), ground(key_image.COLUMNS, TITLE_MARGIN))
    image = Image.new("RGBA", (sum(part.width for part in parts), parts[0].height))
    for index, part in enumerate(parts):
        image.paste(part, (sum(before.width for before in parts[:index]), 0))
    return image


if __name__ == "__main__":
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    title().save(sprites.PREVIEWS / "pitch_title.png")
    for scene in SCENES:
        frames = animation(scene)
        frames[0].save(
            sprites.PREVIEWS / f"pitch_{scene.name}.gif",
            save_all=True,
            append_images=frames[1:],
            duration=scene.duration,
            loop=0
        )
