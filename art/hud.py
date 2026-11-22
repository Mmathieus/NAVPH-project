"""
Sketch of the HUD in Meine Mine: one layout in several styles of its panels, over the surface and in the mine.

Run from the repo root: python art/hud.py
Only a preview to choose the style by (TODO V), no sprites yet.
The layout is the HUD of the game with what game.md 9 adds: carriers next to the basket, depth under the money, the torch.
A panel is drawn the way Unity draws a sliced sprite: the corners stay, the fill repeats as a tile.
The preview goes to art/previews/hud.png: a row for every style, the surface on the left and the mine on the right, at 2x.
"""
import random
from collections.abc import Callable
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont

import background
import blocks
import buildings
import icons
import key_image
import miner
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SIZE = sprites.SIZE
VIEW = background.VIEW
SCALE = 2
FONT = ImageFont.truetype(str(icons.FONT), 12.5)

# Colours outside the GDD palette are picked for the HUD here (assets.md 2)
OUTLINE = miner.OUTLINE
TEXT = (220, 214, 204, 255)
KEY = (160, 152, 140, 255)
# Bars stay white as in the game, red is for warnings only
BAR = TEXT
# A contract that can be completed, the yellow of the lamp
HIGHLIGHT = palette.ramp(palette.LAMP)[BASE]
DARK_WOOD = palette.ramp("4A3428", 0.6)
# Iron of the warehouse in art/buildings.py
IRON = palette.ramp("5B6272")
# Iron straps reach this many pixels from a corner along each side
STRAP_LENGTH = 7


class Style(NamedTuple):
    name: str
    tones: list  # ramp of the fill, boxes sunk into the panel are its darkest tone
    panel: Callable  # panel of a given width and height


def planks():
    """Tile of two rows of boards 5 px tall with dark joints, the lower row shifted by half a board, a few streaks of grain."""
    width, board = 32, 6
    random_source = random.Random("Planks")
    tile = Image.new("RGBA", (width, 2 * board), DARK_WOOD[BASE])
    for row in range(2):
        top = row * board
        joint = row * width // 2
        for x in range(width):
            tile.putpixel((x, top + board - 1), DARK_WOOD[DARKEST])
        for y in range(top, top + board - 1):
            tile.putpixel((joint, y), DARK_WOOD[DARKEST])
        for _ in range(3):
            x, y = random_source.randrange(width), top + random_source.randrange(board - 1)
            tone = random_source.choice((DARK, LIGHT))
            # A streak wraps round the tile, so the repeated fill has no seam
            for step in range(random_source.randint(3, 7)):
                if (x + step) % width != joint:
                    tile.putpixel(((x + step) % width, y), DARK_WOOD[tone])
    return tile


def plates():
    """Tile of steel plates 24 px wide, a dark joint and the lit edge of the next plate."""
    tile = Image.new("RGBA", (24, 1), IRON[BASE])
    tile.putpixel((0, 0), IRON[DARKEST])
    tile.putpixel((1, 0), IRON[LIGHT])
    return tile


PLANKS = planks()
PLATES = plates()


def filled(tile, width, height):
    """The tile repeated over a panel of the given size from its top left corner."""
    image = Image.new("RGBA", (width, height))
    for y in range(0, height, tile.height):
        for x in range(0, width, tile.width):
            image.paste(tile, (x, y))
    return image


def cut(image):
    """Cuts the corner pixels off, the panel looks rounded."""
    for corner in ((0, 0), (image.width - 1, 0), (0, image.height - 1), (image.width - 1, image.height - 1)):
        image.putpixel(corner, (0, 0, 0, 0))


def edged(image, tones):
    """Lit top and shaded bottom edge, a dark outline with cut corners."""
    width, height = image.size
    draw = ImageDraw.Draw(image)
    draw.line(((1, 1), (width - 2, 1)), fill=tones[LIGHT])
    draw.line(((1, height - 2), (width - 2, height - 2)), fill=tones[DARK])
    draw.rectangle((0, 0, width - 1, height - 1), outline=OUTLINE)
    cut(image)
    return image


def spaced(first, last, step):
    """Positions from first to last, both included, as evenly spaced as the step allows."""
    count = max(1, round((last - first) / step))
    return [first + round(index * (last - first) / count) for index in range(count + 1)]


def rivet(image, x, y, tones):
    """Rivet of 2 x 2 px lit from the top left, its own shadow on the bottom right pixel."""
    for (right, down), tone in (((0, 0), LIGHTEST), ((1, 0), LIGHT), ((0, 1), LIGHT), ((1, 1), DARKEST)):
        image.putpixel((x + right, y + down), tones[tone])


def banded(image):
    """Iron band 2 px wide inside the outline with a rivet about every 8 px."""
    width, height = image.size
    draw = ImageDraw.Draw(image)
    draw.rectangle((1, 1, width - 2, height - 2), outline=IRON[BASE], width=2)
    draw.line(((1, 1), (width - 2, 1)), fill=IRON[LIGHT])
    draw.line(((1, 1), (1, height - 2)), fill=IRON[LIGHT])
    draw.line(((1, height - 2), (width - 2, height - 2)), fill=IRON[DARK])
    draw.line(((width - 2, 1), (width - 2, height - 2)), fill=IRON[DARK])
    draw.rectangle((0, 0, width - 1, height - 1), outline=OUTLINE)
    places = [(x, y) for x in spaced(1, width - 3, 8) for y in (1, height - 3)]
    # Sides get rivets between the corners only on panels taller than a slot
    if height > 24:
        places += [(x, y) for y in spaced(1, height - 3, 8)[1:-1] for x in (1, width - 3)]
    for x, y in places:
        rivet(image, x, y, IRON)
    cut(image)
    return image


def corner_rivets(image):
    """A rivet in every corner inside the outline."""
    for x in (1, image.width - 3):
        for y in (1, image.height - 3):
            rivet(image, x, y, IRON)


def wood(width, height):
    return edged(filled(PLANKS, width, height), DARK_WOOD)


def riveted_plates(width, height):
    """Steel plates with a rivet right of every joint at the top and the bottom, and in the corners."""
    image = edged(filled(PLATES, width, height), IRON)
    for x in [3] + list(range(PLATES.width + 3, width - 6, PLATES.width)) + [width - 5]:
        for y in (3, height - 5):
            rivet(image, x, y, IRON)
    return image


def ironbound_wood(width, height):
    return banded(filled(PLANKS, width, height))


def thin_bound_wood(width, height):
    """Dark wood with an iron strip 1 px wide inside the outline, a rivet only in the corners."""
    image = filled(PLANKS, width, height)
    draw = ImageDraw.Draw(image)
    draw.rectangle((1, 1, width - 2, height - 2), outline=IRON[BASE])
    draw.line(((1, 1), (width - 2, 1)), fill=IRON[LIGHT])
    draw.line(((1, height - 2), (width - 2, height - 2)), fill=IRON[DARK])
    draw.rectangle((0, 0, width - 1, height - 1), outline=OUTLINE)
    corner_rivets(image)
    cut(image)
    return image


def strapped_wood(width, height):
    """Dark wood with an iron strap 2 px wide round every corner, a rivet where its arms meet, like an ironbound chest."""
    image = wood(width, height)
    # Arms of the strap in the coordinates of its corner, the outer row and column are 1, next to the outline
    strap = (
        {(x, y) for x in range(1, STRAP_LENGTH + 1) for y in (1, 2)}
        | {(x, y) for x in (1, 2) for y in range(1, STRAP_LENGTH + 1)}
    )
    # Dark pixels round the inner sides and the ends of the arms part the iron from the wood
    border = {
        (x + right, y + down) for x, y in strap for right, down in ((1, 0), (0, 1), (-1, 0), (0, -1))
    } - strap - {(x, 0) for x in range(STRAP_LENGTH + 2)} - {(0, y) for y in range(STRAP_LENGTH + 2)}
    for left in (True, False):
        for top in (True, False):
            for x, y in strap | border:
                if (x, y) in border:
                    color = OUTLINE
                # Lit from the top left: the outer row of a top arm and the outer column of a left arm are lit, the others shaded
                elif (top and y == 1) or (left and x == 1):
                    color = IRON[LIGHT]
                elif y == 1 or x == 1:
                    color = IRON[DARK]
                else:
                    color = IRON[BASE]
                image.putpixel((x if left else width - 1 - x, y if top else height - 1 - y), color)
    corner_rivets(image)
    return image


STYLES = (
    Style("A  dark wood", DARK_WOOD, wood),
    Style("E  riveted steel plates", IRON, riveted_plates),
    Style("F  dark wood, iron band with rivets", DARK_WOOD, ironbound_wood),
    Style("F2  dark wood, thin iron strip, rivets in the corners", DARK_WOOD, thin_bound_wood),
    Style("F3  dark wood, iron straps round the corners", DARK_WOOD, strapped_wood),
)


def recess(draw, box, tones, border=None):
    """Box sunk into a panel: shaded top and left edge, lit bottom and right edge, or a border all round."""
    left, top, right, bottom = box
    draw.rectangle(box, fill=tones[DARKEST])
    if border:
        draw.rectangle(box, outline=border)
        return
    draw.line(((left, top), (right, top)), fill=OUTLINE)
    draw.line(((left, top), (left, bottom)), fill=OUTLINE)
    draw.line(((left + 1, bottom), (right, bottom)), fill=tones[LIGHT])
    draw.line(((right, top + 1), (right, bottom)), fill=tones[LIGHT])


def hud(view, style, sheets):
    """HUD over a camera view, the numbers of the HUD figure in GDD 7.2."""
    image = view.copy()
    draw = ImageDraw.Draw(image)

    def put(left, top, width, height):
        image.alpha_composite(style.panel(width, height), (left, top))

    def bar(left, top, width, label, value, share):
        put(left, top, width, 26)
        draw.text((left + 5, top + 3), label, font=FONT, fill=TEXT)
        draw.text((left + width - 5, top + 3), value, font=FONT, fill=TEXT, anchor="ra")
        recess(draw, (left + 4, top + 16, left + width - 5, top + 21), style.tones)
        draw.rectangle((left + 5, top + 17, left + 4 + round((width - 10) * share), top + 20), fill=BAR)

    def field(left, top, width, label, value):
        put(left, top, width, SIZE + 4)
        draw.text((left + 5, top + 3), label, font=FONT, fill=TEXT)
        draw.text((left + width - 5, top + 3), value, font=FONT, fill=TEXT, anchor="ra")

    def slot(left, top, width, icon, label, key="", end=None):
        """Panel with an icon on the left, a text after it and a key or another icon on the right, as in art/icons.py."""
        put(left, top, width, SIZE + 4)
        image.alpha_composite(icon, (left + 2, top + 2))
        draw.text((left + SIZE + 5, top + 3), label, font=FONT, fill=TEXT)
        if key:
            draw.text((left + width - 4, top + 3), key, font=FONT, fill=KEY, anchor="ra")
        if end:
            image.alpha_composite(end, (left + width - 4 - end.getbbox()[2], top + 2))

    # Top: health on the left, the basket left of the middle and the carriers right of it, as in the game
    bar(4, 4, 120, "Zdravie", "80", 0.8)
    bar(198, 4, 120, "Kôš", "26/40", 26 / 40)
    on_trip, idle, _ = sheets["CarrierIcon"]
    up, down = sheets["ArrowIcon"]
    for column, (icon, label, direction) in enumerate(((idle, "voľný", None), (on_trip, "12 s", up), (on_trip, "5 s", down))):
        slot(322 + column * 64, 4, 60, icon, label, end=direction)

    # Right: money and depth, under them the contracts, the first one can be completed
    slot(556, 4, 80, sheets["CoinIcon"][0], "260")
    field(556, 26, 80, "Hĺbka", "82")
    contracts = (
        (("Striebro", 5, 5), ("Železo", 10, 10), ("Žula", 20, 20)),
        (("Zlato", 4, 10), ("Striebro", 5, 5)),
        (("Diamant", 0, 5),),
    )
    # Every contract has room for 3 items, so the panel keeps its size
    height = 37
    put(536, 50, 100, 18 + len(contracts) * (height + 3) + 1)
    draw.text((541, 53), "Zákazky", font=FONT, fill=TEXT)
    for index, items in enumerate(contracts):
        top = 68 + index * (height + 3)
        completable = all(have >= need for _, have, need in items)
        recess(draw, (540, top, 631, top + height - 1), style.tones, HIGHLIGHT if completable else None)
        for line, (name, have, need) in enumerate(items):
            draw.text((544, top + 2 + line * 11), name, font=FONT, fill=TEXT)
            draw.text((628, top + 2 + line * 11), f"{have}/{need}", font=FONT, fill=TEXT, anchor="ra")

    # Bottom: supplies with their keys in the middle, the support is placed by the right mouse button
    supplies = (("TorchIcon", "5", "F"), ("SupportIcon", "8", ""), ("LadderIcon", "14", "R"), ("FirstAidKitIcon", "1", "Q"))
    for column, (name, count, key) in enumerate(supplies):
        slot(170 + column * 76, VIEW[1] - 4 - SIZE - 4, 72, sheets[name][0], count, key)
    return image


def surface():
    """Camera view at the buildings with the miner, the same as in the preview of art/background.py."""
    feet = 19 * SIZE + SIZE / 2
    pose = miner.POSES["Idle"][0]
    figure = [(miner.legs(pose), feet - miner.CELL / 2), (miner.body(pose, 1), feet - miner.CELL / 2)]
    camera = background.camera_at(feet)
    front = background.world_front(buildings.build())
    return background.view(background.build(), front, camera, 0, figure, camera * background.SCROLL["Birds"] + 420, [])


def mine():
    """Camera view on the miner of the GDD key image, cells past the edge of its slice are darkness."""
    scaled = key_image.scene()
    world = scaled.resize((scaled.width // key_image.SCALE, scaled.height // key_image.SCALE), Image.NEAREST)
    column, depth = key_image.MINER_CELL
    # The middle of the view is a block above the miner's feet (CameraFollow)
    left = column * SIZE + SIZE // 2 - VIEW[0] // 2
    top = (key_image.SKY_ROWS + depth) * SIZE - VIEW[1] // 2
    image = Image.new("RGBA", VIEW)
    darkness = blocks.build_darkness()
    for row in range(top // SIZE, (top + VIEW[1]) // SIZE + 1):
        for cell in range(left // SIZE, (left + VIEW[0]) // SIZE + 1):
            background.place(image, darkness[(cell * 3 + row * 5) % blocks.VARIANTS], cell * SIZE - left, row * SIZE - top)
    background.place(image, world, -left, -top)
    return image


def preview():
    """Every style in a row, the surface and the mine side by side, at twice the game's pixels."""
    sheets = icons.build()
    views = (surface(), mine())
    label_font = ImageFont.load_default(14)
    gap, label_height = 16, 24
    width, height = VIEW[0] * SCALE, VIEW[1] * SCALE
    result = Image.new(
        "RGB",
        (len(views) * (width + gap) + gap, gap + len(STYLES) * (label_height + height + gap)),
        (24, 22, 26)
    )
    draw = ImageDraw.Draw(result)
    for row, style in enumerate(STYLES):
        top = gap + row * (label_height + height + gap)
        draw.text((gap, top + 2), style.name, font=label_font, fill=TEXT)
        for column, view in enumerate(views):
            frame = hud(view, style, sheets).resize((width, height), Image.NEAREST).convert("RGB")
            result.paste(frame, (gap + column * (width + gap), top + label_height))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "hud.png")


if __name__ == "__main__":
    preview()
