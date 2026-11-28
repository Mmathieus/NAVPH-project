"""
UI elements of Meine Mine for the HUD and the screens, with a preview.

Run from the repo root: python art/ui.py
Panel: the window of the HUD, long boards of dark wood in an iron strip with a rivet in every corner.
Unity keeps a border of 3 px as it is and tiles the wood in Tiled mode, so a panel of any size has the same pixels as the game.
Button: a dark enamel sign with a yellow line and yellow letters, a disabled one in muted colours of the enamel.
Unity keeps its border as it is and stretches the plain middle in Sliced mode, so one small sprite fits a button of any size.
Recess: a box sunk into a panel, the track of a bar and a contract in the HUD and on the board, highlighted in the yellow of the lamp.
Unity keeps its border of 1 px as it is in Sliced mode as well.
Sprites go to MeineMine/Assets/Sprites/UI/, Button.png and Recess.png have their states side by side.
The preview goes to art/previews/ui.png at the game's 3x scale: the sprite and panels of the sizes in the HUD and a screen.
Under them recesses of the HUD on a panel, then the button in every state, on dark and on light ground.
"""
import random

from PIL import Image, ImageDraw, ImageFont

import buildings
import miner
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SPRITES = sprites.SPRITES / "UI"

# Colours outside the GDD palette are picked for the UI here (assets.md 2)
WOOD_COLOR = "4A3428"
WOOD_CONTRAST = 0.6
# Boxes sunk into a panel are the darkest tone of its wood
WOOD = palette.ramp(WOOD_COLOR, WOOD_CONTRAST)
# Iron of the warehouse in art/buildings.py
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
                # Rare gaps break the line up like real grain, a line wraps round the tile so the fill has no seam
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

BUTTON_CONTRAST = 0.6
BUTTON_FACE = "2E3440"
BUTTON_LINE = "F2BC24"
# A disabled button keeps its shape
DISABLED_FACE = "2D3036"
# Hover lights the line and letters up like enamel under a lamp, a disabled button has them in dull brass
LINE_COLORS = {
    "Hover": palette.shade(BUTTON_LINE, 4, BUTTON_CONTRAST),
    "Disabled": palette.hex_to_rgb("796D4B") + (255,),
}
# Letters are text in Unity, their colours are here for the preview
BUTTON_INK = palette.shade(BUTTON_LINE, 0.6, BUTTON_CONTRAST)
BUTTON_STATES = ("Normal", "Hover", "Pressed", "Disabled", "Highlighted")
# Side of the button under its face, hover raises the face 1 px on a taller side and pressing sinks it into the side
SIDE = 2
SINK = {"Hover": -1, "Pressed": 2}
# A pressed face darkens only a little, so a button on dark ground does not vanish
LIFT = {"Hover": 0.5, "Pressed": -0.9}
# Ring of lamp light round a highlighted button
GLOW = 3
LAMP = palette.ramp(palette.LAMP)
# Size of the button in its sprite, without the glow margin.
# Unity keeps 7 px on the sides and 9 px on top and bottom as they are, the middle is one colour in every state.
BUTTON_SPRITE_SIZE = (26, 20)


def button(state, width, height):
    """Button with its glow margin round it, the label is drawn by Unity."""
    face = DISABLED_FACE if state == "Disabled" else BUTTON_FACE
    lift = LIFT.get(state, 0)
    sink = SINK.get(state, 0)

    def tone(step):
        return palette.shade(face, lift + step, BUTTON_CONTRAST)

    image = Image.new("RGBA", (width + 2 * GLOW, height + 2 * GLOW))
    draw = ImageDraw.Draw(image)
    left, top, right, bottom = GLOW, GLOW + sink, GLOW + width - 1, GLOW + height - 1
    # Last row of the face, the side fills the rest down to the outline
    face_bottom = bottom - 1 - (SIDE - sink)
    draw.rectangle((left + 1, top + 1, right - 1, face_bottom), fill=tone(0))
    if sink > 0:
        # A sunk face lies in the shadow of the frame round it, on top and on the left
        for row in range(3):
            draw.line(((left + 1, top + 1 + row), (right - 1, top + 1 + row)), fill=tone(-2 + row * 0.8))
        draw.line(((left + 1, top + 1), (left + 1, face_bottom)), fill=tone(-1.6))
    else:
        draw.line(((left + 1, top + 1), (right - 1, top + 1)), fill=tone(1.4))
    for row in range(SIDE - sink):
        draw.line(((left + 1, face_bottom + 1 + row), (right - 1, face_bottom + 1 + row)), fill=tone(-1.8 - row * 0.6))
    line = LINE_COLORS.get(state, palette.hex_to_rgb(BUTTON_LINE) + (255,))
    draw.rectangle((left + 3, top + 3, right - 3, face_bottom - 1), outline=line)
    outline = LAMP[LIGHTEST] if state == "Highlighted" else miner.OUTLINE
    draw.rectangle((left, top, right, bottom), outline=outline)
    # Corners cut by a diagonal pixel
    for x, y, inward_x, inward_y in ((left, top, 1, 1), (right, top, -1, 1), (left, bottom, 1, -1), (right, bottom, -1, -1)):
        for corner in ((x, y), (x + inward_x, y), (x, y + inward_y)):
            image.putpixel(corner, (0, 0, 0, 0))
        image.putpixel((x + inward_x, y + inward_y), outline)
    if state != "Highlighted":
        return image
    glow = Image.new("RGBA", image.size)
    glow_draw = ImageDraw.Draw(glow)
    # Three rings, the light is strongest at the button
    for inset, alpha in ((0, 60), (1, 130), (2, 220)):
        glow_draw.rounded_rectangle(
            (inset, inset, image.width - 1 - inset, image.height - 1 - inset),
            GLOW + 1 - inset,
            fill=LAMP[BASE][:3] + (alpha,)
        )
    glow.alpha_composite(image)
    return glow


RECESS_STATES = ("Normal", "Highlighted")
# Size of the recess in its sprite, Unity keeps 1 px on every side as it is and the middle is one colour
RECESS_SPRITE_SIZE = 8


def recess(state, width, height):
    """
    Box sunk into a panel, drawn at its size the way Unity slices the sprite.
    Light comes from the top left, so the top and left edge lie in shadow and the bottom and right edge catch the light.
    A highlighted one has a ring in the yellow of the lamp instead, like a highlighted button.
    """
    image = Image.new("RGBA", (width, height), WOOD[DARKEST])
    draw = ImageDraw.Draw(image)
    right, bottom = width - 1, height - 1
    if state == "Highlighted":
        draw.rectangle((0, 0, right, bottom), outline=LAMP[BASE])
        return image
    draw.line(((0, 0), (right, 0)), fill=miner.OUTLINE)
    draw.line(((0, 0), (0, bottom)), fill=miner.OUTLINE)
    draw.line(((1, bottom), (right, bottom)), fill=WOOD[LIGHT])
    draw.line(((right, 1), (right, bottom)), fill=WOOD[LIGHT])
    return image


def source_line(position, size, source_size):
    """
    Line of the sprite that Unity draws at a position along a side of a tiled panel, counted from where its tiling starts.
    The border keeps its lines, the middle repeats and the last repeat is cut off.
    """
    if position < BORDER:
        return position
    if position >= size - BORDER:
        return source_size - (size - position)
    return BORDER + (position - BORDER) % (source_size - 2 * BORDER)


def panel(width, height):
    """Panel of the given size as Unity draws the sprite in Tiled mode, the wood repeats from the bottom left corner."""
    columns = Image.new("RGBA", (width, PANEL.height))
    for x in range(width):
        line = source_line(x, width, PANEL.width)
        columns.paste(PANEL.crop((line, 0, line + 1, PANEL.height)), (x, 0))
    image = Image.new("RGBA", (width, height))
    # Rows are counted from the bottom, where Unity starts the tiling
    for y in range(height):
        line = PANEL.height - 1 - source_line(height - 1 - y, height, PANEL.height)
        image.paste(columns.crop((0, line, width, line + 1)), (0, y))
    return image


def button_sheet():
    """The button sprite in every state of BUTTON_STATES side by side."""
    return sprites.sheet([button(state, *BUTTON_SPRITE_SIZE) for state in BUTTON_STATES])


def save():
    SPRITES.mkdir(parents=True, exist_ok=True)
    sprites.save_sprite(PANEL, SPRITES / "Panel.png")
    sprites.save_sprite(button_sheet(), SPRITES / "Button.png")
    sprites.save_sprite(recess_sheet(), SPRITES / "Recess.png")


def recess_sheet():
    """The recess sprite in every state of RECESS_STATES side by side."""
    return sprites.sheet([recess(state, RECESS_SPRITE_SIZE, RECESS_SPRITE_SIZE) for state in RECESS_STATES])


def preview():
    """
    The sprite and panels of the HUD and a screen as Unity tiles them, under them recesses of the HUD on a panel.
    At the bottom the buttons with a label, all at 3x.
    """
    # Imported here, icons imports this module for its panels
    import icons

    scale = 3
    gap = 8
    background = (24, 22, 26)
    font = ImageFont.load_default(14)

    def on_panel(image):
        """Recess with the wood of a panel round it, as in the HUD."""
        ground = panel(image.width + 8, image.height + 8)
        ground.alpha_composite(image, (4, 4))
        return ground

    def column(name, image):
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
    )
    heights = [24 + max(image.height for _, image in items) * scale + gap for items in rows]
    # The longest label of the pause screen
    label, width, height = "Pokračovať", 78, 20
    cell = (width + 2 * GLOW + gap) * scale
    row = (height + 2 * GLOW + gap) * scale
    grounds = (("dark", background), ("light", buildings.PLASTER[BASE][:3]))
    result = Image.new(
        "RGB",
        (
            max(
                max(gap + sum(column(name, image) + gap for name, image in items) for items in rows),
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
            draw.text((left, top + 4), name, font=font, fill=(160, 152, 140))
            big = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
            result.paste(big, (left, top + 24), big)
            left += column(name, image) + gap
        top += items_height
    for column, state in enumerate(BUTTON_STATES):
        draw.text((80 + column * cell, top + 4), state, font=font, fill=(160, 152, 140))
    label_font = ImageFont.truetype(str(icons.FONT), 12.5)
    top += 24
    for ground_name, ground in grounds:
        draw.text((gap, top + 4), ground_name, font=font, fill=(200, 192, 180))
        draw.rectangle((80, top, 80 + len(BUTTON_STATES) * cell - 1, top + row - gap * scale - 1), fill=ground)
        for column, state in enumerate(BUTTON_STATES):
            image = button(state, width, height)
            # The label goes up and down with the face as Unity will move it
            ImageDraw.Draw(image).text(
                (image.width // 2, GLOW + SINK.get(state, 0) + 3),
                label,
                font=label_font,
                fill=LINE_COLORS.get(state, BUTTON_INK),
                anchor="ma"
            )
            big = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
            result.paste(big, (80 + column * cell, top), big)
        top += row
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "ui.png")


if __name__ == "__main__":
    save()
    preview()
