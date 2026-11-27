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
import sprites
import ui

SIZE = sprites.SIZE
VIEW = background.VIEW
SCALE = 2
FONT = ImageFont.truetype(str(icons.FONT), 12.5)

# Colours outside the GDD palette are picked for the HUD here (assets.md 2)
TEXT = (220, 214, 204, 255)
KEY = (160, 152, 140, 255)
# Bars stay white as in the game, red is for warnings only
BAR = TEXT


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
        image.alpha_composite(ui.recess("Normal", width - 8, 6), (left + 4, top + 16))
        draw.rectangle((left + 5, top + 17, left + 4 + round((width - 10) * share), top + 20), fill=BAR)

    def field(left, top, width, label, value):
        """Panel with a label on the left, a word or an icon, and the value on the right."""
        put(left, top, width, SIZE + 4)
        if isinstance(label, str):
            draw.text((left + 5, top + 3), label, font=FONT, fill=TEXT)
        else:
            image.alpha_composite(label, (left + 2, top + 2))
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

    # Top: health on the left, the basket right after it and the carriers after the basket
    # A row of 4 carriers ends in the middle of the screen, before the money (game.md 9)
    bar(4, 4, 120, "Zdravie", "80", 0.8)
    bar(128, 4, 120, "Kôš", "26/40", 26 / 40)
    on_trip, idle, _ = sheets["CarrierIcon"]
    up, down = sheets["ArrowIcon"]
    for column, (icon, label, direction) in enumerate(((idle, "voľný", None), (on_trip, "12 s", up), (on_trip, "5 s", down))):
        slot(252 + column * 64, 4, 60, icon, label, end=direction)

    # Right: money and depth, under them the contracts, the first one can be completed
    # The coin is the label of the money, its sum ends on the same edge as the depth and the contracts (game.md 9)
    field(556, 4, 80, sheets["CoinIcon"][0], "260")
    field(556, 28, 80, "Hĺbka", "82")
    contracts = (
        (("Striebro", 5, 5), ("Železo", 10, 10), ("Žula", 20, 20)),
        (("Zlato", 4, 10), ("Striebro", 5, 5)),
        (("Diamant", 0, 5),),
    )
    # Every contract has room for 3 items, so the panel keeps its size
    height = 37
    put(536, 52, 100, 18 + len(contracts) * (height + 3) + 1)
    draw.text((541, 55), "Zákazky", font=FONT, fill=TEXT)
    for index, items in enumerate(contracts):
        top = 70 + index * (height + 3)
        completable = all(have >= need for _, have, need in items)
        image.alpha_composite(ui.recess("Highlighted" if completable else "Normal", 92, height), (540, top))
        for line, (name, have, need) in enumerate(items):
            draw.text((544, top + 2 + line * 11), name, font=FONT, fill=TEXT)
            draw.text((628, top + 2 + line * 11), f"{have}/{need}", font=FONT, fill=TEXT, anchor="ra")

    # Bottom: supplies with their keys in the middle, the support is placed by the right mouse button
    supplies = (
        ("TorchIcon", "5", "F", None),
        ("SupportIcon", "8", "", icons.tinted(sheets["MouseIcon"][0], KEY)),
        ("LadderIcon", "14", "R", None),
        ("FirstAidKitIcon", "1", "Q", None),
    )
    for column, (name, count, key, end) in enumerate(supplies):
        slot(170 + column * 76, VIEW[1] - 4 - SIZE - 4, 72, sheets[name][0], count, key, end)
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
