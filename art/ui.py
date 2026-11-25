"""
UI elements of Meine Mine for the HUD and the screens, with a preview.

Run from the repo root: python art/ui.py
Panel: the window of the HUD and of every screen, long boards of dark wood in an iron strip with a rivet in every corner.
Unity keeps a border of 3 px as it is and tiles the wood in Tiled mode, so a panel of any size has the same pixels as the game.
Sprites go to MeineMine/Assets/Sprites/UI/.
The preview goes to art/previews/ui.png: the sprite and panels of the sizes in the HUD and a screen, at the game's 3x scale.
"""
import random

from PIL import Image, ImageDraw, ImageFont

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


def save():
    SPRITES.mkdir(parents=True, exist_ok=True)
    sprites.save_sprite(PANEL, SPRITES / "Panel.png")


def preview():
    """The sprite, then panels of the HUD and a screen as Unity tiles them, at the game's 3x scale."""
    scale = 3
    gap = 8
    background = (24, 22, 26)
    font = ImageFont.load_default(14)
    # Slot of a supply, bar, contract panel and a screen larger than the tile
    sizes = ((60, 20), (120, 26), (100, 139), (300, 160))
    items = [("Panel.png", PANEL)] + [(f"{width} x {height}", panel(width, height)) for width, height in sizes]
    result = Image.new(
        "RGB",
        (gap + sum(image.width * scale + gap for _, image in items), 24 + max(image.height for _, image in items) * scale + gap),
        background
    )
    draw = ImageDraw.Draw(result)
    left = gap
    for name, image in items:
        draw.text((left, 4), name, font=font, fill=(160, 152, 140))
        big = image.resize((image.width * scale, image.height * scale), Image.NEAREST)
        result.paste(big, (left, 24), big)
        left += big.width + gap
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "ui.png")


if __name__ == "__main__":
    save()
    preview()
