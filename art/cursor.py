"""
Cursor of Meine Mine: the frame of the cell under the mouse and the pointer that replaces the Windows arrow, with a preview.

Run from the repo root: python art/cursor.py
The frame is 16 x 16 px and white, CursorView tints it and turns it red for a moment after a rejected action (GDD 3.2).
Pointer and CursorFrame go to MeineMine/Assets/Sprites/Cursor/, one frame each.
The pointer is a texture for Cursor.SetCursor, PointerView enlarges it.
The preview goes to art/previews/cursor.png: every pointer size on a screen and in the game, at the game's 3x scale.
"""
from PIL import Image, ImageDraw, ImageFont

import blocks
import miner
import palette
import sprites

SIZE = sprites.SIZE
SPRITES = sprites.SPRITES / "Cursor"

# W is white for the tint of the frame, O the dark outline of the miner, a dot stays transparent
COLORS = {"W": (255, 255, 255, 255), "O": miner.OUTLINE}

# Pointer sizes compared in the preview (TODO H), the tip in the top left corner is the pixel that points
POINTERS = {
    "M 6 x 9": (
        "O.....",
        "OO....",
        "OWO...",
        "OWWO..",
        "OWWWO.",
        "OWWWWO",
        "OWWOOO",
        "OWO...",
        "OO....",
    ),
    "L 7 x 10": (
        "O......",
        "OO.....",
        "OWO....",
        "OWWO...",
        "OWWWO..",
        "OWWWWO.",
        "OWWWWWO",
        "OWWOOOO",
        "OWO....",
        "OO.....",
    ),
}
POINTER = POINTERS["M 6 x 9"]

# White on the edge of the cell, a dark ring inside it keeps the frame visible on light rock and on the sky
FRAME = (
    "WWWWWWWWWWWWWWWW",
    "WOOOOOOOOOOOOOOW",
) + ("WO............OW",) * 12 + (
    "WOOOOOOOOOOOOOOW",
    "WWWWWWWWWWWWWWWW",
)


def save():
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, rows in (("Pointer", POINTER), ("CursorFrame", FRAME)):
        sprites.save_sprite(miner.template_image(rows, COLORS), SPRITES / f"{name}.png")


def backgrounds():
    """Patches of 3 x 3 cells the pointer lies over, a screen of the game and the game behind it."""
    rocks = blocks.build()
    darkness = blocks.build_darkness()
    sky = Image.new("RGBA", (SIZE, SIZE), palette.hex_to_rgb(palette.SKY) + (255,))
    # Stand-ins for the window and the button of the screens, until they are drawn (TODO V)
    window = Image.new("RGBA", (3 * SIZE, 3 * SIZE), (46, 40, 38, 255))
    button = window.copy()
    ImageDraw.Draw(button).rectangle((4, 14, 3 * SIZE - 5, 3 * SIZE - 15), fill=(120, 104, 92, 255), outline=miner.OUTLINE)

    def cells(tile_at):
        patch = Image.new("RGBA", (3 * SIZE, 3 * SIZE))
        for y in range(3):
            for x in range(3):
                patch.alpha_composite(tile_at(x, y), (x * SIZE, y * SIZE))
        return patch

    # The middle cell is framed by the cursor, so the pointer can be compared with a block
    framed = cells(lambda x, y: rocks["Soil"][0][(x + y) % blocks.VARIANTS])
    framed.alpha_composite(miner.template_image(FRAME, COLORS), (SIZE, SIZE))
    return {
        "window": window,
        "button": button,
        "block in frame": framed,
        "sky": cells(lambda x, y: sky),
        "limestone": cells(lambda x, y: rocks["Limestone"][0][(x + y) % blocks.VARIANTS]),
        "granite": cells(lambda x, y: rocks["Granite"][0][(x + y) % blocks.VARIANTS]),
        "darkness": cells(lambda x, y: darkness[(x + y) % blocks.VARIANTS]),
    }


def preview():
    """Every pointer size over every background, at the game's 3x scale."""
    scale = 3
    patch_size = 3 * SIZE * scale
    gap = 8
    label_width = 120
    font = ImageFont.load_default(14)
    background = (24, 22, 26)
    patches = backgrounds()
    image = Image.new(
        "RGB",
        (label_width + len(patches) * (patch_size + gap), 40 + len(POINTERS) * (patch_size + gap)),
        background
    )
    draw = ImageDraw.Draw(image)
    for column, name in enumerate(patches):
        draw.text((label_width + column * (patch_size + gap), 12), name, font=font, fill=(160, 152, 140))
    for row, (name, rows) in enumerate(POINTERS.items()):
        top = 40 + row * (patch_size + gap)
        draw.text((16, top + patch_size // 2 - 8), name, font=font, fill=(220, 214, 204))
        pointer = miner.template_image(rows, COLORS)
        for column, patch in enumerate(patches.values()):
            combined = patch.copy()
            # The tip points into the middle of the patch
            combined.alpha_composite(pointer, (3 * SIZE // 2, 3 * SIZE // 2))
            image.paste(combined.resize((patch_size, patch_size), Image.NEAREST), (label_width + column * (patch_size + gap), top))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    image.save(sprites.PREVIEWS / "cursor.png")


if __name__ == "__main__":
    save()
    preview()
