"""
Background of the main menu in Meine Mine: the timbered entrance of an adit in a hillside at dusk (game.md 10).

Run from the repo root: python art/menu.py
The menu tells nothing of the game, the stars, the forest and the adit give it the mood of nature and mining.
The whole menu has pixels of 2 x 2 in the view, the background as well as the buttons, so their pixels are the same size.
The title in VT323 is on a board resting on the cap beam, the buttons stand in the dark of the adit right under it.
The torches light every pixel in steps round them, so the light has the hard edges of the light in the game.
The preview goes to art/previews/menu/d_v1.png at 2x of the view, it stays as the base, later attempts are d_v2 and on.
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

SIZE = sprites.SIZE
VIEW = background.VIEW
MENU_SCALE = 2
ART = (VIEW[0] // MENU_SCALE, VIEW[1] // MENU_SCALE)
PREVIEW = sprites.PREVIEWS / "menu" / "d_v1.png"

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
OPENING_TOP = GROUND - OPENING[1]
BEAM = screens.BEAM
OVERHANG = screens.OVERHANG
# Colours outside the GDD palette are picked for the menu here (assets.md 2).
# Bands of the sky from the top, the last one at the horizon behind the hill: height and colour.
DUSK_SKY = ((10, "1C2140"), (8, "28294F"), (7, "3B315D"), (6, "573A63"), (5, "7A4562"), (5, "A0525C"), (60, "C76A55"))
STARS = ((20, 6), (58, 14), (96, 4), (131, 19), (176, 9), (214, 3), (247, 16), (284, 7), (306, 21), (8, 20), (73, 23))
# Dusk dims the world to a cool blue and the forest to a dark shape, the torches at the adit light it warm
DUSK = (0.5, (0.7, 0.75, 1.0))
NEAR = (0.22, 0.22, 0.34)
WARM = lighting_preview.tint_of(palette.LAMP, lighting_preview.WARM_TINT)
DARKNESS = palette.hex_to_rgb(palette.DARKNESS)
TORCHES = ((OPENING_LEFT - BEAM // 2, OPENING_TOP + 30), (OPENING_LEFT + OPENING[0] + BEAM // 2, OPENING_TOP + 30))
# The torches only warm the timber and the soil round the adit, the dusk stays
TORCH = (22, (0.85, 0.72, 0.6))


def stepped(distance, radius, levels):
    """Light at a distance from a torch in steps: the first level inside the radius, the others in rings 6 px wide."""
    for edge, level in zip((radius, radius + 6, radius + 12), levels):
        if distance <= edge:
            return level
    return 0.0


def dusk_light(x, y):
    level, tint = DUSK
    for center_x, center_y in TORCHES:
        torch = stepped(math.hypot(x - center_x, y - center_y), *TORCH)
        if torch > level:
            level, tint = torch, WARM
    return level, tint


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


def scene():
    """The adit at dusk with the middle of the title and the top of the buttons, in pixels of the menu."""
    image = dusk_sky()
    forest = background.build()["Forest"][0].crop((200, 0, 200 + ART[0], 72))
    image.alpha_composite(multiplied(forest, NEAR), (0, HILL_TOP + 14 - 72))
    front = Image.new("RGBA", ART)
    front.alpha_composite(hill(), (0, HILL_TOP))
    front.alpha_composite(portal(), (OPENING_LEFT - BEAM - OVERHANG, OPENING_TOP - BEAM))
    # The board with the title rests on the cap beam
    board = ui.panel(TITLE_BOX[2] // MENU_SCALE + 18, TITLE_HEIGHT + 12)
    front.alpha_composite(board, ((ART[0] - board.width) // 2, OPENING_TOP - BEAM - board.height + 1))
    for center_x, center_y in TORCHES:
        front.alpha_composite(key_image.SUPPLIES["Torch"][0], (center_x - SIZE // 2, center_y - SIZE // 2))
    image.alpha_composite(toned(front, dusk_light))
    # The adit is dark inside, no light of the torches gets in
    darkness = Image.new("RGBA", OPENING)
    for x in range(0, OPENING[0], SIZE):
        for y in range(0, OPENING[1], SIZE):
            darkness.alpha_composite(key_image.DARKNESS[(x // SIZE * 3 + y // SIZE * 5) % blocks.VARIANTS], (x, y))
    image.paste(darkness, (OPENING_LEFT, OPENING_TOP))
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
