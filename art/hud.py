"""
Sketch of the HUD in Meine Mine: one layout with the panels of art/ui.py, over the surface and in the mine.

Run from the repo root: python art/hud.py
Only a preview, the panels are tiled from the sprite the way Unity draws it.
The layout is the HUD of the game with what game.md 9 adds: carriers next to the basket, depth under the money, the torch.
The preview goes to art/previews/hud.png: the surface on the left and the mine on the right, at 2x.
"""
from PIL import Image, ImageDraw, ImageFont

import background
import blocks
import buildings
import icons
import key_image
import miner
import palette
import sprites
import ui
from palette import BASE, DARKEST, LIGHT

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


def recess(draw, box, border=None):
    """Box sunk into a panel: shaded top and left edge, lit bottom and right edge, or a border all round."""
    left, top, right, bottom = box
    draw.rectangle(box, fill=ui.WOOD[DARKEST])
    if border:
        draw.rectangle(box, outline=border)
        return
    draw.line(((left, top), (right, top)), fill=OUTLINE)
    draw.line(((left, top), (left, bottom)), fill=OUTLINE)
    draw.line(((left + 1, bottom), (right, bottom)), fill=ui.WOOD[LIGHT])
    draw.line(((right, top + 1), (right, bottom)), fill=ui.WOOD[LIGHT])


def hud(view, sheets):
    """HUD over a camera view, the numbers of the HUD figure in GDD 7.2."""
    image = view.copy()
    draw = ImageDraw.Draw(image)

    def put(left, top, width, height):
        image.alpha_composite(ui.panel(width, height), (left, top))

    def bar(left, top, width, label, value, share):
        put(left, top, width, 26)
        draw.text((left + 5, top + 3), label, font=FONT, fill=TEXT)
        draw.text((left + width - 5, top + 3), value, font=FONT, fill=TEXT, anchor="ra")
        recess(draw, (left + 4, top + 16, left + width - 5, top + 21))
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
        recess(draw, (540, top, 631, top + height - 1), HIGHLIGHT if completable else None)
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
    """The surface and the mine side by side, at twice the game's pixels."""
    sheets = icons.build()
    views = (surface(), mine())
    gap = 16
    width, height = VIEW[0] * SCALE, VIEW[1] * SCALE
    result = Image.new("RGB", (len(views) * (width + gap) + gap, height + 2 * gap), (24, 22, 26))
    for column, view in enumerate(views):
        frame = hud(view, sheets).resize((width, height), Image.NEAREST).convert("RGB")
        result.paste(frame, (gap + column * (width + gap), gap))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "hud.png")


if __name__ == "__main__":
    preview()
