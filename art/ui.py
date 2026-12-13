"""
UI elements of Meine Mine for the HUD and the screens, with a preview.

Run from the repo root: python art/ui.py
Panel: the window of the HUD, long boards of dark wood in an iron strip with a rivet in every corner.
Unity keeps a border of 3 px as it is and tiles the wood in Tiled mode, so a panel of any size has the same pixels as the game.
Button: a flat dark enamel sign with yellow letters, every state is a shade of the face and the face does not move.
Unity keeps its border as it is and stretches the plain middle in Sliced mode, so one small sprite fits a button of any size.
The handle of a slider in the settings is a button without letters.
Recess: a box sunk into a panel, the track of a bar and a contract in the HUD, highlighted in the yellow of the lamp.
On the paper of a screen it is a row of the board or the shop, the track of a slider or a switch, ringed in brown inside a dark outline.
Unity keeps its border of 2 px as it is in Sliced mode as well.
TierDot: a tier of an upgrade in the shop, full when bought, a full one also marks a switch that is on.
Sprites go to MeineMine/Assets/Sprites/UI/, Button.png, Recess.png and TierDot.png have their states side by side.
The preview goes to art/previews/ui.png at the game's 3x scale: the sprite and panels of the sizes in the HUD and a screen.
Under them recesses of the HUD on a panel and rows on paper, then the button in every state, on dark and on light ground.
"""
import random

from PIL import Image, ImageDraw, ImageFont

import buildings
import miner
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SPRITES = sprites.SPRITES / "UI"
# VT323 at the size of the game, Pillow smooths it like TextMeshPro
FONT = ImageFont.truetype(str(sprites.FONT_FILE), 12.5)

# Colors outside the GDD palette are picked for the UI here
TEXT = (220, 214, 204, 255)
KEY = (160, 152, 140, 255)
WOOD_COLOR = "4A3428"
WOOD_CONTRAST = 0.6
# Boxes sunk into a panel are the darkest tone of its wood
WOOD = palette.ramp(WOOD_COLOR, WOOD_CONTRAST)
# Color outside the GDD palette, picked for the iron strip and the rivets here
IRON = palette.ramp("5B6272")
# Outline, iron strip and rivet, Unity keeps this many pixels at every side of the panel as they are
BORDER = 3
# The widest panel in the HUD is 120 px, so a board never repeats inside one panel
BOARDS_WIDTH = 128
BOARDS_ROWS = 8
# Height of a board with its joint
BOARD = 6


def boards():
    """
    Tile of long boards with grain along them, seamless both ways.
    Joints are staggered like in a floor, so a large panel shows no grid and the fill does not read as bricks.
    """
    random_source = random.Random("Boards")
    width = BOARDS_WIDTH
    tile = Image.new("RGBA", (width, BOARDS_ROWS * BOARD))
    draw = ImageDraw.Draw(tile)

    def tone(step):
        return palette.shade(WOOD_COLOR, step, WOOD_CONTRAST)

    for row in range(BOARDS_ROWS):
        top = row * BOARD
        # Last row of wood, the joint is under it
        bottom = top + BOARD - 2
        draw.rectangle((0, top, width - 1, bottom), fill=tone(0))
        # The rounded top of a board catches the light
        draw.line(((0, top), (width - 1, top)), fill=tone(0.15))
        draw.line(((0, bottom + 1), (width - 1, bottom + 1)), fill=tone(-2))
        # Grain runs a long way along the board and steps a row now and then
        for _ in range(5):
            x, y = random_source.randrange(width), random_source.randint(top + 1, bottom)
            color = tone(random_source.choice((-1.3, -1.3, 0.4)))
            for offset in range(random_source.randint(20, 70)):
                if random_source.random() < 0.06:
                    y = min(bottom, max(top + 1, y + random_source.choice((-1, 1))))
                # Rare gaps break the line up like real grain, a line wraps around the tile so the fill has no seam
                if random_source.random() > 0.04:
                    tile.putpixel(((x + offset) % width, y), color)
        # Every board has a butt joint 3/8 of the tile past the one above, joints of 8 boards never meet in a column
        joint = (row * width * 3 // 8 + random_source.randrange(16)) % width
        draw.line(((joint, top), (joint, bottom)), fill=tone(-2))
        draw.point((joint + 1, top), fill=tone(0.5))
    return tile


def rivet(image, x, y):
    """Iron rivet of 2 x 2 px lit from the top left, its own shadow on the bottom right pixel."""
    for (right, down), tone in (((0, 0), LIGHTEST), ((1, 0), LIGHT), ((0, 1), LIGHT), ((1, 1), DARKEST)):
        image.putpixel((x + right, y + down), IRON[tone])


def panel_sprite():
    """The tile of boards framed by the border: outline, iron strip 1 px wide and a rivet in every corner."""
    tile = boards()
    width, height = tile.width + 2 * BORDER, tile.height + 2 * BORDER
    image = Image.new("RGBA", (width, height))
    # The wood under the border goes on from the tile, so the sides Unity repeats join the tiled middle without a seam
    for top in (BORDER - tile.height, BORDER, BORDER + tile.height):
        for left in (BORDER - tile.width, BORDER, BORDER + tile.width):
            image.paste(tile, (left, top))
    draw = ImageDraw.Draw(image)
    draw.rectangle((1, 1, width - 2, height - 2), outline=IRON[BASE])
    draw.line(((1, 1), (width - 2, 1)), fill=IRON[LIGHT])
    draw.line(((1, height - 2), (width - 2, height - 2)), fill=IRON[DARK])
    draw.rectangle((0, 0, width - 1, height - 1), outline=miner.OUTLINE)
    for x in (1, width - 3):
        for y in (1, height - 3):
            rivet(image, x, y)
    # Corner pixels cut off, the panel looks rounded
    for corner in ((0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1)):
        image.putpixel(corner, (0, 0, 0, 0))
    return image


PANEL = panel_sprite()

BUTTON_STATES = ("Normal", "Hover", "Pressed", "Disabled")
# A flat enamel sign, every state is a shade of the face, the face does not move.
# Hover lightens it, pressing darkens it nearly to black and a disabled one sinks into a dull slate.
BUTTON_FACES = {"Normal": "2E3440", "Hover": "4A5468", "Pressed": "1E222A", "Disabled": "2A2C31"}
# Letters are text in Unity, which colors them by state, here they are for the preview.
# They light up under the mouse like the face, a disabled button has them in dull brass.
BUTTON_INKS = {"Normal": "F3C02D", "Hover": "FBD563", "Pressed": "F3C02D", "Disabled": "796D4B"}
# Size of the button in its sprite, Unity keeps 2 px on every side as they are and the middle is one color
BUTTON_SPRITE_SIZE = 8
# Height of a button with one row of text, the digits of VT323 are 7 px tall and sit in its middle with 6 px above and below
BUTTON_HEIGHT = 19


def button(state, width, height):
    """Flat face with the dark outline of items and corners cut by a diagonal pixel, the label is drawn by Unity."""
    image = Image.new("RGBA", (width, height))
    right, bottom = width - 1, height - 1
    ImageDraw.Draw(image).rectangle(
        (0, 0, right, bottom),
        fill=palette.hex_to_rgb(BUTTON_FACES[state]),
        outline=miner.OUTLINE
    )
    for x, y, inward_x, inward_y in ((0, 0, 1, 1), (right, 0, -1, 1), (0, bottom, 1, -1), (right, bottom, -1, -1)):
        for corner in ((x, y), (x + inward_x, y), (x, y + inward_y)):
            image.putpixel(corner, (0, 0, 0, 0))
        image.putpixel((x + inward_x, y + inward_y), miner.OUTLINE)
    return image


RECESS_STATES = ("Normal", "Highlighted", "Paper")
# A completable contract is ringed in the yellow of the lamp
LAMP = palette.ramp(palette.LAMP)
# Rings inside the dark outline, a row on paper has the build of a completable one in brown
RINGS = {"Highlighted": LAMP[BASE], "Paper": WOOD[LIGHT]}
# Size of the recess in its sprite, Unity keeps 2 px on every side as they are and the middle is one color
RECESS_SPRITE_SIZE = 8


def recess(state, width, height):
    """
    Box sunk into a panel, drawn at its size the way Unity slices the sprite.
    Light comes from the top left, so the top and left edge lie in shadow and the bottom and right edge catch the light.
    A highlighted one and a row on paper have a ring inside a dark outline instead.
    The outline keeps the yellow off the ground around the recess, on the light field of the board screen it ran into it.
    The edge of the HUD got lost on the paper, a brown ring keeps a row there clear of it.
    """
    image = Image.new("RGBA", (width, height), WOOD[DARKEST])
    draw = ImageDraw.Draw(image)
    right, bottom = width - 1, height - 1
    if state in RINGS:
        draw.rectangle((0, 0, right, bottom), outline=miner.OUTLINE)
        draw.rectangle((1, 1, right - 1, bottom - 1), outline=RINGS[state])
        return image
    draw.line(((0, 0), (right, 0)), fill=miner.OUTLINE)
    draw.line(((0, 0), (0, bottom)), fill=miner.OUTLINE)
    draw.line(((1, bottom), (right, bottom)), fill=WOOD[LIGHT])
    draw.line(((right, 1), (right, bottom)), fill=WOOD[LIGHT])
    return image


def source_line(position, size, source_size, border):
    """
    Line of the sprite that Unity draws at a position along a side of a tiled sprite, counted from where its tiling starts.
    The border keeps its lines, the middle repeats and the last repeat is cut off.
    """
    if position < border:
        return position
    if position >= size - border:
        return source_size - (size - position)
    return border + (position - border) % (source_size - 2 * border)


def tiled(sprite, border, width, height):
    """
    Sprite of the given size as Unity draws it in Tiled mode, the middle repeats from the bottom left corner.
    The border is the number of pixels Unity keeps at the left and right side and at the top and bottom.
    """
    columns = Image.new("RGBA", (width, sprite.height))
    for x in range(width):
        line = source_line(x, width, sprite.width, border[0])
        columns.paste(sprite.crop((line, 0, line + 1, sprite.height)), (x, 0))
    image = Image.new("RGBA", (width, height))
    # Rows are counted from the bottom, where Unity starts the tiling
    for y in range(height):
        line = sprite.height - 1 - source_line(height - 1 - y, height, sprite.height, border[1])
        image.paste(columns.crop((0, line, width, line + 1)), (0, y))
    return image


def panel(width, height):
    return tiled(PANEL, (BORDER, BORDER), width, height)


def slot(image, left, top, width, icon, label, key="", end=None):
    """Slot of the HUD on an image: a panel with an icon on the left, a text after it and a key or another icon on the right."""
    image.alpha_composite(panel(width, sprites.SIZE + 4), (left, top))
    image.alpha_composite(icon, (left + 2, top + 2))
    draw = ImageDraw.Draw(image)
    draw.text((left + sprites.SIZE + 5, top + 3), label, font=FONT, fill=TEXT)
    # A key and the icon on the right keep clear of the iron strip of the panel
    if key:
        draw.text((left + width - 4, top + 3), key, font=FONT, fill=KEY, anchor="ra")
    if end:
        # The icon on the right ends where a key would, without its empty columns
        image.alpha_composite(end, (left + width - 4 - end.getbbox()[2], top + 2))


def button_sheet():
    """The button sprite in every state of BUTTON_STATES side by side."""
    return sprites.sheet([button(state, BUTTON_SPRITE_SIZE, BUTTON_SPRITE_SIZE) for state in BUTTON_STATES])


def recess_sheet():
    """The recess sprite in every state of RECESS_STATES side by side."""
    return sprites.sheet([recess(state, RECESS_SPRITE_SIZE, RECESS_SPRITE_SIZE) for state in RECESS_STATES])


TIER_DOT_STATES = ("Full", "Empty")
TIER_DOT_SIZE = 5


def tier_dot(state):
    """Tier of an upgrade with cut corners: full in the yellow of the lamp when bought, else a ring in the gray of the keys."""
    image = Image.new("RGBA", (TIER_DOT_SIZE, TIER_DOT_SIZE))
    draw = ImageDraw.Draw(image)
    last = TIER_DOT_SIZE - 1
    if state == "Full":
        draw.rectangle((0, 0, last, last), fill=LAMP[BASE])
        draw.point((1, 1), fill=LAMP[LIGHTEST])
    else:
        draw.rectangle((0, 0, last, last), outline=KEY)
    for corner in ((0, 0), (last, 0), (0, last), (last, last)):
        image.putpixel(corner, (0, 0, 0, 0))
    return image


def tier_dot_sheet():
    """The tier dot in every state of TIER_DOT_STATES side by side."""
    return sprites.sheet([tier_dot(state) for state in TIER_DOT_STATES])


def save():
    SPRITES.mkdir(parents=True, exist_ok=True)
    sprites.save_sprite(PANEL, SPRITES / "Panel.png")
    sprites.save_sprite(button_sheet(), SPRITES / "Button.png")
    sprites.save_sprite(recess_sheet(), SPRITES / "Recess.png")
    sprites.save_sprite(tier_dot_sheet(), SPRITES / "TierDot.png")


def preview():
    """
    The sprite and panels of the HUD and a screen as Unity tiles them, under them recesses of the HUD on a panel and rows on paper.
    At the bottom the buttons with a label, all at 3x.
    """
    scale = 3
    gap = 8
    background = sprites.PREVIEW_BACKGROUND
    font = ImageFont.load_default(14)

    def on_panel(image):
        """Recess with the wood of a panel around it, as in the HUD."""
        ground = panel(image.width + 8, image.height + 8)
        ground.alpha_composite(image, (4, 4))
        return ground

    def on_paper(image):
        """Row with the paper of a screen around it."""
        ground = Image.new("RGBA", (image.width + 8, image.height + 8), buildings.PAPER[BASE])
        ground.alpha_composite(image, (4, 4))
        return ground

    def item_width(name, image):
        """Width of an item in a row, a narrow sprite gets the width of its name."""
        return max(image.width * scale, round(font.getlength(name)))

    # Slot of a supply, bar, contract panel and a screen larger than the tile
    sizes = ((60, 20), (120, 26), (100, 139), (300, 160))
    rows = (
        [("Panel.png", PANEL)] + [(f"{width} x {height}", panel(width, height)) for width, height in sizes],
        [
            ("Recess.png", recess_sheet()),
            ("bar track 112 x 6", on_panel(recess("Normal", 112, 6))),
            ("contract 92 x 37", on_panel(recess("Normal", 92, 37))),
            ("completable", on_panel(recess("Highlighted", 92, 37))),
        ],
        [
            ("TierDot.png", tier_dot_sheet()),
            ("shop row 151 x 27", on_paper(recess("Paper", 151, 27))),
            ("board row 308 x 46", on_paper(recess("Paper", 308, 46))),
        ],
    )
    heights = [24 + max(image.height for _, image in items) * scale + gap for items in rows]
    # The longest label of the pause screen
    label, width, height = "Pokračovať", 78, BUTTON_HEIGHT
    cell = (width + gap) * scale
    row = (height + gap) * scale
    grounds = (("dark", background), ("light", buildings.PAPER[BASE][:3]))
    result = Image.new(
        "RGB",
        (
            max(
                max(gap + sum(item_width(name, image) + gap for name, image in items) for items in rows),
                80 + len(BUTTON_STATES) * cell
            ),
            sum(heights) + 24 + len(grounds) * row
        ),
        background
    )
    draw = ImageDraw.Draw(result)
    top = 0
    for items, items_height in zip(rows, heights):
        left = gap
        for name, image in items:
            draw.text((left, top + 4), name, font=font, fill=sprites.PREVIEW_CAPTION)
            big = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
            result.paste(big, (left, top + 24), big)
            left += item_width(name, image) + gap
        top += items_height
    for column, state in enumerate(BUTTON_STATES):
        draw.text((80 + column * cell, top + 4), state, font=font, fill=sprites.PREVIEW_CAPTION)
    top += 24
    for ground_name, ground in grounds:
        draw.text((gap, top + 4), ground_name, font=font, fill=sprites.PREVIEW_LABEL)
        draw.rectangle((80, top, 80 + len(BUTTON_STATES) * cell - 1, top + row - 1), fill=ground)
        for column, state in enumerate(BUTTON_STATES):
            image = button(state, width, height)
            # Unity centers the label on its cap height of 7 px, the baseline lies 6 px above the bottom
            ImageDraw.Draw(image).text(
                (image.width // 2, height - 6),
                label,
                font=FONT,
                fill=palette.hex_to_rgb(BUTTON_INKS[state]),
                anchor="ms"
            )
            big = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
            # Half the gap of ground around every button
            result.paste(big, (80 + column * cell + gap * scale // 2, top + gap * scale // 2), big)
        top += row
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "ui.png")


if __name__ == "__main__":
    save()
    preview()
