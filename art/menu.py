"""
Background of the main menu in Meine Mine: the timbered entrance of an adit in a hillside at dusk (game.md 10).

Run from the repo root: python art/menu.py
The menu tells nothing of the game, the stars, the forest and the adit give it the mood of nature and mining.
The whole menu has pixels of 2 x 2 in the view, the background as well as the buttons, so their pixels are the same size.
The title in VT323 is on a board resting on the cap beam, the buttons stand in the adit right under it.
Two torches on the walls right inside the adit light the tunnel, it darkens in steps all the way to its middle.
A path of trodden earth leads out of the adit, the dusk lights it and the light of the torches falls on its first rows.
The preview goes to art/previews/menu/d_v13.png at 2x of the view, it is the base of later attempts, d_v18 and on.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

import background
import blocks
import icons
import key_image
import lighting_preview
import miner
import palette
import screens
import sprites
import ui
from palette import BASE, DARK, DARKEST, LIGHT

SIZE = sprites.SIZE
VIEW = background.VIEW
MENU_SCALE = 2
ART = (VIEW[0] // MENU_SCALE, VIEW[1] // MENU_SCALE)
PREVIEW = sprites.PREVIEWS / "menu" / "d_v13.png"

TITLE = "Meine Mine"
# In pixels of the menu, the view has them twice as large, both are multiples of the 12.5 of VT323
TITLE_SIZE = 25
TITLE_FONT = ImageFont.truetype(str(icons.FONT), TITLE_SIZE * MENU_SCALE)
LABEL_FONT = ImageFont.truetype(str(icons.FONT), 12.5 * MENU_SCALE)
TITLE_INK = palette.hex_to_rgb(ui.BUTTON_INKS["Normal"]) + (255,)
# The outline is one pixel of the letters, so the title reads on any background
TITLE_OUTLINE = round(TITLE_SIZE * MENU_SCALE / 12.5)
BUTTONS = ("Nová hra", "Nastavenia", "Koniec")
# The label fills the button, 8 px of the menu on each side of the longest one
BUTTON_WIDTH = max(round(screens.FONT.getlength(label)) for label in BUTTONS) + 2 * 8
BUTTONS_STEP = screens.PAUSE_BUTTONS_STEP
BUTTONS_HEIGHT = (len(BUTTONS) - 1) * BUTTONS_STEP + ui.BUTTON_HEIGHT
TITLE_BOX = TITLE_FONT.getbbox(TITLE)
TITLE_HEIGHT = math.ceil((TITLE_BOX[3] - TITLE_BOX[1]) / MENU_SCALE)

# Sky over a hillside, the adit opens in its middle and its timber frame stands on the ground at the bottom
HILL_TOP = 80
GROUND = 172
OPENING = (106, 84)
OPENING_LEFT = (ART[0] - OPENING[0]) // 2
OPENING_RIGHT = OPENING_LEFT + OPENING[0]
OPENING_TOP = GROUND - OPENING[1]
BEAM = screens.BEAM
OVERHANG = screens.OVERHANG
# Colours outside the GDD palette are picked for the menu here (assets.md 2).
# Bands of the sky from the top, the last one at the horizon behind the hill: height and colour.
DUSK_SKY = ((10, "1C2140"), (8, "28294F"), (7, "3B315D"), (6, "573A63"), (5, "7A4562"), (5, "A0525C"), (60, "C76A55"))
STARS = ((20, 6), (58, 14), (96, 4), (131, 19), (176, 9), (214, 3), (247, 16), (284, 7), (306, 21), (8, 20), (73, 23))
# Dusk dims the world to a cool blue and the forest to a dark shape, the torches light the adit warm
DUSK = (0.5, (0.7, 0.75, 1.0))
NEAR = (0.22, 0.22, 0.34)
WARM = lighting_preview.tint_of(palette.LAMP, lighting_preview.WARM_TINT)
DARKNESS = palette.hex_to_rgb(palette.DARKNESS)

# Walls, ceiling and floor of the tunnel meet in the middle of the opening.
# A pixel across is worth less depth than a pixel down, the tunnel has the shape of the opening.
VANISHING = ((OPENING_LEFT + OPENING_RIGHT) / 2, OPENING_TOP + OPENING[1] / 2)
ACROSS = OPENING[0] / OPENING[1]
# The torches hang on the walls right inside the entrance, so their light stays in the adit and the hill keeps the dusk
TORCHES = ((OPENING_LEFT + 5, OPENING_TOP + 30), (OPENING_RIGHT - 5, OPENING_TOP + 30))
TORCH_LEVEL = 0.85
TORCH_REACH = 70
# Light of the torches at the entrance of the tunnel and on the inner edge of the posts, 3 px wide
TUNNEL_LEVEL = 0.62
EDGE_LEVEL = 0.9
INNER_EDGE = 3
PATH_LEVEL = 0.7
# The dusk gets this far onto the floor inside, the torch light this far onto the path outside
DUSK_INSIDE = 6
TORCHES_OUTSIDE = 8
# Light changes in these levels, a pixel between two of them takes one in a checker like the bands of the sky
LIGHT_LEVELS = 9


def steady(level, tint=DUSK[1]):
    """Light of the same level and tint on every pixel."""
    return lambda x, y: (level, tint)


def checker(share, x, y):
    """A share of light 0..1 in LIGHT_LEVELS levels, a pixel between two of them gets one in a checker."""
    step = 0.25 if (x + y) % 2 == 0 else 0.75
    return min(LIGHT_LEVELS - 1, math.floor(share * (LIGHT_LEVELS - 1) + step)) / (LIGHT_LEVELS - 1)


def toned(image, light_of):
    """Every pixel at its light level and tint, as key_image.lit tones a cell, a pixel without light sinks into the dark."""
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            if alpha == 0:
                continue
            level, tint = light_of(x, y)
            color = [channel * level * share for channel, share in zip((red, green, blue), tint)]
            if level < 0.9:
                mix = min(0.75, (1 - level) * 0.7)
                color = [value * (1 - mix) + dark * mix for value, dark in zip(color, DARKNESS)]
            pixels[x, y] = tuple(round(value) for value in color) + (alpha,)
    return image


def added(warm, warm_share, dusk, dusk_share):
    """Torch light and dusk add up on the dark of the palette, so the darkest pixel of the tunnel is the dark itself."""
    return tuple(
        min(255, round(dark + (torch - dark) * warm_share + (sky - dark) * dusk_share))
        for torch, sky, dark in zip(warm, dusk, DARKNESS)
    ) + (255,)


def multiplied(image, factors):
    """The layer darkened channel by channel, for a background far away in the dusk."""
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            pixels[x, y] = (round(red * factors[0]), round(green * factors[1]), round(blue * factors[2]), alpha)
    return image


def dusk_sky():
    """Bands of the sky at dusk with a checker of pixels between them, a few stars in the darkest ones."""
    image = Image.new("RGBA", ART)
    pixels = image.load()
    top = 0
    colors = [palette.hex_to_rgb(color) + (255,) for _, color in DUSK_SKY]
    for index, (height, _) in enumerate(DUSK_SKY):
        for y in range(top, min(top + height, ART[1])):
            for x in range(ART[0]):
                # The first row of a band mixes it with the band above
                above = index > 0 and y == top and (x + y) % 2 == 0
                pixels[x, y] = colors[index - 1] if above else colors[index]
        top += height
    for x, y in STARS:
        pixels[x, y] = (236, 232, 214, 255)
    return image


def hill():
    """Blocks of the hillside: a row of grass, soil under it."""
    variants = random.Random(3)
    image = Image.new("RGBA", (ART[0], (ART[1] - HILL_TOP) // SIZE * SIZE + SIZE))
    for row in range(image.height // SIZE):
        for column in range(ART[0] // SIZE):
            variant = variants.randrange(blocks.VARIANTS)
            tile = key_image.GRASS[variant] if row == 0 else key_image.ROCKS["Soil"][0][variant]
            image.alpha_composite(tile, (column * SIZE, row * SIZE))
    return image


def earth(width, height, random_source):
    """Trodden earth of the path and the floor, calm: soil with low contrast, short streaks along it and a few dark crumbs."""
    soil = palette.ramp(palette.SOIL, 0.5)
    image = Image.new("RGBA", (width, height), soil[BASE])
    pixels = image.load()
    for _ in range(width * height // 18):
        x, y = random_source.randrange(width), random_source.randrange(height)
        for along in range(random_source.randint(2, 5)):
            if x + along < width:
                pixels[x + along, y] = soil[random_source.choice((DARK, DARK, LIGHT))]
    for _ in range(width * height // 60):
        pixels[random_source.randrange(width), random_source.randrange(height)] = soil[DARKEST]
    return image


def portal():
    """Timber frame of the adit: two posts and a cap beam reaching past them, pegs in the joints as on the screen frame."""
    random_source = random.Random("Adit")
    width, height = OPENING[0] + 2 * (BEAM + OVERHANG), OPENING[1] + BEAM
    image = Image.new("RGBA", (width, height))
    for left in (OVERHANG, width - OVERHANG - BEAM):
        image.alpha_composite(screens.beam(BEAM, height - BEAM + 1, random_source), (left, BEAM - 1))
    image.alpha_composite(screens.beam(width, BEAM, random_source), (0, 0))
    for left in (OVERHANG, width - OVERHANG - BEAM):
        screens.peg(image, left + BEAM // 2 - 2, BEAM // 2 - 2)
    return image


def nearness(x, y):
    """1 at the nearer torch, 0 at its reach and beyond."""
    return max(max(0.0, 1 - math.hypot(x - torch_x, y - torch_y) / TORCH_REACH) for torch_x, torch_y in TORCHES)


def frame_light(x, y):
    """The frame faces the dusk, only the inner edge of a post sees a torch."""
    if OPENING_TOP <= y < GROUND and (OPENING_LEFT - INNER_EDGE <= x < OPENING_LEFT or OPENING_RIGHT <= x < OPENING_RIGHT + INNER_EDGE):
        level = checker(EDGE_LEVEL * nearness(x, y), x, y)
        if level > DUSK[0]:
            return level, WARM
    return DUSK


def depth(x, y):
    """How deep a pixel of the opening lies in the tunnel, 0 at the entrance, and if it is floor."""
    sides = min(x, OPENING[0] - 1 - x) / ACROSS
    ground = OPENING[1] - 1 - y
    return min(sides, y, ground), ground < min(sides, y)


def torch_share(x, y, position):
    """Share of the torch light at a pixel of the menu: it fades all the way to the middle, more so far from a torch."""
    return (1 - position / (OPENING[1] / 2)) ** 5 * (0.45 + 0.55 * nearness(x, y))


def tunnel():
    """
    The opening as a tunnel going in: walls and ceiling of the soil of the hill, floor of the earth of the path.
    The floor gets the dusk for a few px from the entrance, so its first row goes on as the path.
    """
    rock = Image.new("RGBA", OPENING)
    for x in range(0, OPENING[0], SIZE):
        for y in range(0, OPENING[1], SIZE):
            rock.alpha_composite(key_image.ROCKS["Soil"][0][(x // SIZE + y // SIZE) % blocks.VARIANTS], (x, y))
    floor = earth(*OPENING, random.Random("Floor"))
    rock_warm = toned(rock, steady(TUNNEL_LEVEL, WARM)).load()
    floor_warm = toned(floor.copy(), steady(TUNNEL_LEVEL, WARM)).load()
    floor_dusk = toned(floor, steady(PATH_LEVEL)).load()
    image = Image.new("RGBA", OPENING)
    pixels = image.load()
    for y in range(OPENING[1]):
        for x in range(OPENING[0]):
            position, is_floor = depth(x, y)
            spot = (OPENING_LEFT + x, OPENING_TOP + y)
            warm_share = checker(torch_share(*spot, position), *spot)
            if is_floor:
                dusk_share = checker(max(0.0, 1 - position / DUSK_INSIDE) ** 1.5, *spot)
                pixels[x, y] = added(floor_warm[x, y], warm_share, floor_dusk[x, y], dusk_share)
            else:
                pixels[x, y] = added(rock_warm[x, y], warm_share, DARKNESS, 0)
    return image


def along_tunnel(y, x_on_ground):
    """X at row y of the line from the vanishing point through a point on the ground."""
    vanishing_x, vanishing_y = VANISHING
    return vanishing_x + (x_on_ground - vanishing_x) * (y - vanishing_y) / (GROUND - vanishing_y)


def path(image):
    """
    Path under the adit only: the posts stand on it and it widens towards the viewer along the lines of the tunnel.
    The dusk lights it, the light of the torches falls from the adit on its first rows.
    """
    random_source = random.Random("Path")
    texture = earth(ART[0], ART[1] - GROUND, random_source)
    warm = toned(texture.copy(), steady(TUNNEL_LEVEL, WARM)).load()
    dusk = toned(texture, steady(PATH_LEVEL)).load()
    pixels = image.load()
    for row in range(ART[1] - GROUND):
        y = GROUND + row
        # The edge wanders a pixel, a trodden path has no straight sides
        left = round(along_tunnel(y, OPENING_LEFT - BEAM)) - random_source.randint(0, 1)
        right = round(along_tunnel(y, OPENING_RIGHT + BEAM)) + random_source.randint(0, 1)
        for x in range(left, right):
            # The light leaves the adit at the nearest pixel of its floor
            exit_x = min(max(x, OPENING_LEFT), OPENING_RIGHT - 1)
            reach = max(0.0, 1 - math.hypot(x - exit_x, y - GROUND + 1) / TORCHES_OUTSIDE)
            pixels[x, y] = added(warm[x, row], checker(torch_share(exit_x, GROUND - 1, 0) * reach, x, y), dusk[x, row], 1)


def scene():
    """The adit at dusk with the middle of the title and the top of the buttons, in pixels of the menu."""
    image = dusk_sky()
    forest = background.build()["Forest"][0].crop((200, 0, 200 + ART[0], 72))
    image.alpha_composite(multiplied(forest, NEAR), (0, HILL_TOP + 14 - 72))
    # The board with the title rests on the cap beam
    board = ui.panel(TITLE_BOX[2] // MENU_SCALE + 18, TITLE_HEIGHT + 12)
    for layer, position, light in (
        (hill(), (0, HILL_TOP), steady(DUSK[0])),
        (portal(), (OPENING_LEFT - BEAM - OVERHANG, OPENING_TOP - BEAM), frame_light),
        (board, ((ART[0] - board.width) // 2, OPENING_TOP - BEAM - board.height + 1), steady(DUSK[0])),
    ):
        placed = Image.new("RGBA", ART)
        placed.alpha_composite(layer, position)
        image.alpha_composite(toned(placed, light))
    image.paste(tunnel(), (OPENING_LEFT, OPENING_TOP))
    for center_x, center_y in TORCHES:
        torch = toned(key_image.SUPPLIES["Torch"][0].copy(), steady(TORCH_LEVEL, WARM))
        image.alpha_composite(torch, (center_x - SIZE // 2, center_y - SIZE // 2))
    path(image)
    return image, OPENING_TOP - BEAM - board.height // 2, OPENING_TOP + (OPENING[1] - BUTTONS_HEIGHT) // 2


def menu(art, title_middle, buttons_top):
    """
    The background at 2x with the title over the buttons in the middle, positions in pixels of the menu.
    Letters are drawn in pixels of the view and smoothed like TextMeshPro, buttons are their sprite at 2x.
    """
    image = art.resize(VIEW, Image.NEAREST)
    draw = ImageDraw.Draw(image)
    left = (VIEW[0] - TITLE_BOX[2]) // 2
    top = title_middle * MENU_SCALE - (TITLE_BOX[1] + TITLE_BOX[3]) // 2
    for x in (-TITLE_OUTLINE, 0, TITLE_OUTLINE):
        for y in (-TITLE_OUTLINE, 0, TITLE_OUTLINE):
            draw.text((left + x, top + y), TITLE, font=TITLE_FONT, fill=miner.OUTLINE)
    draw.text((left, top), TITLE, font=TITLE_FONT, fill=TITLE_INK)
    button = ui.button("Normal", BUTTON_WIDTH, ui.BUTTON_HEIGHT)
    button = button.resize((button.width * MENU_SCALE, button.height * MENU_SCALE), Image.NEAREST)
    for row, label in enumerate(BUTTONS):
        top = (buttons_top + row * BUTTONS_STEP) * MENU_SCALE
        image.alpha_composite(button, ((VIEW[0] - button.width) // 2, top))
        # The label sits on the baseline of a button of the game, 6 px of the menu over its bottom
        draw.text(
            (VIEW[0] // 2, top + (ui.BUTTON_HEIGHT - 6) * MENU_SCALE),
            label,
            font=LABEL_FONT,
            fill=palette.hex_to_rgb(ui.BUTTON_INKS["Normal"]),
            anchor="ms"
        )
    return image


if __name__ == "__main__":
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    screens.save_preview(menu(*scene()), PREVIEW)
