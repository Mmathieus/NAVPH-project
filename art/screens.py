"""
Sketch of the screens of the contract board and the shop in Meine Mine.

Run from the repo root: python art/screens.py
Only a preview, the layout is the Screens canvas of the Game scene: a field of 320 x 180 in the middle of the view.
A frame of beams in the dark wood of the HUD lies round the field, the field follows the building.
The board is the paper of its notes, the shop the plaster of its walls.
Rows lie in the Recess and buttons are the Button of art/ui.py.
Text in a recess stays light as in the HUD, text straight on the field is dark.
The previews go to art/previews/screens/ with the version in the name: the surface with the HUD and the open screen at 2x.
"""
import random

from PIL import Image, ImageDraw

import background
import buildings
import hud
import icons
import miner
import palette
import sprites
import ui
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

BOARD_VERSION = 11
SHOP_VERSION = 4
FIELD = (320, 180)
# A beam with its outline, the horizontal beams reach past the upright ones like in a timber frame
BEAM = 12
OVERHANG = 4
WINDOW = (FIELD[0] + 2 * (BEAM + OVERHANG), FIELD[1] + 2 * BEAM)
WINDOW_POSITION = ((background.VIEW[0] - WINDOW[0]) // 2, (background.VIEW[1] - WINDOW[1]) // 2)
FIELD_POSITION = (BEAM + OVERHANG, BEAM)
SCALE = 2
FONT = hud.FONT
TEXT = hud.TEXT
KEY = hud.KEY
# Text straight on the paper and plaster has the dark outline of items
INK = miner.OUTLINE
OUTLINE = miner.OUTLINE
PREVIEWS = sprites.PREVIEWS / "screens"

# The dark wood of the HUD with more contrast, so the grain shows on a beam this thick
BEAMS = palette.ramp(ui.WOOD_COLOR, 0.9)
PAPER = buildings.PAPER
PLASTER = buildings.PLASTER
LAMP = palette.ramp(palette.LAMP)

# The game moment of the HUD sketch in art/hud.py
CONTRACTS = (
    ((("Striebro", 5, 5), ("Železo", 10, 10), ("Žula", 20, 20)), 235),
    ((("Zlato", 4, 10), ("Striebro", 5, 5)), 375),
    ((("Diamant", 0, 5),), 400),
)
# Rows of the board: the margin under the last one is the margin at the sides
BOARD_ROW = (308, 46)
BOARD_ROWS_TOP = 20
BOARD_ROWS_STEP = 54
MONEY = 260
# Name, tiers, bought tiers and the price of the next one
UPGRADES = (("Krompáč", 4, 3, 300), ("Lampa", 3, 2, 200), ("Kôš", 3, 2, 120))
# Name, pieces of the limit, price and whether it is at its limit
SUPPLIES = (
    ("Fakľa", "5/10", 2, False),
    ("Výstuž", "8/10", 5, False),
    ("Rebrík", "14/20", 1, False),
    ("Lekárnička", "1/1", 75, True),
)
# Rows of the shop as in the scene: upgrades on the left, supplies on the right, the treatment under the carriers in the middle
SHOP_ROW = (98, 32)
SHOP_COLUMNS = (6, 111, 216)
SHOP_ROWS_TOP = 34
SHOP_ROWS_STEP = 36


def write(draw, left, top, text, color, width=0):
    """Text aligned to the top of its box like TextMeshPro, to the left, or to the right edge of a box with a width."""
    if width:
        draw.text((left + width, top), text, font=FONT, fill=color, anchor="ra")
    else:
        draw.text((left, top), text, font=FONT, fill=color)


def put_button(image, left, top, width, label, enabled):
    """Enamel button with its label, Unity centres the label on its cap height of 7 px."""
    state = "Normal" if enabled else "Disabled"
    button = ui.button(state, width, ui.BUTTON_HEIGHT)
    ImageDraw.Draw(button).text(
        (width // 2, ui.BUTTON_HEIGHT - 6),
        label,
        font=FONT,
        fill=palette.hex_to_rgb(ui.BUTTON_INKS[state]),
        anchor="ms"
    )
    image.alpha_composite(button, (left, top))


def board_row(state, width, height):
    """
    Row of the board with the build of the highlighted recess: a dark outline and a ring inside it, brown or yellow when completable.
    The edge of the recess in the HUD, 1 px of shadow and light, got lost on the paper.
    """
    image = ui.recess("Highlighted", width, height)
    if state == "Normal":
        ImageDraw.Draw(image).rectangle((1, 1, width - 2, height - 2), outline=ui.WOOD[LIGHT])
    return image


# Reward of a board row, a word over the coin and sum, left edge and top of the word's text box in the row.
# The block is centred between the counts of the items, which end at 112, and the button at 232, for a sum of 3 digits.
# Vertically its middle is the middle of the button.
REWARD_LEFT = 156
REWARD_TOP = 8
# The sum is a line under the word, 1 px more than the 11 px of text lines: the coin is taller than the letters
REWARD_LINE = 12


def reward_block(image, coin, left, top, reward):
    """The word Odmena over the coin of the money in the HUD and the sum, both lines start on one edge."""
    left, top = left + REWARD_LEFT, top + REWARD_TOP
    write(ImageDraw.Draw(image), left, top, "Odmena", TEXT)
    # The coin has 2 px of empty edge -> its picture starts on the edge of the text, 1 px above the text like in the HUD
    image.alpha_composite(coin, (left - 2, top + REWARD_LINE - 1))
    # 5 px after the 12 px picture of the coin, as in the slots of the HUD
    write(ImageDraw.Draw(image), left + 17, top + REWARD_LINE, str(reward), TEXT)


def board_content(image, coin):
    """Title, completed contracts and the three rows of the board, the first contract can be completed."""
    draw = ImageDraw.Draw(image)
    write(draw, 6, 4, "Tabuľa zákaziek", INK)
    # A label of a value starts with a capital like in the HUD
    write(draw, 234, 4, "Splnené", INK, 50)
    write(draw, 286, 4, "8/11", INK, 28)
    for index, (items, reward) in enumerate(CONTRACTS):
        left, top = 6, BOARD_ROWS_TOP + index * BOARD_ROWS_STEP
        completable = all(have >= need for _, have, need in items)
        image.alpha_composite(board_row("Highlighted" if completable else "Normal", *BOARD_ROW), (left, top))
        for line, (name, have, need) in enumerate(items):
            # The main item names the contract, the others are grey as in the HUD
            color = TEXT if line == 0 else KEY
            write(draw, left + 4, top + 3 + line * 11, name, color)
            write(draw, left + 76, top + 3 + line * 11, f"{have}/{need}", color, 36)
        reward_block(image, coin, left, top, reward)
        put_button(image, left + 232, top + 13, 70, "Odovzdať", completable)


def dot(bought):
    """Tier of an upgrade, 5 x 5 with cut corners: a full dot in the yellow of the lamp when bought, else a grey ring."""
    image = Image.new("RGBA", (5, 5))
    draw = ImageDraw.Draw(image)
    if bought:
        draw.rectangle((0, 0, 4, 4), fill=LAMP[BASE])
        draw.point((1, 1), fill=LAMP[LIGHTEST])
    else:
        draw.rectangle((0, 0, 4, 4), outline=KEY)
    for corner in ((0, 0), (4, 0), (0, 4), (4, 4)):
        image.putpixel(corner, (0, 0, 0, 0))
    return image


def shop_row(image, column, row, name, second, price, enabled):
    """Row of the shop in a recess: the name, under it the dots of tiers or a text, the price button on the right."""
    left, top = SHOP_COLUMNS[column], SHOP_ROWS_TOP + row * SHOP_ROWS_STEP
    image.alpha_composite(ui.recess("Normal", *SHOP_ROW), (left, top))
    draw = ImageDraw.Draw(image)
    write(draw, left + 4, top + 3, name, TEXT)
    if isinstance(second, str):
        write(draw, left + 4, top + 17, second, TEXT)
    else:
        tiers, bought = second
        # Dots sit on the digits of the line under the name
        digits_top, digits_bottom = FONT.getbbox("0")[1::2]
        middle = top + 17 + (digits_top + digits_bottom) // 2
        for tier in range(tiers):
            image.alpha_composite(dot(tier < bought), (left + 4 + tier * 7, middle - 2))
    put_button(image, left + 64, top + 6, 30, str(price), enabled)


def shop_content(image):
    """Title, money, upgrades, supplies and the treatment, the top of the middle column stays free for the carriers."""
    draw = ImageDraw.Draw(image)
    write(draw, 6, 4, "Obchod", INK)
    write(draw, 234, 4, "peniaze", INK, 50)
    write(draw, 286, 4, str(MONEY), INK, 28)
    write(draw, 6, 20, "Vylepšenia", INK)
    write(draw, 216, 20, "Zásoby", INK)
    for row, (name, tiers, bought, price) in enumerate(UPGRADES):
        shop_row(image, 0, row, name, (tiers, bought), price, price <= MONEY)
    shop_row(image, 1, 3, "Ošetrenie", "80/100", 20, True)
    for row, (name, count, price, at_limit) in enumerate(SUPPLIES):
        shop_row(image, 2, row, name, count, price, not at_limit and price <= MONEY)


def beam(width, height, random_source):
    """Timber beam in the dark outline of items, grain along its longer side, lit from the top left."""
    horizontal = width >= height
    length, thickness = (width, height) if horizontal else (height, width)
    image = Image.new("RGBA", (width, height), BEAMS[BASE])
    pixels = image.load()

    def put(along, across, color):
        pixels[(along, across) if horizontal else (across, along)] = color

    # Grain runs a long way along the beam and steps a row now and then
    for _ in range(length * thickness // 40):
        across = random_source.randint(2, thickness - 3)
        start = random_source.randrange(length)
        color = BEAMS[random_source.choice((DARK, DARK, LIGHT))]
        for along in range(start, min(length - 1, start + random_source.randint(10, 40))):
            if random_source.random() < 0.08:
                across = min(thickness - 3, max(2, across + random_source.choice((-1, 1))))
            put(along, across, color)
    # The side to the light catches it, the other lies in shadow
    for along in range(length):
        put(along, 1, BEAMS[LIGHTEST])
        put(along, thickness - 2, BEAMS[DARKEST])
    ImageDraw.Draw(image).rectangle((0, 0, width - 1, height - 1), outline=OUTLINE)
    return image


# Wooden peg that holds a joint: O the hole in the beam, L the lit end of the peg, D its shaded side
PEG = (
    ".OO.",
    "OLLO",
    "OLDO",
    ".OO.",
)


def peg(image, x, y):
    colors = {"O": OUTLINE, "L": BEAMS[LIGHT], "D": BEAMS[DARK]}
    for down, row in enumerate(PEG):
        for right, mark in enumerate(row):
            if mark != ".":
                image.putpixel((x + right, y + down), colors[mark])


def framed(field):
    """The field in a frame of beams: upright beams at the sides, the top and bottom beams over them and reaching past them."""
    random_source = random.Random("ScreenBeams")
    image = Image.new("RGBA", WINDOW)
    width, height = WINDOW
    image.alpha_composite(field, FIELD_POSITION)
    for left in (OVERHANG, width - OVERHANG - BEAM):
        image.alpha_composite(beam(BEAM, height - 2 * BEAM + 2, random_source), (left, BEAM - 1))
    for top in (0, height - BEAM):
        image.alpha_composite(beam(width, BEAM, random_source), (0, top))
        # A peg holds the joint over every upright beam
        for left in (OVERHANG, width - OVERHANG - BEAM):
            peg(image, left + BEAM // 2 - 2, top + BEAM // 2 - 2)
    return image


def specked(ramp, shares, seed):
    """Field of a base colour with specks of its lighter and darker tone, in the given shares of base, light and dark."""
    random_source = random.Random(seed)
    image = Image.new("RGBA", FIELD)
    for y in range(FIELD[1]):
        for x in range(FIELD[0]):
            image.putpixel((x, y), ramp[random_source.choices((BASE, LIGHT, DARK), shares)[0]])
    return image


def paper():
    """Paper of the notes on the board sprite, nearly plain."""
    return specked(PAPER, (94, 3, 3), "ScreenPaper")


def plaster():
    """Plaster of the shop sprite with a few specks."""
    return specked(PLASTER, (90, 5, 5), "ScreenPlaster")


def preview():
    """Both screens over the surface with the HUD, one image each at twice the game's pixels."""
    sheets = icons.build()
    view = hud.hud(background.surface_view(background.build(), background.world_front(buildings.build())), sheets)
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    for name, version, field, content in (
        ("board", BOARD_VERSION, paper, lambda image: board_content(image, sheets["CoinIcon"][0])),
        ("shop", SHOP_VERSION, plaster, shop_content),
    ):
        image = field()
        content(image)
        frame = view.copy()
        frame.alpha_composite(framed(image), WINDOW_POSITION)
        frame = frame.resize((frame.width * SCALE, frame.height * SCALE), Image.NEAREST)
        frame.convert("RGB").save(PREVIEWS / f"{name}_v{version}.png")


if __name__ == "__main__":
    preview()
