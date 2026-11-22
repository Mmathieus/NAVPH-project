"""
Miner sprites of Meine Mine, legs and body apart, with a preview.

Run from the repo root: python art/miner.py
The miner is 1 x 2 blocks, built from rigid parts turned in their joints, and faces right, Unity flips the sprites for the left.
Legs and body are separate sprites, so the legs can walk while the body digs.
Every animation is a sheet of 48 x 48 frames in MeineMine/Assets/Sprites/Miner/, the feet stand at the bottom centre.
Body sheets that show the pickaxe come once for every pickaxe tier.
Dig is the swing to the side and DigDown the swing at a block below the feet.
The preview goes to art/previews/miner.png, GIFs of the animations next to it.
"""
import math
from itertools import groupby
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont

import blocks
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SIZE = sprites.SIZE
CELL = 48
SPRITES = sprites.SPRITES / "Miner"

# Colours outside the GDD palette are picked for the miner here (game.md 10).
# The shirt check needs a stronger contrast.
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


# Neutral metals only, ore colours belong to ores, a better tier has cleaner and lighter steel (game.md 10)
# The grip sits in the same place in every tier, rows 13 and 14 in the middle of the template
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
SEGMENT_LENGTH = ARM_LENGTH / 2  # upper arm and forearm of the bent arm in a swing
GRIP = 13.5  # row of the pickaxe template in the hand
TORSO_BEND = 5  # upper rows of the torso that shift in a swing
FOOT_TILT = 0.2  # the foot turns by a fifth of the leg angle, so it stays almost level


class Pose(NamedTuple):
    """Angles in degrees, 0 hangs straight down and a positive angle swings forward."""
    front_leg: float
    back_leg: float
    arm: float
    pickaxe: float  # against the arm
    lean: float = 0  # torso turned in the hip, the head stays


class Swing(NamedTuple):
    """Dig frame: the grip from the shoulder in pixels and the direction of the head from it, 0 down and 90 forward."""
    hand: tuple
    direction: float
    lean: int = 0  # upper torso, in pixels forward
    head_lean: int = 0
    bob: int = 0  # crouch in pixels
    grip: float = GRIP
    bend: int = 1  # elbow down, -1 behind


# Pickaxe against the arm: carried on the shoulder or flung up in a fall
CARRIED = -75
FLUNG = 165


def walk_pose(index):
    """One of 8 walk frames, the legs swing 36 degrees each way and the arm against them."""
    stride = 36 * math.sin(math.tau * index / 8)
    return Pose(stride, -stride, 22 - 0.6 * stride, CARRIED)


POSES = {
    "Idle": [Pose(0, 0, 22, CARRIED), Pose(0, 0, 18, CARRIED)],
    "Walk": [walk_pose(index) for index in range(8)],
    "Fall": [Pose(12, -8, 160, FLUNG)],
}
# Both swings share 2 frames: cocked behind the head, then over it.
# The pickaxe turns only by multiples of 45 degrees, so its handle stays a straight pixel line.
COCKED = Swing((-3.5, -2), 225, -1, -1, bend=-1)
OVERHEAD = Swing((3, -4), 135)
SIDE_STRIKE = Swing((4.5, 1.5), 90, 1, 1, 1, grip=11)  # the grip choked up
DOWN_STRIKE = Swing((2, 2), 45, 1, 2, 1)  # the highest hand, down_strike lowers it
# Milliseconds of the 3 frames, a slow wind up and a quick swing make the strike readable
DIG_DURATIONS = (180, 80, 160)
# Ladder steps seen from behind, 1 lifts the right leg and the left arm, -1 the other pair, 0 is between
CLIMB_STEPS = (1, 0, -1, 0)


def colors_of(marks, shift=0):
    """Colours of the template letters, a negative shift darkens every tone."""
    return {"O": OUTLINE, "E": OUTLINE} | {mark: ramp[max(DARKEST, tone + shift)] for mark, (ramp, tone) in marks.items()}


def pickaxe_colors(pickaxe):
    metal = palette.ramp(pickaxe.metal)
    return {"O": OUTLINE, "W": WOOD[pickaxe.handle]} | {str(tone): color for tone, color in enumerate(metal)}


def template_image(rows, colors):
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
UPPER_ARM = part(ARM[:4], FRONT)
FOREARM = part(ARM[3:], FRONT)
TORSO_PART = part(TORSO, FRONT)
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
    leg(cell, BACK_SHIN, BACK_FOOT, hip, pose.back_leg)
    leg(cell, FRONT_SHIN, FRONT_FOOT, hip, pose.front_leg)
    return cell


def body(pose, tier):
    """Head, torso, arm and the pickaxe of a tier."""
    cell = Image.new("RGBA", (CELL, CELL))
    drop = hip_drop(pose)
    hip = (HIP[0], HIP[1] + drop)
    if pose.lean:
        stamp(cell, TORSO_PART, (8, len(TORSO)), hip, -pose.lean)
        cell.alpha_composite(template_image(HEAD, FRONT), (UPPER_BODY[0], UPPER_BODY[1] + drop))
    else:
        cell.alpha_composite(template_image(HEAD + TORSO, FRONT), (UPPER_BODY[0], UPPER_BODY[1] + drop))
    lean, arm = math.radians(pose.lean), math.radians(pose.arm)
    shoulder = (hip[0] + SHOULDER_HEIGHT * math.sin(lean), hip[1] - SHOULDER_HEIGHT * math.cos(lean))
    grip = (shoulder[0] + ARM_LENGTH * math.sin(arm), shoulder[1] + ARM_LENGTH * math.cos(arm))
    pickaxe = PICKAXE_PARTS[tier]
    stamp(cell, pickaxe, (pickaxe.width / UPSCALE / 2, GRIP), grip, pose.arm + pose.pickaxe)
    stamp(cell, ARM_PART, (2, 0.5), shoulder, pose.arm)
    return cell


def bent_arm(cell, shoulder, hand, bend):
    """Upper arm and forearm from the shoulder to the hand."""
    offset = (hand[0] - shoulder[0], hand[1] - shoulder[1])
    distance = min(math.hypot(*offset), 2 * SEGMENT_LENGTH - 0.01)
    upper = math.atan2(*offset) - bend * math.acos(distance / (2 * SEGMENT_LENGTH))
    elbow = (shoulder[0] + SEGMENT_LENGTH * math.sin(upper), shoulder[1] + SEGMENT_LENGTH * math.cos(upper))
    stamp(cell, UPPER_ARM, (2, 0.5), shoulder, math.degrees(upper))
    stamp(cell, FOREARM, (2, 0.5), elbow, math.degrees(math.atan2(hand[0] - elbow[0], hand[1] - elbow[1])))


def swinging_body(swing, tier):
    """Body of a dig frame, the torso shifts by whole pixels instead of turning."""
    cell = Image.new("RGBA", (CELL, CELL))
    left, top = UPPER_BODY[0], UPPER_BODY[1] + swing.bob
    torso = template_image(TORSO, FRONT)
    cell.alpha_composite(torso.crop((0, TORSO_BEND, torso.width, torso.height)), (left, top + len(HEAD) + TORSO_BEND))
    cell.alpha_composite(torso.crop((0, 0, torso.width, TORSO_BEND)), (left + swing.lean, top + len(HEAD)))
    cell.alpha_composite(template_image(HEAD, FRONT), (left + swing.head_lean, top))
    shoulder = (HIP[0] + swing.lean, HIP[1] + swing.bob - SHOULDER_HEIGHT)
    # The hand in a pixel centre -> the handle runs through whole pixels
    hand = (math.floor(shoulder[0] + swing.hand[0]) + 0.5, math.floor(shoulder[1] + swing.hand[1]) + 0.5)
    pickaxe = PICKAXE_PARTS[tier]
    stamp(cell, pickaxe, (pickaxe.width / UPSCALE / 2, swing.grip), hand, swing.direction - 180)
    bent_arm(cell, shoulder, hand, swing.bend)
    return cell


def down_strike(tier):
    """The hand sinks by whole pixels until the tip touches the floor, a shorter head needs it lower."""
    x, highest = DOWN_STRIKE.hand
    lowered = (swinging_body(DOWN_STRIKE._replace(hand=(x, y)), tier) for y in range(highest, math.ceil(ARM_LENGTH)))
    # The first touch wins, a hand any lower would cut the tip off at the frame's edge
    return next(frame for frame in lowered if frame.getbbox()[3] == CELL)


def dig_frames(tier):
    """Frames of both swings."""
    shared = [swinging_body(COCKED, tier), swinging_body(OVERHEAD, tier)]
    return {"Dig": shared + [swinging_body(SIDE_STRIKE, tier)], "DigDown": shared + [down_strike(tier)]}


def climbing_legs(step):
    cell = Image.new("RGBA", (CELL, CELL))
    # Between steps the body pulls itself up
    bob = -1 if step == 0 else 0
    back_legs = template_image(BACK_LEGS, FRONT)
    for left, lifted in ((4, max(-step, 0)), (8, max(step, 0))):
        cell.alpha_composite(back_legs.crop((left, 0, left + 4, back_legs.height)), (UPPER_BODY[0] + left, HIP[1] + bob - 3 * lifted))
    return cell


def climbing_body(step):
    cell = Image.new("RGBA", (CELL, CELL))
    bob = -1 if step == 0 else 0
    cell.alpha_composite(template_image(BACK_HEAD + BACK_TORSO, FRONT), (UPPER_BODY[0], UPPER_BODY[1] + bob))
    for x, side in ((18, 1), (29, -1)):
        stamp(cell, ARM_PART, (2, 0.5), (x, 33 - 2 * step * side + bob), 180)
    return cell


def build():
    """Renders every sheet, returns {file name: frames}."""
    sheets = {
        "MinerLegsIdle": [legs(POSES["Idle"][0])],
        "MinerLegsWalk": [legs(pose) for pose in POSES["Walk"]],
        "MinerLegsClimb": [climbing_legs(step) for step in CLIMB_STEPS],
        "MinerLegsFall": [legs(pose) for pose in POSES["Fall"]],
        "MinerBodyClimb": [climbing_body(step) for step in CLIMB_STEPS],
    }
    for tier in PICKAXES:
        for animation, poses in POSES.items():
            sheets[f"MinerBody{animation}Pickaxe{tier}"] = [body(pose, tier) for pose in poses]
        for animation, frames in dig_frames(tier).items():
            sheets[f"MinerBody{animation}Pickaxe{tier}"] = frames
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
    background = (24, 22, 26)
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
    rows = [
        ("idle", [frame(standing, body_frame) for body_frame in sheets["MinerBodyIdlePickaxe1"]]),
        ("walk", [frame(*pair) for pair in zip(walking, sheets["MinerBodyWalkPickaxe1"])]),
        ("dig", [frame(standing, body_frame) for body_frame in sheets["MinerBodyDigPickaxe1"]]),
        ("dig down", [frame(standing, body_frame) for body_frame in sheets["MinerBodyDigDownPickaxe1"]]),
        ("climb", [frame(*pair) for pair in zip(sheets["MinerLegsClimb"], sheets["MinerBodyClimb"])]),
        ("fall", [frame(sheets["MinerLegsFall"][0], sheets["MinerBodyFallPickaxe1"][0])]),
        ("walk + dig", [frame(legs_frame, sheets["MinerBodyDigPickaxe1"][index % 3]) for index, legs_frame in enumerate(walking)]),
        (
            "walk + dig down",
            [frame(legs_frame, sheets["MinerBodyDigDownPickaxe1"][index % 3]) for index, legs_frame in enumerate(walking)]
        ),
    ]
    for tier, pickaxe in PICKAXES.items():
        alone = Image.new("RGBA", (CELL, CELL))
        alone.alpha_composite(template_image(pickaxe.rows, pickaxe_colors(pickaxe)), ((CELL - len(pickaxe.rows[0])) // 2, 16))
        bodies = sheets[f"MinerBodyIdlePickaxe{tier}"][:1] + sheets[f"MinerBodyDigPickaxe{tier}"]
        bodies += sheets[f"MinerBodyDigDownPickaxe{tier}"][2:]
        rows.append((f"pickaxe {tier}", [frame(alone)] + [frame(standing, body_frame) for body_frame in bodies]))

    frame_width, frame_height = CELL * scale, (CELL + SIZE) * scale
    image = Image.new("RGB", (label_width + 8 * (frame_width + 8), 16 + len(rows) * (frame_height + 12)), background)
    draw = ImageDraw.Draw(image)
    for row, (label, frames) in enumerate(rows):
        top = 16 + row * (frame_height + 12)
        draw.text((16, top + frame_height // 2 - 8), label, font=font, fill=(220, 214, 204))
        for column, picture in enumerate(frames):
            image.paste(picture, (label_width + column * (frame_width + 8), top))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    image.save(sprites.PREVIEWS / "miner.png")

    # Browsers play a GIF frame of 10 ms as 100 ms -> walk and dig together run on ticks of 20 ms.
    # A walk frame lasts 90 ms on average and 12 swings fit 7 walk cycles.
    dig_ticks = [index for index, duration in enumerate(DIG_DURATIONS) for _ in range(duration // 20)]
    together = groupby((20 * tick // 90 % len(walking), dig_ticks[tick % len(dig_ticks)]) for tick in range(12 * len(dig_ticks)))
    steps = [(pair, 20 * len(list(ticks))) for pair, ticks in together]
    animations = {
        "walk": ([frame(*pair) for pair in zip(walking, sheets["MinerBodyWalkPickaxe1"])], 90),
        "dig": ([frame(standing, body_frame) for body_frame in sheets["MinerBodyDigPickaxe1"]], DIG_DURATIONS),
        "dig_down": ([frame(standing, body_frame) for body_frame in sheets["MinerBodyDigDownPickaxe1"]], DIG_DURATIONS),
        "climb": ([frame(*pair) for pair in zip(sheets["MinerLegsClimb"], sheets["MinerBodyClimb"])], 170),
        "walk_dig": (
            [frame(walking[leg], sheets["MinerBodyDigPickaxe1"][dig]) for (leg, dig), _ in steps],
            [duration for _, duration in steps]
        ),
    }
    for name, (frames, duration) in animations.items():
        frames = [picture.convert("RGB").quantize(255) for picture in frames]
        frames[0].save(sprites.PREVIEWS / f"miner_{name}.gif", save_all=True, append_images=frames[1:], duration=duration, loop=0)


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built, blocks.build())
