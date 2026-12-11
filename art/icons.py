"""
Icons of Meine Mine for the HUD and the shop and the icon of the game, with a preview.

Run from the repo root: python art/icons.py
Every icon is 16 x 16 px and shown at the scale of the game like the font, a pixel of an icon is a pixel of the game.
HUD: coin, carrier on a trip, idle and idle without a route, arrows of its direction, support, torch, ladder, first aid kit.
The mouse with its right button lit stands for the key of the support.
Shop: a frame for every tier of the pickaxe, lamp and basket, the carrier on a trip from the HUD, a bandage for the treatment.
Support, torch and ladder come from the sprites of art/supplies.py, the pickaxe from its template in art/miner.py.
Sheets go to MeineMine/Assets/Sprites/Icons/, frames side by side, tiers from the first.
The game icon is a pickaxe of 32 x 32 px, enlarged to GameIcon.png in the same folder for the taskbar and the window of Windows.
The preview goes to art/previews/icons.png: every icon, the game icon, then the HUD at the game's 3x scale.
The shop is in art/screens.py.
"""
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont

import blocks
import miner
import palette
import sprites
import supplies
import ui
from palette import BASE, DARK, LIGHT, LIGHTEST

SIZE = sprites.SIZE
SPRITES = sprites.SPRITES / "Icons"

# Colors outside the GDD palette are picked for the icons here.
# Red belongs to warnings in the HUD, so the first aid kit is green with a white cross.
OUTLINE = miner.OUTLINE
COIN = palette.ramp("E8B23A")
FIRST_AID = palette.ramp("2F8F4E")
CROSS = (240, 236, 226, 255)
CAP = palette.ramp("6A5A4A")
JACKET = palette.ramp("707A4A")
PANTS = palette.ramp("5A5A62")
WOOD = palette.ramp(palette.WOOD)
WARNING = palette.ramp(palette.WARNING)
STRIP = palette.ramp("D49A66")
PAD = palette.ramp("EFE3CC")
STEEL = palette.ramp("C6CED8")
CHERRY = palette.ramp("9A4A33")
# Taskbars of Windows in the dark and the light theme
TASKBARS = ((32, 32, 32), (243, 243, 243))

# Letters of the carrier as a ramp and its tone, Z is the leather strap, digits are tones of the wicker basket and x, n, g its ore
CARRIER_MARKS = {
    "C": (CAP, BASE),
    "c": (CAP, LIGHT),
    "H": (miner.HAIR, BASE),
    "S": (miner.SKIN, BASE),
    "s": (miner.SKIN, DARK),
    "J": (JACKET, BASE),
    "j": (JACKET, DARK),
    "B": (PANTS, BASE),
    "T": (miner.BOOTS, BASE),
    "Z": (miner.BOOTS, DARK),
    "x": (palette.ramp(palette.COAL), LIGHT),
    "n": (palette.ramp(palette.IRON), BASE),
    "g": (palette.ramp(palette.GOLD), BASE),
    **{str(tone): (WOOD, tone) for tone in range(5)},
}

# Walks to the right with a basket of ore on the back, the basket reaches over the head and a strap goes over the shoulder.
# A cloth cap instead of the helmet tells the carrier from the miner.
CARRIER = (
    "..OOOO..........",
    ".OnxgnO.........",
    ".O4344O..OOOO...",
    ".O2222O.OccccO..",
    ".O3232O.OCCCCCCO",
    ".O2323OOHSSSSO..",
    ".O3232OOHSSESO..",
    ".O2323OOHSSSSSO.",
    ".O3232OOOssssO..",
    "..O323OjZJJJO...",
    "..O232OZjJJJsO..",
    "..O323OZjJJJsO..",
    "...OOOOOBBBBOO..",
    ".......OBBOOBBO.",
    "......OTTO.OTTO.",
    "......OOOO.OOOO.",
)

# Idle carrier without the basket, the figure stays where it is on a trip -> it does not jump when the frame changes
CARRIER_IDLE = (
    "................",
    "................",
    ".........OOOO...",
    "........OccccO..",
    "........OCCCCCCO",
    ".......OHSSSSO..",
    ".......OHSSESO..",
    ".......OHSSSSSO.",
    ".......OOssssO..",
    "......OjJJJJO...",
    "......OjJJJJsO..",
    "......OjJJJJsO..",
    ".......OBBBBOO..",
    ".......OBBOOBBO.",
    "......OTTO.OTTO.",
    "......OOOO.OOOO.",
)

# Green case with a handle, the bottom row a tone darker
FIRST_AID_KIT = (
    "................",
    "................",
    ".....OOOOOO.....",
    ".....O....O.....",
    ".OOOOOOOOOOOOOO.",
    ".O333333333333O.",
    ".O22222WW22222O.",
    ".O22222WW22222O.",
    ".O222WWWWWW222O.",
    ".O222WWWWWW222O.",
    ".O22222WW22222O.",
    ".O22222WW22222O.",
    ".O111111111111O.",
    ".OOOOOOOOOOOOOO.",
    "................",
    "................",
)

# Adhesive bandage of the treatment from the bottom left to the top right, lit from the top left.
# Digits are tones of the strip and 0 its holes, a, b and c the dark, base and light tone of the pad in the middle.
# The cross belongs to the first aid kit and a heart would be red like the warnings.
BANDAGE = (
    "................",
    "..........OOO...",
    ".........O332O..",
    "........O33222O.",
    ".......O332201O.",
    "......Occ22011O.",
    ".....Occbb211O..",
    "....Occbbba1O...",
    "...O3cbbbaaO....",
    "..O332bbaaO.....",
    ".O33022aaO......",
    ".O302211O.......",
    ".O22211O........",
    "..O211O.........",
    "...OOO..........",
    "................",
)
BANDAGE_MARKS = {"a": (PAD, DARK), "b": (PAD, BASE), "c": (PAD, LIGHT), **{str(tone): (STRIP, tone) for tone in range(4)}}

# Direction of a carrier before the countdown, drawn up and turned for down.
# White with strokes of 1 px like a letter of the font, Unity tints it to the color of the text.
ARROW = (
    "...W...",
    "..WWW..",
    ".W.W.W.",
    "W..W..W",
    "...W...",
    "...W...",
    "...W...",
)

# Mouse with its right button lit, the key of the support that is placed by the right button.
# The cable makes it taller than a letter, a mouse as small as a letter read as a zero.
# White like the arrow, Unity tints it to the color of the keys.
MOUSE = (
    "..W....",
    "...W...",
    ".WWWWW.",
    "W..WWWW",
    "W..WWWW",
    "WWWWWWW",
    "W.....W",
    "W.....W",
    "W.....W",
    ".WWWWW.",
)

# Lamp seen from the side, the body, a bezel and the lens L the light comes out of
LAMP_HOUSING = (
    ".....OOO",
    ".OOOOO4L",
    "O3333O3L",
    "O2222O3L",
    "O2222O2L",
    "O1111O2L",
    ".OOOOO1L",
    ".....OOO",
)


class LampTier(NamedTuple):
    light: str
    beam: int  # columns of light in front of the lens


# A better lamp lights further, the 3rd is electric and white (GDD 5.2)
LAMPS = {
    1: LampTier(palette.LAMP, 2),
    2: LampTier(palette.LAMP, 4),
    3: LampTier(palette.ELECTRIC_LAMP, 6),
}

# Game icon: a pickaxe across the icon with a polished steel head and a cherry handle, lit from the top left.
# Drawn at 32 px, the taskbar of Windows at 125 % shows 30 px and a 16 px icon there would have coarse pixels.
# Digits are tones of the steel and letters a to e tones of the cherry, both from the darkest.
# The handle is equally thick all along like on a real pickaxe, the socket around it is the steel in shade.
GAME_ICON = (
    "................................",
    "................................",
    ".......OOOOOOO..................",
    "......O4344443OOO...............",
    ".......OO00022343OO.............",
    ".........OOO0012243OO...........",
    "............OO0012243OO.........",
    "..............OO01222O4O........",
    "................O002O421O.......",
    ".................OOO42100O......",
    "..................O42100OO......",
    "..................OO100O22O.....",
    ".................OecO0O221O.....",
    "................OecaOOO3221O....",
    "...............OebaO..O2221O....",
    "..............OecaO....O2211O...",
    ".............OecaO......O321O...",
    "............OecaO.......O220O...",
    "...........OecaO.........O311O..",
    "..........OebaO..........O220O..",
    ".........OecaO............O30O..",
    "........OecaO.............O30O..",
    ".......OecaO..............O30O..",
    "......OebaO................O1O..",
    ".....OecaO.................O0O..",
    "....OecaO...................O...",
    "...OecaO........................",
    "..OecaO.........................",
    "..ObaO..........................",
    "...OO...........................",
    "................................",
    "................................",
)
GAME_ICON_MARKS = {**{str(tone): (STEEL, tone) for tone in range(5)}, **{"abcde"[tone]: (CHERRY, tone) for tone in range(5)}}
# Unity scales the icon down to every size of Windows, 256 px is the largest one
GAME_ICON_SCALE = 8

# Width of the body under the rim, height of the basket and of the heap of ore over it, a bigger basket carries more
BASKETS = {1: (8, 9, 3), 2: (10, 10, 4), 3: (12, 11, 5)}

# Ores in the heap of the basket, coal twice as often as the others
ORES = (palette.COAL, palette.IRON, palette.COAL, palette.GOLD)

# Rows of the round coin from the top
COIN_ROWS = (4, 8, 10, 10, 12, 12, 12, 12, 10, 10, 8, 4)


def colors_of(marks):
    """Colors of a template from its marks {letter: (ramp, tone)}, O and E in the outline."""
    return {"O": OUTLINE, "E": OUTLINE} | {mark: ramp[tone] for mark, (ramp, tone) in marks.items()}


def inside(cells):
    """Cells whose four neighbors are cells too."""
    return {(x, y) for x, y in cells if {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)} <= cells}


def centered(image):
    """Image in the middle of an icon."""
    icon = Image.new("RGBA", (SIZE, SIZE))
    icon.alpha_composite(image, ((SIZE - image.width) // 2, (SIZE - image.height) // 2))
    return icon


def coin():
    """Round coin with a rim, lit from the top left, and a ring stamped into its face."""
    size = max(COIN_ROWS)
    face = {(x, y) for y, width in enumerate(COIN_ROWS) for x in range((size - width) // 2, (size + width) // 2)}
    rim = inside(face)
    field = inside(rim)
    stamp = field - inside(inside(field))
    image = Image.new("RGBA", (size, size))
    for x, y in face:
        # The diagonal through the middle splits the lit half from the shaded one
        lit = x + y < size - 1
        if (x, y) not in rim:
            color = OUTLINE
        elif (x, y) not in field:
            color = COIN[LIGHTEST if lit else DARK]
        elif (x, y) not in stamp:
            color = COIN[BASE]
        else:
            # A stamped ring is shaded the other way around than the rim that stands out
            color = COIN[DARK if lit else LIGHT]
        image.putpixel((x, y), color)
    return centered(image)


def carriers():
    """Carrier on a trip with the basket, idle without it and idle crossed out when no route leads to the miner."""
    idle = miner.template_image(CARRIER_IDLE, colors_of(CARRIER_MARKS))
    return [miner.template_image(CARRIER, colors_of(CARRIER_MARKS)), idle, crossed(idle)]


def crossed(icon):
    """Icon crossed out from the top left to the bottom right in the red of warnings."""
    image = icon.copy()
    for y in range(1, SIZE - 1):
        for x in range(1, SIZE - 1):
            if x - y in (0, 1):
                image.putpixel((x, y), WARNING[BASE])
            elif x - y in (-1, 2):
                image.putpixel((x, y), OUTLINE)
    return image


def arrows():
    """Arrow up to the warehouse and down back to the miner, as tall as a capital letter of the font."""
    return [centered(miner.template_image(rows, {"W": (255, 255, 255, 255)})) for rows in (ARROW, ARROW[::-1])]


def mouse():
    return centered(miner.template_image(MOUSE, {"W": (255, 255, 255, 255)}))


def tinted(icon, color):
    """White icon in a color, the way Unity tints it."""
    image = Image.new("RGBA", icon.size, color)
    image.putalpha(icon.getchannel("A"))
    return image


def support():
    """Support 1 block tall, the bottom block of its 3 blocks tall frame."""
    return supplies.support(1).crop((0, 2 * SIZE, SIZE, 3 * SIZE))


def torch():
    return supplies.torch(supplies.FLAMES[0])


def ladder():
    """Ladder with its rungs in the middle of the icon, outlined under each rung and at the ends of the rails."""
    rails_end = ".OOOO......OOOO."
    rung_bottom = ".O32OOOOOOOO32O."
    # Shifted by 2 rows, the rungs move from the bottom edge into the icon
    rows = list(supplies.LADDER[2:] + supplies.LADDER[:2])
    rows[0] = rows[-1] = rails_end
    rows[6] = rows[14] = rung_bottom
    return miner.template_image(rows, supplies.COLORS)


def first_aid_kit():
    return miner.template_image(FIRST_AID_KIT, {"O": OUTLINE, "W": CROSS} | {str(tone): FIRST_AID[tone] for tone in range(5)})


def bandage():
    return miner.template_image(BANDAGE, colors_of(BANDAGE_MARKS))


def pickaxe(tier):
    """Template of the pickaxe in the miner's hand, upright."""
    template = miner.PICKAXES[tier]
    return centered(miner.template_image(template.rows, miner.pickaxe_colors(template)))


def lamp(tier):
    """Lamp from the side with a cone of light, the light darkens from the lens towards its end."""
    light, beam = LAMPS[tier]
    light_ramp = palette.ramp(light)
    # The body has the metal of the pickaxe of the same tier
    metal = palette.ramp(miner.PICKAXES[tier].metal)
    colors = {"O": OUTLINE, "L": light_ramp[LIGHTEST]} | {str(tone): color for tone, color in enumerate(metal)}
    housing = miner.template_image(LAMP_HOUSING, colors)
    image = Image.new("RGBA", (SIZE, SIZE))
    left, top = 1, (SIZE - housing.height) // 2
    image.alpha_composite(housing, (left, top))
    for step in range(beam):
        # The cone widens by a pixel up and down every 2 columns
        spread = step // 2
        tone = (LIGHTEST, LIGHT, BASE)[step * 3 // max(beam, 3)]
        for y in range(top + 1 - spread, top + housing.height - 1 + spread):
            image.putpixel((left + housing.width + step, y), light_ramp[tone])
    return image


def basket(tier):
    """Basket heaped with ore, a rim of twisted willow over a body narrowing to the bottom, the weave in the tones of wood."""
    width, height, heap = BASKETS[tier]
    image = Image.new("RGBA", (width + 2, heap + height))
    # Lumps of 2 x 2 px in a dome over the rim, every 2 rows a lump narrower on both sides
    lumps = {(x, y) for y in range(heap) for x in range(1 + 2 * ((heap - 1 - y) // 2), width + 1 - 2 * ((heap - 1 - y) // 2))}
    for x, y in lumps:
        ore = palette.ramp(ORES[(x // 2 * 3 + (heap - 1 - y) // 2 * 2 + tier) % len(ORES)])
        if not {(x - 1, y), (x + 1, y), (x, y - 1)} <= lumps:
            color = OUTLINE
        else:
            # A lump is lit on its top left pixel
            color = ore[LIGHT if x % 2 == 1 and y % 2 == heap % 2 else BASE]
        image.putpixel((x, y), color)
    # The rim stands out by a pixel on each side, its bottom outline is the top of the body
    cells = {(x, y) for y in range(3) for x in range(width + 2)}
    for y in range(2, height):
        # The body narrows by a pixel on each side in its lower half
        inset = 1 + (y - 2) * 2 // (height - 2)
        cells |= {(x, y) for x in range(inset, width + 2 - inset)}
    filled = inside(cells)
    for x, y in cells:
        if (x, y) not in filled or y == 2:
            color = OUTLINE
        elif y == 1:
            # Strands of the rim run slantwise
            color = WOOD[(LIGHTEST, LIGHT)[(x + y) // 2 % 2]]
        elif x % 3 == 1:
            # Upright stakes the willow is woven around
            color = WOOD[DARK]
        else:
            # Every 2 rows the willow goes over the stake it went under before
            color = WOOD[(LIGHT, BASE)[(x // 3 + y // 2) % 2]]
        image.putpixel((x, heap + y), color)
    return centered(image)


def game_icon():
    return miner.template_image(GAME_ICON, colors_of(GAME_ICON_MARKS))


def build():
    """Renders every sheet, returns {file name: frames}."""
    return {
        "CoinIcon": [coin()],
        "CarrierIcon": carriers(),
        "ArrowIcon": arrows(),
        "MouseIcon": [mouse()],
        "SupportIcon": [support()],
        "TorchIcon": [torch()],
        "LadderIcon": [ladder()],
        "FirstAidKitIcon": [first_aid_kit()],
        "TreatmentIcon": [bandage()],
        "PickaxeIcon": [pickaxe(tier) for tier in miner.PICKAXES],
        "LampIcon": [lamp(tier) for tier in LAMPS],
        "BasketIcon": [basket(tier) for tier in BASKETS],
    }


def save(sheets, icon):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, frames in sheets.items():
        sprites.save_sprite(sprites.sheet(frames), SPRITES / f"{name}.png")
    enlarged = icon.resize((icon.width * GAME_ICON_SCALE, icon.height * GAME_ICON_SCALE), Image.NEAREST)
    sprites.save_sprite(enlarged, SPRITES / "GameIcon.png")


def preview(sheets, icon):
    """Every icon enlarged, the game icon, then the HUD over the darkness at the game's 3x scale, with the font of the game."""
    scale = 6
    label_width = 170
    gap = 8
    background = sprites.PREVIEW_BACKGROUND
    label_font = ImageFont.load_default(14)

    cell = SIZE * scale
    catalog = Image.new("RGB", (label_width + 4 * (cell + gap), gap + len(sheets) * (cell + gap) + 2 * cell + gap), background)
    draw = ImageDraw.Draw(catalog)
    for row, (name, frames) in enumerate(sheets.items()):
        top = gap + row * (cell + gap)
        draw.text((16, top + cell // 2 - 8), name, font=label_font, fill=sprites.PREVIEW_LABEL)
        for column, frame in enumerate(frames):
            # An icon lies on the wood of the panel
            tile = Image.new("RGBA", (SIZE, SIZE), ui.WOOD[BASE])
            tile.alpha_composite(frame)
            catalog.paste(tile.resize((cell, cell), Image.NEAREST), (label_width + column * (cell + gap), top))
    # The game icon enlarged, then as drawn on a dark and a light taskbar
    top = gap + len(sheets) * (cell + gap)
    draw.text((16, top + cell - 8), "GameIcon", font=label_font, fill=sprites.PREVIEW_LABEL)
    enlarged = icon.resize((2 * cell, 2 * cell), Image.NEAREST)
    catalog.paste(enlarged, (label_width, top), enlarged)
    for index, taskbar in enumerate(TASKBARS):
        left = label_width + 2 * cell + gap + index * (cell + gap)
        draw.rectangle((left, top, left + cell - 1, top + cell - 1), fill=taskbar)
        catalog.paste(icon, (left + (cell - icon.width) // 2, top + (cell - icon.height) // 2), icon)

    game = Image.new("RGBA", (360, 68))
    darkness = blocks.build_darkness()
    for y in range(game.height // SIZE + 1):
        for x in range(game.width // SIZE + 1):
            game.paste(darkness[(x + y) % blocks.VARIANTS], (x * SIZE, y * SIZE))
    draw = ImageDraw.Draw(game)

    # HUD: carriers in the middle at the top, money on the right, supplies with their keys at the bottom
    # A carrier on a trip has the countdown after the icon and the direction on the right like the key of a supply
    on_trip, idle, no_route = sheets["CarrierIcon"]
    up, down = sheets["ArrowIcon"]
    carrier_slots = ((idle, "voľný", None), (on_trip, "12 s", up), (on_trip, "5 s", down), (no_route, "voľný", None))
    for column, (icon, label, direction) in enumerate(carrier_slots):
        ui.slot(game, 8 + column * 64, 8, 60, icon, label, end=direction)
    # The coin is the label of the money, its sum is on the right like the depth under it in the HUD
    ui.slot(game, 280, 8, 80, sheets["CoinIcon"][0], "")
    draw.text((280 + 80 - 5, 8 + 3), "260", font=ui.FONT, fill=ui.TEXT, anchor="ra")
    # The support is placed by the right mouse button, the mouse stands for its key in the color of the keys
    mouse_key = tinted(sheets["MouseIcon"][0], ui.KEY)
    supply_slots = (
        ("TorchIcon", "5", "F", None),
        ("SupportIcon", "8", "", mouse_key),
        ("LadderIcon", "14", "R", None),
        ("FirstAidKitIcon", "1", "Q", None),
    )
    for column, (name, count, key, end) in enumerate(supply_slots):
        ui.slot(game, 8 + column * 76, 40, 72, sheets[name][0], count, key, end)

    game = game.resize((game.width * 3, game.height * 3), Image.NEAREST).convert("RGB")
    result = Image.new("RGB", (max(catalog.width, game.width + 2 * gap), catalog.height + game.height + gap), background)
    result.paste(catalog, (0, 0))
    result.paste(game, (gap, catalog.height))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "icons.png")


if __name__ == "__main__":
    built = build()
    pickaxe_icon = game_icon()
    save(built, pickaxe_icon)
    preview(built, pickaxe_icon)
