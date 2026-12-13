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
import functools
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
# They stay calm, the ores are the most saturated colors of the game and the miner stands out in front of the walls.
OUTLINE = miner.OUTLINE
HIGHLIGHT = blocks.EDGE_LIGHT + (255,)
INSIDE = (48, 38, 36, 255)
STONE = "A79F90"
CHIMNEY = "9E978B"
ROOF = "645145"
BOARDS = "B0906C"
LOGS = "AC865C"
BEAMS = "6A4A36"
TRIM = "8A6446"
GATE = "87613F"
OAK = "5E3E2C"
IRON = "4C5054"
STEEL = "B9BEC6"
LINEN = "C9B58C"
HANDLE = "D2A873"
GLASS = "46606C"
PAINT = "557A58"
CHESTNUT_ROOF = "8A5A3C"
CHESTNUT = "70462F"
CHESTNUT_BOARDS = "BE9A70"
NOTE = "E8E1CF"
# The screens of the game have the paper of the notes
PAPER = palette.ramp(NOTE, 0.5)

# Templates, digits are tones of one color from the darkest, the other letters are named where the template is drawn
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
SACK = (
    "...OOO...",
    "..O434O..",
    "...ObO...",
    "..O432O..",
    ".O43322O.",
    "O4333221O",
    "O4332221O",
    "O3332221O",
    "O3322211O",
    ".OOOOOOO.",
)
LANTERN = (
    "..O..",
    ".OmO.",
    "OmmmO",
    "OyfyO",
    "OywyO",
    "OyfyO",
    "OmmmO",
    ".OOO.",
)
# A pickaxe instead of a name, the buildings have no text
SIGN = (
    "OOOOOOOOOOO",
    "O333333333O",
    "O22iiiii22O",
    "O2iiiiiii2O",
    "Oii22w22iiO",
    "O2222w2222O",
    "O2222w2222O",
    "O2222s2222O",
    "O111111111O",
    "OOOOOOOOOOO",
)
# Goods of the shop: width, height and color
SHELF_GOODS = ((4, 4, PAINT), (3, 5, "9A9DA0"), (5, 3, "A8895A"), (3, 4, "8F5B48"), (4, 5, "B9AE98"), (3, 3, PAINT))
# Goods on the counter: offset from its left end, width, height and color
COUNTER_GOODS = ((2, 6, 4, "A8895A"), (10, 4, 3, "9A9DA0"), (16, 5, 4, PAINT))
# Notes on the contract board: left, top, right and bottom
NOTES = ((11, 17, 18, 26), (20, 16, 25, 24), (28, 18, 35, 27), (20, 26, 26, 33))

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


@functools.lru_cache(None)
def tint(color, step, contrast=0.8):
    """Shade of a color between the tones of a ramp, close tones keep the walls calm."""
    return palette.shade(color, step, contrast)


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


def box(image, left, top, right, bottom, color):
    ImageDraw.Draw(image).rectangle((left, top, right, bottom), fill=color)


def layer(image):
    """Empty layer for a part that stands in front of the image."""
    return Image.new("RGBA", image.size)


def lay(image, part):
    """Lays a layer over the image with an outline of its own."""
    image.alpha_composite(outline(part))


def template(rows, color, letters, steps=(-2, -1, 0, 1, 2)):
    """Image of a template, its digits are the steps of the color."""
    tones = {str(digit): tint(color, step) for digit, step in enumerate(steps)}
    return miner.template_image(rows, {"O": OUTLINE} | tones | letters)


def gable(first, last, slope):
    """Top row of a gable roof for a column, the ridge is at row 1 and the roof drops a row every slope columns."""
    return lambda x: 1 + int(abs(x - (first + last) / 2) // slope)


def under(roof):
    """Tells if a pixel of a gable wall is under the edge of its roof."""
    return lambda x, y: y > roof(x) + 5


def arch_top(x, left, right, top, rise):
    """Top row of an arched opening at column x, the sides of the arch are lower than its middle by the rise."""
    return top + round(rise * (1 - max(0, 1 - ((x - (left + right) / 2) / ((right - left + 1) / 2)) ** 2) ** 0.5))


def darken(image, left, top, right, bottom):
    """Shade of the eaves over a wall."""
    for x in range(left, right + 1):
        for y in range(top, bottom + 1):
            red, green, blue, alpha = image.getpixel((x, y))
            if alpha:
                image.putpixel((x, y), (int(red * 0.8), int(green * 0.8 * 0.98), int(blue * 0.8), alpha))


def masonry(image, left, top, right, bottom, random_source):
    """Wall of uneven stones with worn corners, the joints are only a little darker than the stones."""
    box(image, left, top, right, bottom, tint(STONE, -0.95))
    low = bottom
    while low >= top:
        height = random_source.choice((6, 7, 8, 9))
        x = left - random_source.randint(0, 8)
        while x <= right:
            width = random_source.randint(8, 15)
            step = random_source.choice((-0.35, -0.15, 0, 0, 0, 0.25))
            # Some stones are lower than their course
            first = low - height + 2 + (random_source.random() < 0.25)
            for stone_y in range(first, low + 1):
                for stone_x in range(x + 1, x + width):
                    corner = stone_x in (x + 1, x + width - 1) and stone_y in (first, low)
                    if not corner and left <= stone_x <= right and top <= stone_y <= bottom:
                        lit = stone_y == first or (stone_x == x + 1 and stone_y < first + 3)
                        image.putpixel((stone_x, stone_y), tint(STONE, step + (0.4 if lit else 0)))
            x += width
        low -= height


def arch(image, left, right, top, rise, bottom):
    """Ring of lighter stone 4 px thick around an arched gate, a dark joint parts it from the wall."""
    for x in range(left - 5, right + 6):
        for y in range(top - 5, bottom + 1):
            # Steps to the opening, a step more across the corner makes the ring round
            distance = min((
                max(abs(step_x), abs(step_y)) + (min(abs(step_x), abs(step_y)) > 2)
                for step_x in range(-6, 7)
                for step_y in range(-1, 7)
                if left <= x + step_x <= right and y + step_y >= arch_top(x + step_x, left, right, top, rise)
            ), default=6)
            if distance == 5:
                image.putpixel((x, y), tint(STONE, -1.3))
            elif 0 < distance < 5:
                joint = (y - top) % 9 == 8 if y > top + rise else (x - left) % 9 == 4
                image.putpixel((x, y), tint(STONE, -0.3 if joint else 0.9))


def boards(image, left, top, right, bottom, random_source, color=BOARDS, width=8, inside=None):
    """Wall of upright boards in close tones, inside(x, y) cuts it to a shape."""
    for start in range(left, right + 1, width):
        step = random_source.choice((-0.2, 0, 0, 0.2))
        for x in range(start, min(start + width, right + 1)):
            for y in range(top, bottom + 1):
                if inside is None or inside(x, y):
                    image.putpixel((x, y), tint(color, -0.95 if x - start == width - 1 else step))


def logs(image, left, top, right, bottom):
    """Log wall, a log is 7 px high, the cut ends of the side walls are stacked at both corners."""
    for log_bottom in range(bottom, top - 1, -7):
        log_top = log_bottom - 6
        for row, step in enumerate((0.55, 0.2, 0, 0, -0.35, -0.7, -1.5)):
            if log_top + row >= top:
                box(image, left, log_top + row, right, log_top + row, tint(LOGS, step))
        if log_top < top:
            continue
        for end in (left, right - 5):
            box(image, end, log_top, end + 5, log_bottom - 1, tint(LOGS, 1.2))
            box(image, end + 2, log_top + 2, end + 3, log_bottom - 3, tint(LOGS, -0.2))
            box(image, end, log_bottom, end + 5, log_bottom, tint(LOGS, -1.8))
            for x in (end, end + 5):
                for y in (log_top, log_bottom - 1):
                    image.putpixel((x, y), tint(LOGS, -1.1))


def beam(image, left, top, right, bottom, color, inside=None):
    """Squared timber, upright or lying, light at its upper or left edge and dark at the opposite one."""
    lying = right - left >= bottom - top
    for x in range(left, right + 1):
        for y in range(top, bottom + 1):
            if inside is None or inside(x, y):
                first, last = (y == top, y == bottom) if lying else (x == left, x == right)
                image.putpixel((x, y), tint(color, 0.8 if first else (-1.1 if last else 0)))


def shingles(image, rows, color, random_source):
    """Roof seen from its long side in courses of 6 px, rows is {y: (left, right)} from the ridge down."""
    top = min(rows)
    courses = {}
    for y, (left, right) in rows.items():
        course, row = divmod(y - top, 6)
        if course not in courses:
            courses[course] = []
            x = -random_source.randint(0, 5)
            while x < image.width:
                courses[course].append((x, random_source.choice((-0.25, 0, 0, 0, 0.3))))
                x += random_source.randint(5, 8)
        for x in range(left, right + 1):
            start, step = [shingle for shingle in courses[course] if shingle[0] <= x][-1]
            if row == 0 and course > 0:
                # Shade of the course above
                step = -1.5
            elif row == 5:
                step += 0.6
            elif x == start:
                step = -0.8
            image.putpixel((x, y), tint(color, step))


def verge(image, roof, first, last):
    """Edge of a gable roof from the front, 4 px of shingles over a board."""
    for x in range(first, last + 1):
        for depth, step in enumerate((0.9, 0, 0, -1.5)):
            image.putpixel((x, roof(x) + depth), tint(ROOF, step))
        for depth, step in enumerate((0.5, 0, -1.2)):
            image.putpixel((x, roof(x) + 4 + depth), tint(TRIM, step))


def doors(image, left, top, right, bottom, color, rise=0, wings=1, board=6):
    """Doors of boards as wide as board, two iron straps on a wing, arched when they have a rise."""
    for x in range(left - 1, right + 2):
        box(image, x, arch_top(min(right, max(left, x)), left, right, top, rise) - 1, x, bottom, OUTLINE)
    span = (right - left + 1) // wings
    for x in range(left, right + 1):
        edge = arch_top(x, left, right, top, rise)
        across = (x - left) % span
        step = -0.9 if across % board == board - 1 and across != span - 1 else 0
        box(image, x, edge, x, bottom, tint(color, step))
        box(image, x, edge, x, edge + 1, tint(color, step - 1))
        if wings == 2 and x == left + span:
            box(image, x, edge, x, bottom, OUTLINE)
    length = round(span * 0.7)
    for hinge in (left, right - length + 1)[:wings]:
        for y in (top + max(rise, 4) + 3, bottom - 8):
            box(image, hinge, y, hinge + length - 1, y, tint(IRON, 1))
            box(image, hinge, y + 1, hinge + length - 1, y + 1, tint(IRON, -0.5))


def crate(image, left, top, right, bottom):
    """Crate with a rim and a brace across it."""
    box(image, left, top, right, bottom, OUTLINE)
    box(image, left + 1, top + 1, right - 1, bottom - 1, tint(LOGS, -0.5))
    box(image, left + 3, top + 3, right - 3, bottom - 3, tint(LOGS, 0.5))
    ImageDraw.Draw(image).line((left + 3, bottom - 3, right - 3, top + 3), fill=tint(LOGS, -0.5), width=2)
    box(image, left + 1, top + 1, right - 1, top + 1, tint(LOGS, 0.9))


def warehouse():
    """Stone storehouse under a high shingle roof, an arched gate, a dormer with a loft, a crate and barrels at the wall."""
    image = Image.new("RGBA", (8 * SIZE, 5 * SIZE))
    # Seed of the stones and shingles the team picked, another one lays them differently
    random_source = random.Random("Hip")
    masonry(image, 6, 33, 121, 79, random_source)
    darken(image, 6, 35, 121, 38)
    # Both ends of the roof lean in towards the ridge
    shingles(image, {y: (1 + round((35 - y) * 0.8), 126 - round((35 - y) * 0.8)) for y in range(5, 36)}, ROOF, random_source)

    # Dormer in front of the roof: a sack hangs in its open loft on the rope of a hoist, goods go up there as into real storehouses
    dormer = layer(image)
    roof = gable(45, 82, 1.5)
    boards(dormer, 50, 4, 77, 35, random_source, inside=under(roof))
    beam(dormer, 50, 33, 77, 35, BEAMS)
    box(dormer, 56, 18, 71, 31, OUTLINE)
    box(dormer, 57, 19, 70, 31, INSIDE)
    dormer.alpha_composite(template(SACK, LINEN, {"b": tint(OAK, 0)}), (60, 22))
    beam(dormer, 54, 32, 73, 33, TRIM)
    beam(dormer, 61, 13, 66, 16, TRIM)
    box(dormer, 63, 17, 63, 22, tint(LINEN, 0))
    verge(dormer, roof, 46, 81)
    lay(image, dormer)

    # Gate with a handle on each wing
    arch(image, 46, 81, 44, 11, 79)
    doors(image, 46, 44, 81, 78, GATE, 11, 2)
    for x in (59, 67):
        box(image, x, 63, x + 1, 66, tint(IRON, 1.8))
        box(image, x, 67, x + 1, 67, tint(IRON, 0))

    crate(image, 15, 63, 31, 79)
    for x in (94, 105):
        hoops = {"m": tint(IRON, -0.3), "M": tint(IRON, 0.9)}
        image.alpha_composite(template(BARREL, LOGS, hoops, (-1.6, -0.9, 0, 0, 0.6)), (x, 67))
    return outline(image)


def contract_board():
    """Notice board of chestnut wood between two posts under a small shingle roof, light notes nailed to it."""
    image = Image.new("RGBA", (3 * SIZE, 3 * SIZE))
    # Seed of the boards and shingles the team picked
    random_source = random.Random("Board")
    for left in (5, 39):
        beam(image, left, 8, left + 3, 47, CHESTNUT)
    # The board reaches from the miner's waist above his helmet
    boards(image, 9, 14, 38, 34, random_source, CHESTNUT_BOARDS, 10)
    beam(image, 7, 12, 40, 14, CHESTNUT)
    beam(image, 7, 33, 40, 35, CHESTNUT)

    # Notes with lines of text that cannot be read, a drop shadow on the boards and a nail at the top
    for index, (left, top, right, bottom) in enumerate(NOTES):
        box(image, left + 1, top + 1, right + 1, bottom + 1, tint(OAK, -2))
        box(image, left, top, right, bottom, tint(NOTE, 0 if index % 2 else -0.4, 0.5))
        for y in range(top + 3, bottom - 1, 2):
            box(image, left + 1, y, right - random_source.randint(1, 3), y, tint(NOTE, -2.2, 0.6))
        image.putpixel(((left + right) // 2, top + 1), tint(IRON, 0))
    # The corner of one note is torn off
    image.putpixel((35, 27), tint(OAK, -1))

    shingles(image, {y: (1 + (11 - y) // 2, 46 - (11 - y) // 2) for y in range(1, 12)}, CHESTNUT_ROOF, random_source)
    return outline(image)


def counter(image, left, top, right, bottom):
    """Open counter with goods and a lantern, its shutter is propped up as a small roof."""
    box(image, left - 1, top - 1, right + 1, bottom, OUTLINE)
    box(image, left, top, right, bottom, INSIDE)
    shelf = top + 7
    x = left + 2
    for width, height, color in SHELF_GOODS:
        box(image, x, shelf - height, x + width - 1, shelf - 1, tint(color, -0.5))
        box(image, x, shelf - height, x + width - 1, shelf - height, tint(color, 0.3))
        x += width + 1
    box(image, left, shelf, right, shelf, tint(TRIM, 0))
    glow = palette.ramp(palette.LAMP)
    light = {"m": tint(IRON, 1), "y": glow[DARK], "f": glow[BASE], "w": glow[LIGHTEST]}
    image.alpha_composite(template(LANTERN, IRON, light), (right - 6, bottom - len(LANTERN)))
    for offset, width, height, color in COUNTER_GOODS:
        box(image, left + offset, bottom - height, left + offset + width - 1, bottom - 1, tint(color, -0.4))
        box(image, left + offset, bottom - height, left + offset + width - 1, bottom - height, tint(color, 0.5))

    board = layer(image)
    beam(board, left - 3, bottom, right + 3, bottom + 3, TRIM)
    lay(image, board)
    shutter = layer(image)
    for row in range(6):
        # The shutter leans out, so it widens towards its lower edge
        for x in range(left - 2 - row // 2, right + 3 + row // 2):
            step = 0.8 if row == 0 else (-1.0 if row == 5 else (-0.6 if (x - left) % 8 == 7 else 0.1))
            shutter.putpixel((x, top - 4 + row), tint(TRIM, step))
    lay(image, shutter)


def shop():
    """Log cabin with a low gable and a stone chimney, an open counter, a sign with a pickaxe and a green door."""
    image = Image.new("RGBA", (6 * SIZE, 4 * SIZE))
    # Seed of the gable boards the team picked
    random_source = random.Random("Shop")

    # Chimney of squared stones behind the roof, its cap is a pixel wider
    for y in range(4, 25):
        course, inside = divmod(y - 4, 4)
        for x in range(72, 82):
            joint = inside == 3 or (x - 72 + 2 * (course % 2)) % 5 == 4
            image.putpixel((x, y), tint(CHIMNEY, -1.6 if joint else (0.5 if inside == 0 else (-0.5 if x > 79 else 0))))
    box(image, 71, 2, 82, 2, tint(CHIMNEY, 1.5))
    box(image, 71, 3, 82, 3, tint(CHIMNEY, -0.5))

    # Gable of boards over the log wall that stands right on the ground
    roof = gable(0, 95, 2)
    boards(image, 6, 5, 89, 28, random_source, inside=under(roof))
    logs(image, 4, 28, 91, 63)
    darken(image, 4, 28, 91, 31)

    # Small window with a cross of bars
    box(image, 42, 11, 53, 22, OUTLINE)
    box(image, 43, 12, 52, 21, tint(TRIM, 0.3))
    box(image, 44, 13, 51, 20, tint(GLASS, 0))
    box(image, 47, 13, 48, 20, tint(TRIM, 0))
    box(image, 44, 16, 51, 16, tint(TRIM, 0))

    doors(image, 70, 34, 83, 62, PAINT, board=5)
    box(image, 72, 48, 73, 50, tint(IRON, 2))
    counter(image, 14, 39, 46, 52)

    # Sign on two chains under an iron arm
    box(image, 52, 33, 64, 34, OUTLINE)
    box(image, 52, 33, 64, 33, tint(IRON, 0.5))
    for x in (55, 61):
        box(image, x, 35, x, 36, OUTLINE)
    pickaxe = {"i": tint(STEEL, 0), "w": tint(HANDLE, 0.5), "s": tint(HANDLE, -0.8)}
    image.alpha_composite(template(SIGN, OAK, pickaxe), (53, 37))

    beam(image, 5, 26, 90, 28, BEAMS, under(roof))
    verge(image, roof, 1, 94)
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
