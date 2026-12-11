"""
Supply sprites of Meine Mine: ladder, support and torch, with a preview.

Run from the repo root: python art/supplies.py
Supplies stand on the back wall of a dug cell and are drawn from letter templates with the outline of the miner.
Sheets go to MeineMine/Assets/Sprites/Supplies/, frames side by side.
Ladder is one 16 x 16 frame that repeats upwards.
Support has a 16 x 48 frame for each height of 1 to 3 blocks, standing at the bottom of the frame.
Torch has 4 frames of its flame.
The preview goes to art/previews/supplies.png, a GIF of the flame next to it.
"""
from PIL import Image, ImageDraw, ImageFont

import blocks
import miner
import palette
import sprites
from palette import BASE, DARK, LIGHT, LIGHTEST

SIZE = sprites.SIZE
SPRITES = sprites.SPRITES / "Supplies"

# Color outside the GDD palette, picked for the torch bracket here
BRACKET = palette.ramp("6B6870")
FLAME = palette.ramp(palette.TORCH)
GLOW = palette.ramp(palette.LAMP)

# Letters of the templates, digits are tones of the wood ramp and a dot stays transparent
COLORS = {
    "O": miner.OUTLINE,
    **{str(tone): color for tone, color in enumerate(palette.ramp(palette.WOOD))},
    "m": BRACKET[DARK],
    "M": BRACKET[BASE],
    "n": BRACKET[LIGHT],
    "r": FLAME[DARK],
    "f": FLAME[BASE],
    "y": FLAME[LIGHTEST],
    "w": GLOW[LIGHTEST],
}

# Two rails and a rung every 8 px, so the ladder goes on seamlessly in the cell above
LADDER = (
    ".O32O......O32O.",
    ".O32O......O32O.",
    ".O32O......O32O.",
    ".O32O......O32O.",
    ".O32O......O32O.",
    ".O32OOOOOOOO32O.",
    ".O323333333332O.",
    ".O321111111132O.",
) * 2

# Cap beam across the whole cell under the ceiling, a post and a foot on the floor
SUPPORT_CAP = (
    "OOOOOOOOOOOOOOOO",
    "O33333333333333O",
    "O22222222222222O",
    "OOOOOO3221OOOOOO",
)
SUPPORT_POST = ".....O3221O....."
SUPPORT_KNOT = ".....O3201O....."
SUPPORT_FOOT = (
    "...OOO3221OOO...",
    "...O33222211O...",
    "...OOOOOOOOOO...",
)

# Burning head, a bracket on the wall and the rest of the stick under it
TORCH_STICK = (
    "......O10O......",
    "......O32O......",
    "......O32O......",
    ".....OnMMmO.....",
    ".....OmmmmO.....",
    "......O32O......",
    "......O32O......",
    "......O21O......",
    "......OOOO......",
)
# Flame over the head, the tip sways from side to side, w is the hottest core
FLAMES = (
    (
        "................",
        "........r.......",
        ".......rf.......",
        ".......fyr......",
        "......rywf......",
        "......fwwf......",
        "......ryyr......",
    ),
    (
        "................",
        ".........r......",
        "........fr......",
        ".......ryf......",
        "......rfwy......",
        "......fwwf......",
        "......ryyr......",
    ),
    (
        "................",
        "................",
        ".......r........",
        "......rfr.......",
        "......fyyr......",
        ".....rfwwf......",
        "......ryyr......",
    ),
    (
        "................",
        "......r.........",
        "......rf........",
        "......fyr.......",
        "......ywfr......",
        "......fwwf......",
        "......ryyr......",
    ),
)


def ladder():
    return miner.template_image(LADDER, COLORS)


def support(height):
    """Support as tall as height blocks, at the bottom of a frame 3 blocks tall."""
    post_rows = height * SIZE - len(SUPPORT_CAP) - len(SUPPORT_FOOT)
    rows = SUPPORT_CAP + tuple(SUPPORT_KNOT if row % 11 == 5 else SUPPORT_POST for row in range(post_rows)) + SUPPORT_FOOT
    frame = Image.new("RGBA", (SIZE, 3 * SIZE))
    frame.alpha_composite(miner.template_image(rows, COLORS), (0, (3 - height) * SIZE))
    return frame


def torch(flame):
    return miner.template_image(flame + TORCH_STICK, COLORS)


def build():
    """Renders every sheet, returns {file name: frames}."""
    return {
        "Ladder": [ladder()],
        "Support": [support(height) for height in (1, 2, 3)],
        "Torch": [torch(flame) for flame in FLAMES],
    }


def save(sheets):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, frames in sheets.items():
        sprites.save_sprite(sprites.sheet(frames), SPRITES / f"{name}.png")


def preview(sheets, rocks):
    """Every frame on a back wall, then a soil tunnel with a ladder shaft, supports, torches and the miner at the game's 3x scale."""
    scale = 6
    label_width = 150
    font = ImageFont.load_default(14)
    background = sprites.PREVIEW_BACKGROUND
    tiles, walls = rocks["Soil"]

    def on_wall(frame):
        """Frame over back wall tiles of the same size."""
        image = Image.new("RGBA", frame.size)
        for y in range(frame.height // SIZE):
            image.paste(walls[y % blocks.VARIANTS], (0, y * SIZE))
        image.alpha_composite(frame)
        return image

    heights = [max(frame.height for frame in frames) * scale for frames in sheets.values()]
    catalog = Image.new("RGB", (label_width + 4 * (SIZE * scale + 8), 16 + sum(height + 12 for height in heights)), background)
    draw = ImageDraw.Draw(catalog)
    top = 16
    for (name, frames), height in zip(sheets.items(), heights):
        draw.text((16, top + height // 2 - 8), name, font=font, fill=sprites.PREVIEW_LABEL)
        for column, frame in enumerate(frames):
            big = on_wall(frame).resize((frame.width * scale, frame.height * scale), Image.NEAREST)
            catalog.paste(big, (label_width + column * (SIZE * scale + 8), top + height - big.height))
        top += height + 12

    # Tunnel 2 blocks tall in soil, a shaft with a ladder above it, a room 3 blocks tall and a pocket 1 block tall
    columns, rows = 20, 8
    dug = {(x, y) for x in range(1, 19) for y in (5, 6)}
    dug |= {(3, y) for y in range(1, 5)} | {(x, 4) for x in range(9, 12)} | {(16, 2)}
    scene = Image.new("RGBA", (columns * SIZE, rows * SIZE))
    for y in range(rows):
        for x in range(columns):
            scene.paste((walls if (x, y) in dug else tiles)[(x + y) % blocks.VARIANTS], (x * SIZE, y * SIZE))
    ladder_frame, (low, middle, high), torch_frames = sheets["Ladder"][0], sheets["Support"], sheets["Torch"]
    for y in range(1, 7):
        scene.alpha_composite(ladder_frame, (3 * SIZE, y * SIZE))
    # A support frame is 3 blocks tall and stands at its bottom, so its top left corner is 2 blocks above its floor cell
    for support_frame, (x, floor) in ((low, (16, 2)), (middle, (6, 6)), (middle, (14, 6)), (high, (10, 6))):
        scene.alpha_composite(support_frame, (x * SIZE, (floor - 2) * SIZE))
    for x, y in ((8, 5), (12, 5), (3, 1)):
        scene.alpha_composite(torch_frames[0], (x * SIZE, y * SIZE))
    # Miner cells are 48 px wide with the feet at the bottom center, so a cell starts a block left of its column
    for legs, body, (x, floor) in (
        (miner.climbing_legs(0), miner.climbing_body(0, 1), (3, 3)),
        (miner.legs(miner.POSES["Idle"][0]), miner.body(miner.POSES["Idle"][0], 1), (16, 6)),
    ):
        scene.alpha_composite(legs, ((x - 1) * SIZE, (floor - 2) * SIZE))
        scene.alpha_composite(body, ((x - 1) * SIZE, (floor - 2) * SIZE))
    scene = scene.resize((scene.width * 3, scene.height * 3), Image.NEAREST).convert("RGB")

    result = Image.new("RGB", (max(catalog.width, scene.width), catalog.height + scene.height + 16), background)
    result.paste(catalog, (0, 0))
    result.paste(scene, (0, catalog.height + 16))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "supplies.png")

    flames = [on_wall(frame).resize((SIZE * scale, SIZE * scale), Image.NEAREST).convert("RGB").quantize(255) for frame in torch_frames]
    flames[0].save(sprites.PREVIEWS / "supplies_torch.gif", save_all=True, append_images=flames[1:], duration=150, loop=0)


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built, blocks.build())
