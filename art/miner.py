"""
Miner sprites of Meine Mine, legs and body apart, with a preview.

Run from the repo root: python art/miner.py
The miner is 1 x 2 blocks, built from rigid parts turned in their joints, and faces right, Unity flips the sprites for the left.
Legs and body are separate sprites, so the legs can walk while the body digs.
Every animation is a sheet of 48 x 48 frames in MeineMine/Assets/Sprites/Miner/, the feet stand at the bottom center.
The pickaxe is drawn with the body, so every body sheet comes once for each pickaxe tier.
The preview goes to art/previews/miner.png, GIFs of the animations next to it.
"""
import bisect
import itertools
import math
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont

import blocks
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SIZE = sprites.SIZE
CELL = 48
SPRITES = sprites.SPRITES / "Miner"

# Colors outside the GDD palette are picked for the miner here.
# The checked shirt needs a stronger contrast.
OUTLINE = palette.hex_to_rgb("221812") + (255,)
SHIRT = palette.ramp("CC362C", 1.5)
HELMET = palette.ramp("F2BC24")
SKIN = palette.ramp("ECB488")
HAIR = palette.ramp("4E3220")
BOOTS = palette.ramp("80502A")
OVERALLS = palette.ramp(palette.MINER)
LAMP = palette.ramp(palette.LAMP)
WOOD = palette.ramp(palette.WOOD)

# Letters of the miner templates as a ramp and its tone, O and E (eye) are the outline and a dot stays transparent
BODY_MARKS = {
    "h": (HELMET, LIGHTEST),
    "Y": (HELMET, BASE),
    "y": (HELMET, DARK),
    "L": (LAMP, LIGHTEST),
    "H": (HAIR, BASE),
    "S": (SKIN, BASE),
    "s": (SKIN, DARK),
    "R": (SHIRT, BASE),
    "P": (SHIRT, LIGHT),
    "r": (SHIRT, DARKEST),
    "B": (OVERALLS, BASE),
    "b": (OVERALLS, DARK),
    "k": (HELMET, LIGHTEST),
    "T": (BOOTS, BASE),
    "t": (BOOTS, DARK),
    "u": (BOOTS, LIGHT),
    "Z": (BOOTS, DARKEST),
}

HEAD = (
    "................",
    "................",
    "......OOOOO.....",
    "....OOhhYYYOO...",
    "...OhYYYYYYYLO..",
    "...OYYYYYYYYLLO.",
    "..OyyyyyyyyyyyyO",
    "...OHHHSSSSSOO..",
    "...OHHSSSSESO...",
    "...OHHSSSSSSSO..",
    "...OHHSSSSSSO...",
    "....OHHHSSsO....",
    ".....OOsssO.....",
)
# The front arm is a part of its own, turned in the shoulder
TORSO = (
    "....ORRBRRRRO...",
    "...ORrRBrRRrO...",
    "...OPPPBPPPPO...",
    "...ORrRBRrRBBO..",
    "...ORrRBRrRBBO..",
    "...OPPPBPPPBBO..",
    "...ORrBBBBBBBO..",
    "...OBBBBBBBBBO..",
    "...ObkBBBBBkbO..",
)
# Pivot in the hip at (3, 0), the shin is the rows down to the ankle and the foot the rows from it
LEG = (
    "OBBBBO.",
    "OBBBBO.",
    "OBBbBO.",
    "OBBbBO.",
    "OuuuuO.",
    "OTTtTO.",
    "OTTtTO.",
    "OTTTTOO",
    "OTTTTTO",
    "OZZZZZO",
)
# Pivot in the shoulder at (2, 0.5), the hand is at the bottom
ARM = (
    "ORRO",
    "ORrO",
    "OPPO",
    "ORrO",
    "ORRO",
    "OSSO",
    "OSSO",
    ".OO.",
)
# The miner seen from behind, on a ladder
BACK_HEAD = (
    "................",
    "................",
    "......OOOOO.....",
    "....OOhYYYYOO...",
    "...OhYYYYYYYYO..",
    "...OYYYYYYYYYO..",
    "..OyyyyyyyyyyyO.",
    "...OHHHHHHHHO...",
    "...OHHHHHHHHO...",
    "...OHHHHHHHHO...",
    "....OHHHHHHO....",
    ".....OssssO.....",
    "................",
)
BACK_TORSO = (
    "...ORBRRRRBRO...",
    "..ORrBrRRrBrRO..",
    "..OPPPBPPBPPPO..",
    "..ORrRrBBrRrRO..",
    "..ORrRRBBRRrRO..",
    "..OPPPBPPBPPPO..",
    "..ORrBrRRrBrRO..",
    "...OBBBBBBBBO...",
    "...ObBBBBBBbO...",
)
BACK_LEGS = (
    "....OBBBBBBO....",
    "....OBBbbBBO....",
    "....OBBOOBBO....",
    "....OuuOOuuO....",
    "....OTTOOTTO....",
    "....OTtOOTtO....",
    "....OTtOOTtO....",
    "....OTTOOTTO....",
    "....OZZOOZZO....",
)


class Pickaxe(NamedTuple):
    """Template of a pickaxe tier, digits are tones of the metal ramp and W is the handle."""
    rows: tuple
    metal: str
    handle: int


# Neutral metals only, ore colors belong to ores, a better tier has cleaner and lighter steel.
# The grip sits in the same place in every tier, rows 13 and 14 of the middle column.
PICKAXES = {
    # Old iron, short head with blunt ends, raw wood
    1: Pickaxe(
        (
            "..OOOOOOO..",
            ".O3333333O.",
            "O221OWO122O",
            "O11OOWOO11O",
            "OOO.OWO.OOO",
        ) + ("....OWO....",) * 10 + ("....OOO....",),
        "8C7D72",
        BASE,
    ),
    # Steel, longer head with pointed tips
    2: Pickaxe(
        (
            "...OOOOOOO...",
            ".OO4444444OO.",
            "O4221OWO1224O",
            "O1OO.OWO.OO1O",
            "OO...OWO...OO",
        ) + (".....OWO.....",) * 10 + (".....OOO.....",),
        "A4ACB8",
        DARK,
    ),
    # Hardened steel, lighter, the tips reach a pixel further, a metal collar under the head
    3: Pickaxe(
        (
            "...OOOOOOO...",
            ".OO4444444OO.",
            "O4322O2O2234O",
            "O3OO.O3O.OO3O",
            "O1O..OWO..O1O",
            "OO...OWO...OO",
        ) + (".....OWO.....",) * 9 + (".....OOO.....",),
        "C4CCD6",
        DARK,
    ),
    # Carbide, the longest and cleanest head with gleaming tips, metal rings on the handle
    4: Pickaxe(
        (
            "....OOOOOOO....",
            "..OO4444444OO..",
            ".O4322O2O2234O.",
            "O42OO.O2O.OO24O",
            "O4O...OWO...O4O",
            "OO....OWO....OO",
            "......OWO......",
            "......OWO......",
            ".....O222O.....",
            "......OWO......",
            "......OWO......",
            ".....O222O.....",
            "......OWO......",
            "......OWO......",
            "......OWO......",
            "......OOO......",
        ),
        "DCE2EA",
        DARK,
    ),
}

# Rotation samples parts drawn 8 times bigger, so a turned part keeps clean pixels
UPSCALE = 8

# Joints of the standing miner in cell pixels, x is the middle of the cell
HIP = (24, 39)  # bottom edge of the torso
UPPER_BODY = (16, 17)  # top left corner of the head and torso templates
SHOULDER_HEIGHT = 8
SHIN_LENGTH = 6.5
ARM_LENGTH = 6.0  # from the shoulder to the grip
FOOT_TILT = 0.2  # share of the leg angle the foot turns by


class Pose(NamedTuple):
    """Angles in degrees, 0 hangs straight down and a positive angle swings forward."""
    front_leg: float
    back_leg: float
    arm: float
    pickaxe: float  # against the arm
    # Pixels a leg is drawn higher, its foot leaves the floor
    front_lift: int = 0
    back_lift: int = 0


# Pickaxe against the arm: carried on the shoulder or flung up in a fall
CARRIED = -75
FLUNG = 165
# On a ladder the pickaxe lies on the back, its center in the cell and its angle, the head over the right shoulder
ON_BACK = ((28, 31), -35)
# The Walk state plays its clip at 11 samples per second and Speed 1.11
WALK_FRAMES_PER_SECOND = 11 * 1.11


def walk_pose(index):
    """One of 8 walk frames, the legs swing 36 degrees each way and the arm against them."""
    # The cycle starts at the full stride, so even a short tap of A or D shows a step
    phase = math.tau * (index + 2) / 8
    stride = 36 * math.sin(phase)
    # The leg swinging forward lifts its foot 1 px around passing under the body, else it scrapes the floor
    swing = round(math.cos(phase))
    return Pose(stride, -stride, 22 - 0.6 * stride, CARRIED, max(swing, 0), max(-swing, 0))


def swing_pose(arm, handle):
    """Swing frame of a standing miner, the handle angle is measured like the arm."""
    # The pickaxe template has the head up, turned by 180 it points along a hanging arm
    return Pose(0, 0, arm, handle - arm + 180)


POSES = {
    "Idle": [Pose(0, 0, 22, CARRIED), Pose(0, 0, 18, CARRIED)],
    "Walk": [walk_pose(index) for index in range(8)],
    # Swings at a block to the side, above and below, each frame as the arm and handle angle.
    # Only the straight arm turns in the shoulder and the pickaxe with it, the body stands.
    "DigSide": [swing_pose(115, 137), swing_pose(98, 118), swing_pose(75, 90)],
    "DigUp": [swing_pose(105, 140), swing_pose(125, 160), swing_pose(145, 180)],
    "DigDown": [swing_pose(70, 95), swing_pose(50, 75), swing_pose(30, 50)],
    "Fall": [Pose(12, -8, 160, FLUNG)],
}
# Ladder steps seen from behind, 0 is between.
# Up the ladder 1 lifts the right leg and the left arm, -1 the other pair.
# Sideways 1 reaches out with the right arm and leg, -1 with the left ones.
CLIMB_STEPS = (1, 0, -1, 0)


def colors_of(marks, shift=0):
    """Colors of the template letters, a negative shift darkens every tone."""
    return {"O": OUTLINE, "E": OUTLINE} | {mark: palette.tone(ramp, tone + shift) for mark, (ramp, tone) in marks.items()}


def pickaxe_colors(pickaxe):
    metal = palette.ramp(pickaxe.metal)
    return {"O": OUTLINE, "W": WOOD[pickaxe.handle]} | {str(tone): color for tone, color in enumerate(metal)}


def template_image(rows, colors):
    """Image of a letter template, every letter gets its color from colors and a dot stays transparent."""
    image = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        assert len(row) == len(rows[0]), row
        for x, mark in enumerate(row):
            if mark != ".":
                image.putpixel((x, y), colors[mark])
    return image


def scale2x(image):
    """Doubles the image and rounds off its stair steps."""
    width, height = image.size
    source = image.load()
    result = Image.new("RGBA", (width * 2, height * 2))
    target = result.load()

    def at(x, y):
        return source[min(width - 1, max(0, x)), min(height - 1, max(0, y))]

    for y in range(height):
        for x in range(width):
            center, above, right, left, below = at(x, y), at(x, y - 1), at(x + 1, y), at(x - 1, y), at(x, y + 1)
            target[2 * x, 2 * y] = above if left == above and left != below and above != right else center
            target[2 * x + 1, 2 * y] = right if above == right and above != left and right != below else center
            target[2 * x, 2 * y + 1] = left if below == left and below != right and left != above else center
            target[2 * x + 1, 2 * y + 1] = below if right == below and right != above and below != left else center
    return result


def part(rows, colors):
    """Template ready for turning, Scale2x three times."""
    return scale2x(scale2x(scale2x(template_image(rows, colors))))


FRONT = colors_of(BODY_MARKS)
# The leg further from the camera is a tone darker
BEHIND = colors_of(BODY_MARKS, -1)
FRONT_SHIN = part(LEG[:7], FRONT)
FRONT_FOOT = part(LEG[6:], FRONT)
BACK_SHIN = part(LEG[:7], BEHIND)
BACK_FOOT = part(LEG[6:], BEHIND)
ARM_PART = part(ARM, FRONT)
PICKAXE_PARTS = {tier: part(pickaxe.rows, pickaxe_colors(pickaxe)) for tier, pickaxe in PICKAXES.items()}


def stamp(cell, upscaled, pivot, joint, angle):
    """Draws a part turned by angle degrees, its pivot lands on the joint."""
    cosine, sine = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    width, height = upscaled.size
    source = upscaled.load()
    target = cell.load()
    for y in range(CELL):
        for x in range(CELL):
            offset_x, offset_y = x + 0.5 - joint[0], y + 0.5 - joint[1]
            # Turned back into the part to find the pixel that lands here
            part_x = int((pivot[0] + offset_x * cosine - offset_y * sine) * UPSCALE)
            part_y = int((pivot[1] + offset_x * sine + offset_y * cosine) * UPSCALE)
            if 0 <= part_x < width and 0 <= part_y < height and source[part_x, part_y][3]:
                target[x, y] = source[part_x, part_y]


def hip_drop(pose):
    """The hip sinks in a stride, so both feet stay on the ground."""
    spread = max(abs(pose.front_leg), abs(pose.back_leg))
    return round(SHIN_LENGTH * (1 - math.cos(math.radians(spread))))


def leg(cell, shin, foot, hip, angle):
    """Shin turned in the hip, the foot at its end stays almost level with the toe forward."""
    radians = math.radians(angle)
    ankle = (hip[0] + SHIN_LENGTH * math.sin(radians), hip[1] + SHIN_LENGTH * math.cos(radians))
    stamp(cell, foot, (3, 0.5), ankle, angle * FOOT_TILT)
    stamp(cell, shin, (3, 0), hip, angle)


def legs(pose):
    cell = Image.new("RGBA", (CELL, CELL))
    # Legs start a row up under the torso, so a 1 px bob of either sprite never opens a gap
    hip = (HIP[0], HIP[1] - 1 + hip_drop(pose))
    # A lifted leg slides up under the torso, the body sprite is drawn over the legs
    leg(cell, BACK_SHIN, BACK_FOOT, (hip[0], hip[1] - pose.back_lift), pose.back_leg)
    leg(cell, FRONT_SHIN, FRONT_FOOT, (hip[0], hip[1] - pose.front_lift), pose.front_leg)
    return cell


def body(pose, tier):
    """Head, torso, arm and the pickaxe of a tier."""
    cell = Image.new("RGBA", (CELL, CELL))
    drop = hip_drop(pose)
    cell.alpha_composite(template_image(HEAD + TORSO, FRONT), (UPPER_BODY[0], UPPER_BODY[1] + drop))
    shoulder = (HIP[0], HIP[1] + drop - SHOULDER_HEIGHT)
    arm = math.radians(pose.arm)
    # The grip in a pixel center keeps the handle a clean line, the pickaxe moves by whole pixels
    grip = (math.floor(shoulder[0] + ARM_LENGTH * math.sin(arm)) + 0.5, math.floor(shoulder[1] + ARM_LENGTH * math.cos(arm)) + 0.5)
    pickaxe = PICKAXE_PARTS[tier]
    stamp(cell, pickaxe, (pickaxe.width / UPSCALE / 2, 13.5), grip, pose.arm + pose.pickaxe)
    # The arm turns to reach the moved grip
    stamp(cell, ARM_PART, (2, 0.5), shoulder, math.degrees(math.atan2(grip[0] - shoulder[0], grip[1] - shoulder[1])))
    return cell


def climbing_legs(step):
    """Legs from behind on a ladder going up, the lifted leg 3 px higher."""
    cell = Image.new("RGBA", (CELL, CELL))
    # Between steps the body pulls itself up
    bob = -1 if step == 0 else 0
    back_legs = template_image(BACK_LEGS, FRONT)
    for left, lifted in ((4, max(-step, 0)), (8, max(step, 0))):
        cell.alpha_composite(back_legs.crop((left, 0, left + 4, back_legs.height)), (UPPER_BODY[0] + left, HIP[1] + bob - 3 * lifted))
    return cell


def on_back(cell, tier, bob):
    """Pickaxe of a tier on the back of a climbing miner, drawn last, it lies over the arms and the head."""
    pickaxe = PICKAXE_PARTS[tier]
    (x, y), angle = ON_BACK
    stamp(cell, pickaxe, (pickaxe.width / UPSCALE / 2, pickaxe.height / UPSCALE / 2), (x, y + bob), angle)


def climbing_body(step, tier):
    """Body from behind on a ladder going up, one arm 2 px higher and the other 2 px lower."""
    cell = Image.new("RGBA", (CELL, CELL))
    bob = -1 if step == 0 else 0
    cell.alpha_composite(template_image(BACK_HEAD + BACK_TORSO, FRONT), (UPPER_BODY[0], UPPER_BODY[1] + bob))
    for x, side in ((18, 1), (29, -1)):
        stamp(cell, ARM_PART, (2, 0.5), (x, 33 - 2 * step * side + bob), 180)
    on_back(cell, tier, bob)
    return cell


def sideways_legs(step):
    """Legs from behind on a ladder sideways, the leg of the reaching side 1 px out."""
    cell = Image.new("RGBA", (CELL, CELL))
    back_legs = template_image(BACK_LEGS, FRONT)
    # Nothing rises, else the miner seems to climb up and down
    for left, side in ((4, -1), (8, 1)):
        out = side if step == side else 0
        cell.alpha_composite(back_legs.crop((left, 0, left + 4, back_legs.height)), (UPPER_BODY[0] + left + out, HIP[1]))
    return cell


def sideways_body(step, tier):
    """Body from behind on a ladder sideways, the arm of the reaching side turns 20 degrees out of straight up."""
    cell = Image.new("RGBA", (CELL, CELL))
    # The body does not bob, just as the legs do not rise
    cell.alpha_composite(template_image(BACK_HEAD + BACK_TORSO, FRONT), UPPER_BODY)
    for x, side in ((18, -1), (29, 1)):
        stamp(cell, ARM_PART, (2, 0.5), (x, 33), 180 - 20 * side if step == side else 180)
    on_back(cell, tier, 0)
    return cell


def build():
    """Renders every sheet, returns {file name: frames}."""
    sheets = {
        "MinerLegsIdle": [legs(POSES["Idle"][0])],
        "MinerLegsWalk": [legs(pose) for pose in POSES["Walk"]],
        "MinerLegsClimb": [climbing_legs(step) for step in CLIMB_STEPS],
        "MinerLegsFall": [legs(pose) for pose in POSES["Fall"]],
        "MinerLegsClimbSideways": [sideways_legs(step) for step in CLIMB_STEPS],
    }
    for tier in PICKAXES:
        for animation, poses in POSES.items():
            sheets[f"MinerBody{animation}Pickaxe{tier}"] = [body(pose, tier) for pose in poses]
        sheets[f"MinerBodyClimbPickaxe{tier}"] = [climbing_body(step, tier) for step in CLIMB_STEPS]
        sheets[f"MinerBodyClimbSidewaysPickaxe{tier}"] = [sideways_body(step, tier) for step in CLIMB_STEPS]
    return sheets


def save(sheets):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, frames in sheets.items():
        sprites.save_sprite(sprites.sheet(frames), SPRITES / f"{name}.png")


def preview(sheets, rocks):
    """Every animation in a soil tunnel at the game's 3x scale, each pickaxe tier, and GIFs of the animations."""
    scale = 3
    label_width = 150
    font = ImageFont.load_default(14)
    tiles, walls = rocks["Soil"]
    tunnel = Image.new("RGBA", (CELL, CELL + SIZE))
    for x in range(CELL // SIZE):
        for y in range(CELL // SIZE):
            tunnel.paste(walls[(x + y) % blocks.VARIANTS], (x * SIZE, y * SIZE))
        tunnel.paste(tiles[x % blocks.VARIANTS], (x * SIZE, CELL))

    def frame(*layers):
        image = tunnel.copy()
        for layer in layers:
            image.alpha_composite(layer)
        return image.resize((image.width * scale, image.height * scale), Image.NEAREST)

    standing = sheets["MinerLegsIdle"][0]
    walking = sheets["MinerLegsWalk"]
    digs = ["DigSide", "DigUp", "DigDown"]
    rows = [
        ("idle", [frame(standing, body_frame) for body_frame in sheets["MinerBodyIdlePickaxe1"]]),
        ("walk", [frame(*pair) for pair in zip(walking, sheets["MinerBodyWalkPickaxe1"])]),
        *[(f"dig {dig[3:].lower()}", [frame(standing, body_frame) for body_frame in sheets[f"MinerBody{dig}Pickaxe1"]]) for dig in digs],
        ("climb", [frame(*pair) for pair in zip(sheets["MinerLegsClimb"], sheets["MinerBodyClimbPickaxe1"])]),
        ("climb sideways", [frame(*pair) for pair in zip(sheets["MinerLegsClimbSideways"], sheets["MinerBodyClimbSidewaysPickaxe1"])]),
        ("fall", [frame(sheets["MinerLegsFall"][0], sheets["MinerBodyFallPickaxe1"][0])]),
        ("walk + dig", [frame(legs_frame, sheets["MinerBodyDigSidePickaxe1"][index % 3]) for index, legs_frame in enumerate(walking)]),
    ]
    for tier, pickaxe in PICKAXES.items():
        alone = Image.new("RGBA", (CELL, CELL))
        alone.alpha_composite(template_image(pickaxe.rows, pickaxe_colors(pickaxe)), ((CELL - len(pickaxe.rows[0])) // 2, 16))
        # The hit of every swing shows the pickaxe turned 3 ways, the climb shows it on the back
        bodies = sheets[f"MinerBodyIdlePickaxe{tier}"][:1] + [sheets[f"MinerBody{dig}Pickaxe{tier}"][-1] for dig in digs]
        climbing = frame(sheets["MinerLegsClimb"][0], sheets[f"MinerBodyClimbPickaxe{tier}"][0])
        rows.append((f"pickaxe {tier}", [frame(alone)] + [frame(standing, body_frame) for body_frame in bodies] + [climbing]))

    frame_width, frame_height = CELL * scale, (CELL + SIZE) * scale
    image = Image.new("RGB", (label_width + 8 * (frame_width + 8), 16 + len(rows) * (frame_height + 12)), sprites.PREVIEW_BACKGROUND)
    draw = ImageDraw.Draw(image)
    for row, (label, frames) in enumerate(rows):
        top = 16 + row * (frame_height + 12)
        draw.text((16, top + frame_height // 2 - 8), label, font=font, fill=sprites.PREVIEW_LABEL)
        for column, picture in enumerate(frames):
            image.paste(picture, (label_width + column * (frame_width + 8), top))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    image.save(sprites.PREVIEWS / "miner.png")

    # A swing is a slow windup, a quick swing and a held hit, in ms
    swing = [180, 80, 160]
    swing_ends = list(itertools.accumulate(swing))
    walk_frame = 1000 / WALK_FRAMES_PER_SECOND  # ms
    animations = {
        "walk": ([frame(*pair) for pair in zip(walking, sheets["MinerBodyWalkPickaxe1"])], round(walk_frame)),
        **{
            f"dig_{dig[3:].lower()}": ([frame(standing, body_frame) for body_frame in sheets[f"MinerBody{dig}Pickaxe1"]], swing)
            for dig in digs
        },
        "climb": ([frame(*pair) for pair in zip(sheets["MinerLegsClimb"], sheets["MinerBodyClimbPickaxe1"])], 170),
        "climb_sideways": ([frame(*pair) for pair in zip(sheets["MinerLegsClimbSideways"], sheets["MinerBodyClimbSidewaysPickaxe1"])], 100),
        # Walk and dig together run on ticks of 20 ms for 2 swings, each picks its frame by the time
        "walk_dig": (
            [
                frame(
                    walking[math.floor(time / walk_frame) % 8],
                    sheets["MinerBodyDigSidePickaxe1"][bisect.bisect(swing_ends, time % sum(swing))]
                )
                for time in range(0, 2 * sum(swing), 20)
            ],
            20,
        ),
    }
    for name, (frames, duration) in animations.items():
        frames = [picture.convert("RGB").quantize(255) for picture in frames]
        frames[0].save(sprites.PREVIEWS / f"miner_{name}.gif", save_all=True, append_images=frames[1:], duration=duration, loop=0)


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built, blocks.build())
