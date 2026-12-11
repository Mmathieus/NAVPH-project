"""
Building sprites of Meine Mine: warehouse, contract board, shop and the spoil heap, with a preview.

Run from the repo root: python art/buildings.py
Widths are in GDD chapter 6, heights follow the camera view at the buildings in the same chapter.
A building stands at the bottom of its frame and leaves 1 px free at its sides and top for the highlight.
The highlight is a light ring around the building that E applies to (GDD 7.3).
Sheets go to MeineMine/Assets/Sprites/Buildings/, a building has two frames: the building, then its highlight.
The spoil heap has a frame for each stage, the first one empty, every next stage adds the same area of spoil.
The preview goes to art/previews/buildings.png: buildings without and with their highlight, the heap stages, the camera view.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

import blocks
import miner
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SIZE = sprites.SIZE
SPRITES = sprites.SPRITES / "Buildings"

# Colors outside the GDD palette are picked for the buildings here.
# They stay calm, the ores are the most saturated colors of the game.
OUTLINE = miner.OUTLINE
HIGHLIGHT = blocks.EDGE_LIGHT + (255,)
WOOD = palette.ramp(palette.WOOD)
METAL = palette.ramp("5B6272")
SHEET = palette.ramp("A7AFB6", 0.8)
PLASTER = palette.ramp("D6C6A4", 0.6)
STONE = palette.ramp("8E8A84", 0.8)
TILES = palette.ramp("A35A3E", 0.9)
GLASS = palette.ramp("3E5A6E", 0.8)
PAINT = palette.ramp("5A8A62")
PAPER = palette.ramp("E8E1CF", 0.5)
CORK = palette.ramp("6E4C34")
STEEL = palette.ramp("9AA1AB")
BRASS = palette.ramp("B48A40")

# Barrel at the warehouse wall, digits are tones of the wood ramp, m and M the steel hoops
BARREL = (
    ".OOOOOOOOO.",
    ".O4333332O.",
    "OmMMMMMMMmO",
    "O332222211O",
    "O332222211O",
    "O332222211O",
    "OmMMMMMMMmO",
    "O332222211O",
    "O332222211O",
    "O332222211O",
    "OmMMMMMMMmO",
    ".O3222221O.",
    ".OOOOOOOOO.",
)
BARREL_COLORS = {"O": OUTLINE, "m": STEEL[DARK], "M": STEEL[BASE]} | {str(shade): color for shade, color in enumerate(WOOD)}

# Spoil heap: soil and rubble in the colors of their blocks
HEAP_STAGES = 7
# Rise per pixel across, a low slope of loose spoil, about 34 degrees
HEAP_SLOPE = 2 / 3
# Pixels, the last stage is about this high: above the miner, under half the warehouse
HEAP_PEAK = 37
# The foot of a dump spreads this much past the slope
HEAP_FOOT = 1.15
SOIL = palette.ramp(palette.SOIL)
RUBBLE = palette.ramp(palette.RUBBLE, 1.3)
# Rubble stones in the spoil: L light, B base, D dark, a dot stays soil
SMALL_STONES = (("LB", "BD"), ("LB",), ("LBB", "BBD"))
LARGE_STONES = ((".LB.", "LBBB", "BBBD", ".DD."), ("LBB", "BBD", ".D."), (".LBB", "LBBD", "BBD."))
STONE_TONES = {"L": LIGHT, "B": BASE, "D": DARK}


def tone(ramp, shade):
    """Shade of a ramp, a shade past either end stays at that end."""
    return ramp[max(DARKEST, min(LIGHTEST, shade))]


def gable_row(x, width, slope):
    """Top row of a gable roof at column x, the ridge is at row 1 in the middle and the roof drops a row every slope columns."""
    return 1 + int(abs(x - (width - 1) / 2) // slope)


def outline(image):
    """Turns opaque pixels at the edge of the silhouette into the outline, the frame border counts as empty."""
    pixels = image.load()
    width, height = image.size

    def empty(x, y):
        return not (0 <= x < width and 0 <= y < height) or pixels[x, y][3] == 0

    edge = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if pixels[x, y][3] and any(empty(x + step_x, y + step_y) for step_x, step_y in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    ]
    for point in edge:
        pixels[point] = OUTLINE
    return image


def highlight(building):
    """Light ring a pixel wide around the building, also across its corners."""
    pixels = building.load()
    width, height = building.size
    ring = Image.new("RGBA", building.size)
    for y in range(height):
        for x in range(width):
            if pixels[x, y][3] == 0 and any(
                0 <= x + step_x < width and 0 <= y + step_y < height and pixels[x + step_x, y + step_y][3]
                for step_x in (-1, 0, 1)
                for step_y in (-1, 0, 1)
            ):
                ring.putpixel((x, y), HIGHLIGHT)
    return ring


def pane(image, left, top, right, bottom, items=()):
    """Glass with items behind it, the frame shades its top row and a glint crosses its upper left corner."""
    draw = ImageDraw.Draw(image)
    draw.rectangle((left, top, right, bottom), fill=GLASS[BASE])
    draw.line((left, top, right, top), fill=GLASS[DARKEST])
    for item, position in items:
        image.alpha_composite(item, position)
    draw = ImageDraw.Draw(image)
    for offset in (4, 6):
        if offset < min(right - left, bottom - top):
            draw.line((left + 1, top + offset, left + offset, top + 1), fill=GLASS[LIGHT])


def crate(draw, left, top, right, bottom):
    """Crate of light boards in a darker rim with a brace across it, the outline comes with its layer."""
    draw.rectangle((left, top, right, bottom), fill=WOOD[DARK])
    draw.line((left, top, right, top), fill=WOOD[LIGHT])
    draw.rectangle((left + 2, top + 2, right - 2, bottom - 2), fill=WOOD[LIGHT])
    for y in range(top + 5, bottom - 2, 3):
        draw.line((left + 2, y, right - 2, y), fill=WOOD[BASE])
    draw.line((left + 2, bottom - 2, right - 2, top + 2), fill=WOOD[DARK], width=2)


def warehouse():
    """Hall of corrugated sheets under a low gable of sheet metal, wooden double doors in the middle, crates and barrels beside them."""
    image = Image.new("RGBA", (8 * SIZE, 5 * SIZE))
    draw = ImageDraw.Draw(image)
    pixels = image.load()
    width, height = image.size

    # Sheets with a rib every 4 px, overlapping every 22 rows, the wall reaches up under the roof into the gable
    for x in range(4, width - 4):
        wall_top = gable_row(x, width, 3) + 4
        for y in range(wall_top, height):
            shade = DARKEST if y % 22 == 0 else (LIGHT, BASE, DARK, BASE)[x % 4]
            # The roof shades 3 rows of the wall under it
            pixels[x, y] = tone(SHEET, shade - (y < wall_top + 3))
    # Corner trims and a concrete plinth hold the sheets
    for x, shade in ((4, LIGHT), (5, BASE), (width - 6, DARK), (width - 5, DARKEST)):
        draw.line((x, gable_row(x, width, 3) + 4, x, height - 1), fill=METAL[shade])
    for y, shade in zip(range(height - 4, height), (LIGHT, BASE, BASE, DARK)):
        draw.line((4, y, width - 5, y), fill=STONE[shade])

    # Edge of the sheet metal roof, 4 px thick, from the eaves 3 px past the wall up to the ridge
    for x in range(1, width - 1):
        top = gable_row(x, width, 3)
        for depth, shade in enumerate((LIGHT, BASE, BASE, DARKEST)):
            pixels[x, top + depth] = METAL[shade]

    # Louvered vent in the gable
    draw.rectangle((58, 8, 69, 17), fill=OUTLINE)
    for y in range(9, 17, 2):
        draw.line((59, y, 68, y), fill=WOOD[BASE])

    # Wooden double doors under a concrete lintel, each wing with two rails and a brace, the braces meet at the top
    door_left, door_top = width // 2 - 20, height - 46
    for y, shade in zip(range(door_top - 5, door_top - 1), (LIGHT, BASE, BASE, DARK)):
        draw.line((door_left - 4, y, door_left + 43, y), fill=STONE[shade])
    draw.rectangle((door_left - 1, door_top - 1, door_left + 40, height - 1), fill=OUTLINE)
    for wing_left in (door_left, door_left + 20):
        wing_right = wing_left + 19
        for x in range(wing_left, wing_right + 1):
            for y in range(door_top, height - 1):
                shade = DARKEST if (x - wing_left) % 5 == 4 else DARK
                pixels[x, y] = tone(WOOD, shade - (y < door_top + 2))
        for rail in (door_top + 3, height - 10):
            draw.rectangle((wing_left + 1, rail, wing_right - 1, rail + 2), fill=WOOD[BASE])
            draw.line((wing_left + 1, rail, wing_right - 1, rail), fill=WOOD[LIGHT])
            draw.line((wing_left + 1, rail + 3, wing_right - 1, rail + 3), fill=WOOD[DARKEST])
        low, high = (wing_left + 2, wing_right - 2) if wing_left == door_left else (wing_right - 2, wing_left + 2)
        draw.line((low, height - 10, high, door_top + 7), fill=WOOD[DARKEST], width=2)
        draw.line((low, height - 11, high, door_top + 6), fill=WOOD[BASE], width=2)
    for x in (width // 2 - 4, width // 2 + 2):
        draw.rectangle((x, 52, x + 1, 57), fill=STEEL[DARK])
        draw.line((x, 52, x, 56), fill=STEEL[LIGHT])

    # Crates stacked left of the doors, in front of the wall with their own outline
    crates = Image.new("RGBA", image.size)
    crates_draw = ImageDraw.Draw(crates)
    for left, top, right, bottom in ((13, 51, 24, 63), (10, 63, 25, height - 1), (25, 67, 37, height - 1)):
        crate(crates_draw, left + 1, top + 1, right - 1, bottom - 1)
        crates_draw.rectangle((left, top, right, bottom), outline=OUTLINE)
    image.alpha_composite(crates)

    # Barrels right of the doors, the lower two first so the third stands on them
    for x, rise in ((92, 13), (103, 13), (97, 25)):
        image.alpha_composite(miner.template_image(BARREL, BARREL_COLORS), (x, height - rise))
    return outline(image)


def contract_board():
    """Notice board between two posts that carry a small metal roof, light notes pinned to it."""
    image = Image.new("RGBA", (3 * SIZE, 3 * SIZE))
    draw = ImageDraw.Draw(image)
    pixels = image.load()
    width, height = image.size
    random_source = random.Random("ContractBoard")

    # Posts from under the roof to the ground, mirrored -> the outline covers the light outer column of both and they match
    for left, shades in ((4, (LIGHT, BASE, DARK, DARKEST)), (width - 8, (DARKEST, DARK, BASE, LIGHT))):
        for x, shade in zip(range(left, left + 4), shades):
            draw.line((x, gable_row(x, width, 3) + 3, x, height - 1), fill=WOOD[shade])

    # Gable of horizontal boards between the posts, the framed cork board under it reaches from the miner's waist above his helmet
    for x in range(8, width - 8):
        for y in range(gable_row(x, width, 3) + 3, 12):
            pixels[x, y] = WOOD[DARKEST if y % 3 == 0 else DARK]
    draw.rectangle((8, 12, width - 9, 34), fill=WOOD[BASE])
    draw.line((8, 12, width - 9, 12), fill=WOOD[LIGHT])
    draw.line((8, 34, width - 9, 34), fill=WOOD[DARK])
    draw.rectangle((10, 14, width - 11, 32), fill=CORK[BASE])
    draw.line((10, 14, width - 11, 14), fill=CORK[DARKEST])
    for _ in range(40):
        x, y = random_source.randint(10, width - 11), random_source.randint(15, 32)
        pixels[x, y] = CORK[random_source.choice((DARK, LIGHT))]

    # Notes with lines of text that cannot be read, a drop shadow on the cork and a pin at the top
    for left, top, right, bottom, pin in (
        (12, 16, 18, 24, BRASS[LIGHT]),
        (20, 15, 25, 22, STEEL[LIGHT]),
        (28, 17, 35, 26, PAINT[LIGHT]),
        (20, 24, 26, 30, STEEL[LIGHT]),
    ):
        draw.rectangle((left + 1, top + 1, right + 1, bottom + 1), fill=CORK[DARKEST])
        draw.rectangle((left, top, right, bottom), fill=PAPER[BASE])
        for y in range(top + 3, bottom - 1, 2):
            draw.line((left + 1, y, right - random_source.randint(1, 3), y), fill=PAPER[DARKEST])
        pixels[(left + right) // 2, top + 1] = pin

    # Edge of the roof, 3 px thick
    for x in range(1, width - 1):
        top = gable_row(x, width, 3)
        for depth, shade in enumerate((LIGHT, BASE, DARKEST)):
            pixels[x, top + depth] = METAL[shade]
    return outline(image)


def shelf_goods(random_source, width, height):
    """Two shelves of small goods in muted colors, the inside of the shop seen through a pane."""
    image = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(image)
    for shelf in (7, 14):
        x = 1
        while x < width - 2:
            right = min(x + random_source.randint(1, 3), width - 2)
            item_top = shelf - random_source.randint(2, 4)
            ramp = random_source.choice((PAINT, BRASS, STEEL, PAPER, TILES, WOOD))
            draw.rectangle((x, item_top, right, shelf - 1), fill=ramp[BASE])
            draw.line((x, item_top, right, item_top), fill=ramp[LIGHT])
            x = right + 2
        draw.line((0, shelf, width - 1, shelf), fill=WOOD[BASE])
        draw.line((0, shelf + 1, width - 1, shelf + 1), fill=WOOD[DARKEST])
    return image


def shop():
    """Plastered house under a tiled roof, a shop window with shelves of goods under an awning and a door."""
    image = Image.new("RGBA", (6 * SIZE, 4 * SIZE))
    draw = ImageDraw.Draw(image)
    pixels = image.load()
    width, height = image.size
    random_source = random.Random("Shop")
    ridge, eaves = 6, 21

    # Brick chimney behind the roof, its stone cap reaches the top
    for y in range(3, 15):
        course, inside = divmod(y - 3, 3)
        for x in range(72, 80):
            joint = inside == 2 or (x + 2 * course) % 4 == 0
            pixels[x, y] = TILES[DARKEST if joint else DARK]
    draw.line((71, 1, 80, 1), fill=STONE[LIGHT])
    draw.line((71, 2, 80, 2), fill=STONE[DARK])

    # Clay tiles in rows of 4 px with staggered joints, the ends of the roof lean in a pixel every 2 rows
    for y in range(ridge, eaves + 1):
        course, inside = divmod(y - ridge, 4)
        inset = (eaves - y) // 2
        for x in range(1 + inset, width - 1 - inset):
            joint = inside > 0 and (x + 3 * course) % 6 == 0
            pixels[x, y] = TILES[DARK if joint else (LIGHT, BASE, BASE, DARK)[inside]]

    # Plaster with a few specks, 2 rows under the eaves in their shadow
    for x in range(4, width - 4):
        for y in range(eaves + 1, height):
            shade = random_source.choices((BASE, LIGHT, DARK), (90, 5, 5))[0]
            pixels[x, y] = tone(PLASTER, shade - max(0, eaves + 3 - y))
    # Corner stones of the masonry, long and short in turn, from the plinth up
    for index, top in enumerate(range(height - 12, eaves + 2, -5)):
        length = 6 if index % 2 == 0 else 3
        for left, right in ((4, 4 + length), (width - 5 - length, width - 5)):
            draw.rectangle((left, top, right, top + 3), fill=STONE[LIGHT])
            draw.line((left, top + 4, right, top + 4), fill=STONE[DARK])
    # Stone plinth in two courses
    for y in range(height - 7, height):
        course = (y - (height - 7)) // 4
        for x in range(4, width - 4):
            joint = y == height - 4 or (x + 4 * course) % 8 == 0
            pixels[x, y] = STONE[LIGHT if y == height - 7 else (DARK if joint else BASE)]

    # Shop window in a painted frame, shelves of goods behind both panes and a stone sill under it
    draw.rectangle((11, 30, 48, 54), fill=OUTLINE)
    draw.rectangle((12, 31, 47, 53), fill=PAINT[BASE])
    draw.line((12, 31, 47, 31), fill=PAINT[LIGHT])
    draw.line((12, 53, 47, 53), fill=PAINT[DARK])
    for left in (14, 31):
        pane(image, left, 33, left + 14, 51, [(shelf_goods(random_source, 15, 19), (left, 33))])
    draw.line((29, 33, 29, 51), fill=PAINT[LIGHT])
    draw.line((30, 33, 30, 51), fill=PAINT[DARK])
    draw.line((9, 55, 50, 55), fill=STONE[LIGHTEST])
    draw.line((9, 56, 50, 56), fill=STONE[DARK])

    # Door with a small window and a panel, a stone step in front of it
    draw.rectangle((60, 29, 75, height - 1), fill=OUTLINE)
    draw.rectangle((61, 30, 74, height - 2), fill=PAINT[BASE])
    draw.line((61, 30, 74, 30), fill=PAINT[LIGHT])
    draw.rectangle((63, 32, 72, 41), fill=OUTLINE)
    pane(image, 64, 33, 71, 40)
    draw.rectangle((63, 45, 72, 58), outline=PAINT[DARK])
    draw.line((64, 46, 71, 46), fill=PAINT[DARKEST])
    draw.rectangle((72, 48, 73, 49), fill=BRASS[LIGHT])
    draw.line((58, height - 3, 77, height - 3), fill=STONE[LIGHTEST])
    draw.line((58, height - 2, 77, height - 2), fill=STONE[BASE])

    # Striped awning over the window, scalloped at the bottom, in front of the wall with its own outline
    awning = Image.new("RGBA", image.size)
    awning_pixels = awning.load()
    for x in range(9, 51):
        stripe, inside = divmod(x - 9, 4)
        ramp = PAINT if stripe % 2 == 0 else PAPER
        for y in range(23, 30 if inside in (1, 2) else 29):
            awning_pixels[x, y] = ramp[LIGHT if y == 24 else (DARK if y >= 27 else BASE)]
    image.alpha_composite(outline(awning))
    return outline(image)


def spoil(random_source, width, height):
    """Soil clods and rubble stones over the whole frame as (ramp, shade), every stage of the heap cuts its shape out of it."""
    tones = [[(SOIL, random_source.choices((BASE, DARK, LIGHT), (86, 10, 4))[0]) for _ in range(width)] for _ in range(height)]
    # Small round clods lit from above, a light top edge and a shadow under them
    for _ in range(width * height // 14):
        center_x, center_y = random_source.uniform(0, width), random_source.uniform(0, height)
        radius_x, radius_y = random_source.uniform(0.9, 1.6), random_source.uniform(0.7, 1.1)
        cells = {
            (x, y)
            for y in range(max(0, int(center_y) - 2), min(height, int(center_y) + 3))
            for x in range(max(0, int(center_x) - 2), min(width, int(center_x) + 3))
            if ((x + 0.5 - center_x) / radius_x) ** 2 + ((y + 0.5 - center_y) / radius_y) ** 2 < 1
        }
        for x, y in cells:
            tones[y][x] = (SOIL, BASE if (x, y - 1) in cells else LIGHT)
        for x, y in cells:
            if (x, y + 1) not in cells and y + 1 < height:
                tones[y + 1][x] = (SOIL, DARK)
    # Rubble stones apart from each other, the large ones rolled down to the foot
    placed = []
    for _ in range(width * height // 25):
        y = random_source.randrange(height - 4)
        large = y > height - 12 and random_source.random() < 0.6
        shape = random_source.choice(LARGE_STONES if large else SMALL_STONES)
        x = random_source.randrange(width - len(shape[0]))
        if any(abs(x - other_x) < 5 and abs(y - other_y) < 4 for other_x, other_y in placed):
            continue
        placed.append((x, y))
        shift = random_source.choice((-1, 0, 0, 1))
        for offset_y, row in enumerate(shape):
            for offset_x, mark in enumerate(row):
                if mark != ".":
                    tones[y + offset_y][x + offset_x] = (RUBBLE, STONE_TONES[mark] + shift)
        # The stone casts a shadow on the soil under it
        for offset_x, mark in enumerate(shape[-1]):
            if mark != ".":
                tones[y + len(shape)][x + offset_x] = (SOIL, DARKEST)
    return tones


def dump(center, peak, width):
    """Height of one dump of spoil in every column: a rounded top and a slope that flattens towards the foot."""
    reach = peak / HEAP_SLOPE * HEAP_FOOT
    heights = []
    for x in range(width):
        distance = min(1, abs(x - center) / reach)
        # The hyperbola rounds the top, the power flattens the foot
        rounded = (math.hypot(distance, 0.15) - 0.15) / (math.hypot(1, 0.15) - 0.15)
        heights.append(peak * (1 - rounded) ** 1.3)
    return heights


def pour(heights, dumps, factor):
    """Heights after the dumps, each one scaled by the factor, the heap below stays where a dump is lower."""
    width = len(heights)
    for center, size in dumps:
        # A dump stays inside the frame -> its foot ends at the nearer edge at most
        cap = min(center, width - 1 - center) * HEAP_SLOPE / HEAP_FOOT
        heights = [max(old, new) for old, new in zip(heights, dump(center, min(cap, factor * size), width))]
    return heights


def heap_stages(random_source, width):
    """Heights of the heap at every stage, a stage keeps the heap before it and adds dumps up to its share of the area."""
    center = (width - 1) / 2
    full = sum(dump(center, HEAP_PEAK, width))
    stages = [[0.0] * width]
    for stage in range(1, HEAP_STAGES + 1):
        # Dumps near the top at random -> the top stays uneven
        dumps = [(center + random_source.uniform(-1, 1) * 14, random_source.uniform(0.7, 1.0)) for _ in range(3)]
        # Bisection for the factor that gives the stage its area, the same for every stage
        low, high = 0.0, 2.0 * HEAP_PEAK
        for _ in range(30):
            middle = (low + high) / 2
            if sum(pour(stages[-1], dumps, middle)) < full * stage / HEAP_STAGES:
                low = middle
            else:
                high = middle
        stages.append(pour(stages[-1], dumps, high))
    return stages


def heap_frame(heights, tones, bumps):
    """One stage of the heap cut out of the spoil, the side facing the light lit like the buildings."""
    height = len(tones)
    image = Image.new("RGBA", (len(heights), height))
    pixels = image.load()
    columns = [max(0, round(column + bump * min(1, column / 4))) for column, bump in zip(heights, bumps)]
    for x, column in enumerate(columns):
        # The light comes from the upper left: a surface rising to the right is lit, a falling one in shade, dithered between
        rise = columns[min(len(columns) - 1, x + 2)] - columns[max(0, x - 2)]
        for y in range(height - column, height):
            ramp, shade = tones[y][x]
            checker = (x + y) % 2
            if rise > 2 or (rise > 0 and checker):
                shade += 1
            elif rise < -2 or (rise < 0 and checker):
                shade -= 1
            # The surface right under the outline catches the light on the lit side
            if y == height - column + 1 and rise > 0:
                shade += 1
            pixels[x, y] = tone(ramp, shade)
    return outline(image)


def spoil_heap():
    """Frames of the spoil heap from the empty one to the biggest, 8 blocks wide and 3 high."""
    width, height = 8 * SIZE, 3 * SIZE
    random_source = random.Random("SpoilHeap")
    tones = spoil(random_source, width, height)
    # A random walk across the columns makes the slopes a little uneven, the same in every stage
    bumps = []
    level = 0.0
    for _ in range(width):
        level = max(-1.0, min(1.0, level + random_source.uniform(-0.5, 0.5)))
        bumps.append(level)
    # Seed of the dumps the team picked, another one pours another shape
    return [heap_frame(heights, tones, bumps) for heights in heap_stages(random.Random("A"), width)]


def build():
    """Renders every sheet, returns {file name: frames}."""
    buildings = {"Warehouse": warehouse(), "ContractBoard": contract_board(), "Shop": shop()}
    return {name: [building, highlight(building)] for name, building in buildings.items()} | {"SpoilHeap": spoil_heap()}


def save(sheets):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, frames in sheets.items():
        sprites.save_sprite(sprites.sheet(frames), SPRITES / f"{name}.png")


def preview(sheets, rocks):
    """Buildings and heap stages on the sky, then the camera view at the buildings, all at the game's 3x scale."""
    scale = 3
    label_width = 150
    font = ImageFont.load_default(14)
    background = sprites.PREVIEW_BACKGROUND
    sky = palette.hex_to_rgb(palette.SKY) + (255,)
    foundation_tiles = blocks.build_foundation()
    grass_tiles = blocks.build_grass()

    def on_foundation(*layers):
        """Layers over each other on a row of foundation with a block of sky around them."""
        image = Image.new("RGBA", (layers[0].width + 2 * SIZE, layers[0].height + 2 * SIZE), sky)
        for x in range(image.width // SIZE):
            image.alpha_composite(foundation_tiles[x % blocks.VARIANTS], (x * SIZE, image.height - SIZE))
        for layer in layers:
            image.alpha_composite(layer, (SIZE, SIZE))
        return image.resize((image.width * scale, image.height * scale), Image.NEAREST)

    rows = [
        (name, [on_foundation(sheets[name][0]), on_foundation(*sheets[name])])
        for name in ("Warehouse", "ContractBoard", "Shop")
    ]
    # The empty stage shows nothing
    stages = [on_foundation(stage) for stage in sheets["SpoilHeap"][1:]]
    rows += [("SpoilHeap 1-4", stages[:4]), ("SpoilHeap 5-7", stages[4:])]
    catalog = Image.new(
        "RGB",
        (
            label_width + max(sum(image.width + 16 for image in images) for _, images in rows),
            16 + sum(images[0].height + 16 for _, images in rows),
        ),
        background
    )
    draw = ImageDraw.Draw(catalog)
    top = 16
    for name, images in rows:
        draw.text((16, top + images[0].height // 2 - 8), name, font=font, fill=sprites.PREVIEW_LABEL)
        left = label_width
        for image in images:
            catalog.paste(image, (left, top))
            left += image.width + 16
        top += images[0].height + 16

    # Camera view 40 x 22.5 blocks as in GDD chapter 6, the surface 11.25 blocks above the bottom edge.
    # The foundation at blocks 3 to 36, the biggest heap at 5 to 12, the buildings 1 block after it and 2 blocks apart.
    ground = 180
    layers = ["Soil"] * 8 + ["Sandstone"] * 4
    view = Image.new("RGBA", (40 * SIZE, ground + len(layers) * SIZE), sky)
    random_source = random.Random(5)
    for row, layer in enumerate(layers):
        for x in range(40):
            if 3 <= x < 37 and row < 3:
                tiles = foundation_tiles
            elif row == 0:
                tiles = grass_tiles
            else:
                tiles = rocks[layer][0]
            view.alpha_composite(tiles[random_source.randrange(blocks.VARIANTS)], (x * SIZE, ground + row * SIZE))
    heap = sheets["SpoilHeap"][-1]
    view.alpha_composite(heap, (5 * SIZE, ground - heap.height))
    for name, x in (("Warehouse", 14), ("ContractBoard", 24), ("Shop", 29)):
        building, ring = sheets[name]
        view.alpha_composite(building, (x * SIZE, ground - building.height))
        if name == "Warehouse":
            view.alpha_composite(ring, (x * SIZE, ground - building.height))
    # The miner stands in front of the warehouse, so its highlight is on, a miner cell starts a block left of his column
    pose = miner.POSES["Idle"][0]
    view.alpha_composite(miner.legs(pose), (18 * SIZE, ground - 3 * SIZE))
    view.alpha_composite(miner.body(pose, 1), (18 * SIZE, ground - 3 * SIZE))
    view = view.crop((0, 0, 40 * SIZE, 360))
    view = view.resize((view.width * scale, view.height * scale), Image.NEAREST).convert("RGB")

    result = Image.new("RGB", (max(catalog.width, view.width), catalog.height + view.height + 16), background)
    result.paste(catalog, (0, 0))
    result.paste(view, (0, catalog.height + 16))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "buildings.png")


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built, blocks.build())
