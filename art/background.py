"""
Background of the surface in Meine Mine: mountains, forest, clouds, birds and leaves in the wind, with a preview.

Run from the repo root: python art/background.py
The background is only nature.
Mountains and forest are two layers of parallax: the camera passes them slower than the world, the mountains slowest.
The sky is the plain camera color Sky, it needs no sprite.
Layers repeat sideways without a seam, a block of each lies under the horizon and hides behind the grass.
The forest past the world edge does not move, it stands on the surface beside the world and the miner stops at it.
Sheets go to MeineMine/Assets/Sprites/Background/.
The preview goes to art/previews/background.png: the sprites, then the camera view at the buildings.
The animation goes to art/previews/background.gif: the miner walks past the buildings, then a gust of wind blows leaves.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

import blocks
import buildings
import miner
import palette
import sprites
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

SIZE = sprites.SIZE
SPRITES = sprites.SPRITES / "Background"

# Every layer reaches a block under the horizon, the gaps between blade tips of the grass show what lies behind
UNDER = SIZE
# Layers repeat after a whole camera view, so no view shows a part of a layer twice
PERIOD = 640
MOUNTAINS_HEIGHT = 96
FOREST_HEIGHT = 56

# Colors outside the GDD palette are picked for the background here.
# The background has no outline and fades into the haze of the sky, so it stays calmer than the world in front.
SKY = palette.hex_to_rgb(palette.SKY) + (255,)
HAZE = (240, 240, 228, 255)
MOUNTAIN = palette.ramp("6B90C0", 0.7)
FOREST = palette.ramp("4A7A5C")
WHITE = (255, 255, 252, 255)
# Birds are far away, darkness mixed with the sky
BIRD_MIX = 0.35
LEAVES = (palette.ramp("6E9A3C"), palette.ramp("D4A03C"))
# The forest past the world edge stands in front, with the outline of the buildings and fuller colors than the far forest
SPRUCE = palette.ramp("3F6E4A")
FOLIAGE = palette.ramp("5E8C3E")
TRUNK = palette.ramp("6E4C34")

# Frame of the forest past the world edge: the camera margin of 8 blocks (CameraFollow) and 48 px over the world.
# The branches of the first trees hang over the miner there.
EDGE_OVERHANG = 48
EDGE_FRAME = (8 * SIZE + EDGE_OVERHANG, 240)
# Trees from the back: kind, pixels from the edge to the trunk, size, whether it stands in the darker back row.
# Size is the height of a spruce and the radius of a crown.
EDGE_TREES = (
    ("spruce", 52, 226, True), ("spruce", 98, 230, True), ("spruce", 140, 222, True),
    ("spruce", 34, 208, True), ("broadleaf", 80, 36, True), ("spruce", 122, 200, True),
    ("broadleaf", 22, 32, False), ("spruce", 62, 186, False), ("broadleaf", 108, 30, False),
    ("bush", 30, 12, False), ("bush", 80, 13, False), ("bush", 124, 11, False),
)
# The miner stands flush with the edge, his feet 6 px before it, and his pickaxe reaches 12 px past it at most.
# Under this height the forest keeps a gap of 2 px from the pickaxe, crowns hang over the miner only above it.
CLEAR_DISTANCE = 15
CLEAR_HEIGHT = 38

# Ridges from the back: number of peaks, their height and slope range, haze.
# Slope is the rise in pixels per pixel across, the far ridge is paler.
RIDGES = (
    (7, (46, 74), (0.4, 0.7), 0.5),
    (10, (24, 44), (0.45, 0.8), 0.28),
)

# Width and height of each cloud, frames are as big as the widest one with a little room
CLOUD_SIZES = ((90, 28), (66, 22), (48, 17), (34, 12))
CLOUD_FRAME = (96, 32)

# Wing beat of a bird: wings up, level, down, the level frame also glides
BIRD_FRAMES = (
    ("x.....x", ".x...x.", "..xxx..", ".......", "......."),
    (".......", "xx...xx", "..xxx..", ".......", "......."),
    (".......", ".......", "..xxx..", ".x...x.", "x.....x"),
)
BIRD_FRAME = (8, 8)

# Leaf tumbling in the wind: face, edge, back, edge, L lit, B base and D dark
LEAF_FRAMES = (
    ("..L.", ".LLB", "LLB.", ".B.."),
    ("....", ".LB.", "LB..", "...."),
    ("..B.", ".BDD", "BDD.", ".D.."),
    ("....", "..BD", ".BD.", "...."),
)
LEAF_FRAME = (4, 4)

# Share of the camera movement by which a layer passes on the screen, the world passes by all of it
SCROLL = {"Mountains": 0.15, "Forest": 0.4, "Clouds": 0.08, "Birds": 0.5}
# Pixels per second the wind moves the clouds to the right, leaves fly the same way
CLOUD_WIND = 5


def mix(color, other, amount):
    """Color moved towards the other one, amount 0 keeps it, 1 gives the other one."""
    return tuple(round(channel + (target - channel) * amount) for channel, target in zip(color[:3], other[:3])) + (255,)


def offset(x, center):
    """Signed distance across the period from the center, the shorter way around."""
    return (x - center + PERIOD / 2) % PERIOD - PERIOD / 2


def wave(random_source, cycles, amplitude):
    """Sum of sines along the period, each fits into it a whole number of times -> the wave repeats without a seam."""
    sines = [(count, random_source.uniform(0, 2 * math.pi), random_source.uniform(0.5, 1) / count) for count in cycles]
    scale = amplitude / sum(weight for _, _, weight in sines)
    return [
        scale * sum(weight * math.sin(2 * math.pi * count * x / PERIOD + phase) for count, phase, weight in sines)
        for x in range(PERIOD)
    ]


def mountains():
    """Two ridges of peaks, each face lit from the left or in shadow, the lit one with a bright rim."""
    random_source = random.Random("Mountains")
    image = Image.new("RGBA", (PERIOD, MOUNTAINS_HEIGHT + UNDER))
    for count, (lowest, highest), (gentle, steep), haze in RIDGES:
        colors = [mix(color, HAZE, haze) for color in MOUNTAIN]
        rough = wave(random_source, range(5, 30), 4)
        peaks = [
            (
                (index + random_source.uniform(-0.3, 0.3)) * PERIOD / count,
                random_source.uniform(lowest, highest),
                random_source.uniform(gentle, steep),
                random_source.uniform(gentle, steep),
                random_source.uniform(6, 16),
                random_source.uniform(-0.4, 0.4),
                random_source.uniform(0, 2 * math.pi),
            )
            for index in range(count)
        ]
        # Taller peaks stand behind the lower ones
        for center, top, left_slope, right_slope, crown, skew, phase in sorted(peaks, key=lambda peak: -peak[1]):
            for x in range(PERIOD):
                distance = offset(x, center)
                slope = left_slope if distance < 0 else right_slope
                # The top is rounded over the crown, a parabola that meets the straight slope at its edge
                fall = abs(distance) * slope - crown * slope / 2 if abs(distance) > crown else distance ** 2 * slope / (2 * crown)
                height = round(top - fall + rough[x])
                for level in range(-UNDER, min(height, MOUNTAINS_HEIGHT - 1) + 1):
                    # The ridge between the faces runs down from the peak and wavers a little
                    lit = distance < skew * (top - level) + 1.5 * math.sin(level * 0.45 + phase)
                    tone = (LIGHTEST if level == height else LIGHT) if lit else DARK
                    image.putpixel((x, MOUNTAINS_HEIGHT - 1 - level), colors[tone])
    return image


def put(tones, x, level, tone):
    """Tone of a pixel at a height above the horizon, the pixel wraps around the period."""
    row = len(tones) - UNDER - 1 - level
    if 0 <= row < len(tones):
        tones[row][x % PERIOD] = tone


def spruce(tones, center, bottom, height, shift):
    """Spruce from tiers of branches 3 rows high, each tier widens and the next one starts narrower again."""
    for step in range(height):
        half = round(step // 3 * 0.9 + step % 3 * 0.8)
        for across in range(-half, half + 1):
            tone = LIGHT if across <= -max(1, half // 2) else DARK if across > 0 else BASE
            put(tones, center + across, bottom + height - 1 - step, tone + shift)


def broadleaf(tones, center, bottom, radius, shift):
    """Round crown lit from above and the left."""
    width = radius * 1.15
    for up in range(-math.ceil(radius), math.ceil(radius) + 1):
        for across in range(-math.ceil(width), math.ceil(width) + 1):
            if (across / width) ** 2 + (up / radius) ** 2 > 1:
                continue
            light = up / radius - across / width
            tone = LIGHT if light > 0.5 else BASE if light > -0.4 else DARK
            put(tones, center + across, bottom + math.ceil(radius) + up, tone + shift)


def forest():
    """Wooded hills, rows of spruces and broadleaf trees over a dark floor, each row lower and in front of the last."""
    random_source = random.Random("Forest")
    hill = [26 + value for value in wave(random_source, (1, 2, 3, 4, 6), 14)]
    tones = [[None] * PERIOD for _ in range(FOREST_HEIGHT + UNDER)]
    for x in range(PERIOD):
        for level in range(-UNDER, round(hill[x]) - 3):
            put(tones, x, level, DARKEST)
    # Rows lower on the hill lie deeper in the forest, a tone darker
    for sink in range(0, 48, 6):
        shift = -1 if sink >= 12 else 0
        x = random_source.uniform(0, 4)
        while x < PERIOD:
            center = round(x)
            bottom = round(hill[center % PERIOD]) - sink - random_source.randint(5, 8)
            if random_source.random() < 0.7:
                height = random_source.randint(10, 17)
                spruce(tones, center, bottom, height, shift)
                x += random_source.uniform(0.45, 0.7) * height
            else:
                radius = random_source.uniform(3.5, 5.5)
                broadleaf(tones, center, bottom, radius, shift)
                x += radius * 1.5
    colors = [mix(color, HAZE, 0.12) for color in FOREST]
    image = Image.new("RGBA", (PERIOD, len(tones)))
    image.putdata([colors[tone] if tone is not None else (0, 0, 0, 0) for row in tones for tone in row])
    return image


def cloud(random_source, width, height):
    """Cumulus from round puffs on a flat bottom, lit from above and the left, its underside takes on the sky."""
    colors = [mix(SKY, WHITE, amount) for amount in (0.35, 0.55, 0.78, 0.92, 1.0)]
    frame = Image.new("RGBA", CLOUD_FRAME)
    left = (CLOUD_FRAME[0] - width) // 2
    bottom = CLOUD_FRAME[1]
    edge = height * 0.3
    # Puffs lie closer together than their size, so even a small cloud holds together
    count = max(3, round((width - 2 * edge) / (height * 0.35)) + 1)
    puffs = []
    for index in range(count):
        along = index / (count - 1)
        # Puffs are biggest in the middle, the cloud swells up there
        radius = height * (0.62 - 0.32 * abs(along - 0.5) * 2) * random_source.uniform(0.85, 1.1)
        puffs.append((left + edge + along * (width - 2 * edge), bottom - radius * random_source.uniform(0.3, 0.6), radius))
    for y in range(CLOUD_FRAME[1]):
        for x in range(CLOUD_FRAME[0]):
            deepest = None
            for center_x, center_y, radius in puffs:
                depth = 1 - math.hypot(x + 0.5 - center_x, y + 0.5 - center_y) / radius
                if depth >= 0 and (deepest is None or depth > deepest[0]):
                    deepest = (depth, (x + 0.5 - center_x) / radius, (center_y - y - 0.5) / radius)
            if deepest is None:
                continue
            _, across, up = deepest
            light = up * 0.9 - across * 0.35
            tone = LIGHTEST if light > 0.45 else LIGHT if light > 0.05 else BASE if light > -0.35 else DARK
            # The flat underside lies in the shade of the cloud
            if y >= bottom - 2:
                tone = DARK if y == bottom - 2 else DARKEST
            frame.putpixel((x, y), colors[tone])
    return frame


def framed(rows, colors, size, corner):
    """Letter template in a frame of the given size, its top left corner at the corner."""
    frame = Image.new("RGBA", size)
    frame.alpha_composite(miner.template_image(rows, colors), corner)
    return frame


def outlined(layer):
    """The layer with a dark line around everything drawn on it, like the buildings."""
    pixels = layer.load()
    edge = [
        (x, y) for y in range(layer.height) for x in range(layer.width)
        if pixels[x, y][3] == 0 and any(
            0 <= x + offset_x < layer.width and 0 <= y + offset_y < layer.height and pixels[x + offset_x, y + offset_y][3] == 255
            for offset_x, offset_y in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
    ]
    for x, y in edge:
        pixels[x, y] = buildings.OUTLINE
    return layer


def put_inside(pixels, x, y, color):
    """Pixel of the edge forest, the part outside the frame is cut off."""
    if 0 <= x < EDGE_FRAME[0] and 0 <= y < EDGE_FRAME[1]:
        pixels[x, y] = color


def edge_trunk(pixels, center, top, shift):
    """Trunk 4 px wide from the ground up to the height top, lit from the left."""
    for height in range(top):
        for across in range(-2, 2):
            tone = LIGHT if across == -2 else DARK if across == 1 else BASE
            put_inside(pixels, center + across, EDGE_FRAME[1] - 1 - height, palette.tone(TRUNK, tone + shift))


def edge_spruce(random_source, center, height, shift):
    """Spruce from tiers of branches, each tier widest at its drooping lower edge, lit from the left."""
    layer = Image.new("RGBA", EDGE_FRAME)
    pixels = layer.load()
    edge_trunk(pixels, center, height - 8, shift)
    tier = 11
    widest = height * 0.19
    # The branches start above the room of the miner
    low = CLEAR_HEIGHT + 4
    crown = height - low
    for level in range(low, height):
        share = (level - low) / crown
        local = (level - low) % tier
        half = widest * (1 - share) * (0.6 + 0.4 * (1 - local / tier)) + 1
        for across in range(-math.ceil(half), math.ceil(half) + 1):
            if abs(across) > half or (local == 0 and random_source.random() < 0.3):
                continue
            tone = LIGHT if across < -half * 0.35 else DARK if across > half * 0.25 else BASE
            if local == 0:
                tone -= 1
            elif local == tier - 1 and across < 0:
                tone += 1
            put_inside(pixels, center + across, EDGE_FRAME[1] - 1 - level, palette.tone(SPRUCE, tone + shift))
    for level in range(height, height + 3):
        put_inside(pixels, center, EDGE_FRAME[1] - 1 - level, palette.tone(SPRUCE, LIGHT + shift))
    return outlined(layer)


def puffs_crown(pixels, random_source, center_x, center_y, radius, count, shift, bottom, bound=None):
    """Crown of round puffs, each lit from above and the left, lower and right puffs darker, its lowest pixel at the bottom."""
    puffs = [
        (
            center_x + random_source.uniform(-0.6, 0.6) * radius,
            center_y + random_source.uniform(-0.5, 0.5) * radius,
            random_source.uniform(0.45, 0.62) * radius,
        )
        for _ in range(count)
    ]
    lift = max(puff_y + puff_radius for _, puff_y, puff_radius in puffs) - bottom
    puffs = [(puff_x, puff_y - lift, puff_radius) for puff_x, puff_y, puff_radius in puffs]
    # Bound is the x the crown must not reach past, with its side: (x, 1) keeps it right of x, (x, -1) left of it
    if bound is not None:
        limit, side = bound
        if side > 0:
            push = max(0, limit - min(puff_x - puff_radius for puff_x, _, puff_radius in puffs))
        else:
            push = min(0, limit - max(puff_x + puff_radius for puff_x, _, puff_radius in puffs))
        puffs = [(puff_x + push, puff_y, puff_radius) for puff_x, puff_y, puff_radius in puffs]
    for y in range(int(center_y - radius * 1.3), int(center_y + radius * 1.3)):
        for x in range(int(center_x - radius * 1.4), int(center_x + radius * 1.4)):
            deepest = None
            for puff_x, puff_y, puff_radius in puffs:
                depth = 1 - math.hypot(x + 0.5 - puff_x, y + 0.5 - puff_y) / puff_radius
                if depth >= 0 and (deepest is None or depth > deepest[0]):
                    deepest = (depth, (x + 0.5 - puff_x) / puff_radius, (puff_y - y - 0.5) / puff_radius, puff_y)
            if deepest is None:
                continue
            _, across, up, puff_y = deepest
            light = up * 0.9 - across * 0.4 - (puff_y - center_y) / radius * 0.5
            tone = LIGHTEST if light > 0.8 else LIGHT if light > 0.25 else BASE if light > -0.35 else DARK
            put_inside(pixels, x, y, palette.tone(FOLIAGE, tone + shift))


def edge_broadleaf(random_source, center, radius, shift):
    """Broadleaf tree, a trunk under a crown of puffs high enough for the miner to stand under it."""
    layer = Image.new("RGBA", EDGE_FRAME)
    pixels = layer.load()
    low = CLEAR_HEIGHT + 4
    edge_trunk(pixels, center, low + radius, shift)
    bottom = EDGE_FRAME[1] - 1 - low
    puffs_crown(pixels, random_source, center + 2, bottom - radius, radius, 9, shift, bottom)
    return outlined(layer)


def edge_bush(random_source, center, radius, shift, side):
    """Bush on the ground, pushed out of the room of the miner at the edge."""
    layer = Image.new("RGBA", EDGE_FRAME)
    # 1 px more for the outline, 1 px for the rounding of a puff edge
    bound = (
        (EDGE_OVERHANG + CLEAR_DISTANCE + 2, 1) if side > 0 else (EDGE_FRAME[0] - EDGE_OVERHANG - CLEAR_DISTANCE - 3, -1)
    )
    bottom = EDGE_FRAME[1] - 1
    puffs_crown(layer.load(), random_source, center, EDGE_FRAME[1] - radius * 0.8, radius, 5, shift - 1, bottom, bound)
    return outlined(layer)


def violations(image, side):
    """Pixels of the forest in the room the miner and his pickaxe need at the edge, there must be none."""
    pixels = image.load()
    edge = EDGE_OVERHANG if side > 0 else EDGE_FRAME[0] - EDGE_OVERHANG
    count = 0
    for height in range(CLEAR_HEIGHT):
        for x in range(EDGE_FRAME[0]):
            inside = x < edge + CLEAR_DISTANCE if side > 0 else x > edge - 1 - CLEAR_DISTANCE
            if inside and pixels[x, EDGE_FRAME[1] - 1 - height][3] > 0:
                count += 1
    return count


def edge_forest(side):
    """Forest from the edge outwards, side 1 right of the world and -1 left of it, the edge EDGE_OVERHANG from the world side."""
    random_source = random.Random("EdgeForest")
    image = Image.new("RGBA", EDGE_FRAME)
    for kind, distance, size, is_back in EDGE_TREES:
        shift = -1 if is_back else 0
        # The trunk is 4 px wide from 2 left of its center -> a trunk at distance 2 starts right on the edge
        center = EDGE_OVERHANG + distance if side > 0 else EDGE_FRAME[0] - EDGE_OVERHANG - distance - 1
        if kind == "spruce":
            layer = edge_spruce(random_source, center, size, shift)
        elif kind == "broadleaf":
            layer = edge_broadleaf(random_source, center, size, shift)
        else:
            layer = edge_bush(random_source, center, size, shift, side)
        image.alpha_composite(layer)
    # A tree moved or grown into the room of the miner would block him or his pickaxe at the edge
    count = violations(image, side)
    if count > 0:
        raise ValueError(f"The forest on side {side} has {count} pixels in the room of the miner")
    return image


def build():
    """Renders every sheet, returns {file name: frames}."""
    random_source = random.Random("Clouds")
    return {
        "Mountains": [mountains()],
        "Forest": [forest()],
        # The right forest first, its edge lies EDGE_OVERHANG from the left of the frame.
        # The left one has its trees in mirrored places, still lit from the left.
        "EdgeForest": [edge_forest(1), edge_forest(-1)],
        "Clouds": [cloud(random_source, *size) for size in CLOUD_SIZES],
        "Bird": [
            framed(frame, {"x": mix(palette.hex_to_rgb(palette.DARKNESS), SKY, BIRD_MIX)}, BIRD_FRAME, (0, 1))
            for frame in BIRD_FRAMES
        ],
        "Leaf": [
            framed(frame, {"L": colors[LIGHT], "B": colors[BASE], "D": colors[DARK]}, LEAF_FRAME, (0, 0))
            for colors in LEAVES
            for frame in LEAF_FRAMES
        ],
    }


def grid(frames, columns):
    """Frames in rows of the given length under each other, Unity slices them by the frame size."""
    rows = [sprites.sheet(frames[start:start + columns]) for start in range(0, len(frames), columns)]
    image = Image.new("RGBA", (rows[0].width, rows[0].height * len(rows)))
    for index, row in enumerate(rows):
        image.paste(row, (0, index * row.height))
    return image


def save(sheets):
    SPRITES.mkdir(parents=True, exist_ok=True)
    for name, frames in sheets.items():
        # A row of leaves for each color, a particle takes a random row and tumbles along it
        image = grid(frames, len(LEAF_FRAMES)) if name == "Leaf" else sprites.sheet(frames)
        sprites.save_sprite(image, SPRITES / f"{name}.png")


# Preview: the view of the camera with the miner on the surface, its middle a block above his feet (CameraFollow)
VIEW = (640, 360)
GROUND = VIEW[1] // 2 + SIZE
WORLD_BLOCKS = 80
# Clouds wrap around after this many pixels
CLOUD_SPAN = 1600
# Each cloud as x, height of its bottom above the surface and its frame in the sheet
CLOUDS = ((60, 150, 0), (430, 118, 2), (700, 172, 1), (980, 132, 3), (1250, 160, 0), (1460, 106, 2))
# Flock of birds: offset of each bird and its phase in the wing beat
FLOCK = ((0, 0, 0.0), (11, -5, 0.3), (21, 3, 0.55), (30, -2, 0.8))


def place(image, sprite, x, y):
    """Sprite over the image at any position, the part outside the image is cut off."""
    x, y = round(x), round(y)
    left, top = max(0, -x), max(0, -y)
    if left >= sprite.width or top >= sprite.height or x >= image.width or y >= image.height:
        return
    image.alpha_composite(sprite, (x + left, y + top), (left, top))


def tiled(image, layer, scrolled, bottom):
    """Layer repeated across the view, moved left by the scrolled pixels, its bottom edge at the given row."""
    x = -(round(scrolled) % layer.width)
    while x < image.width:
        place(image, layer, x, bottom - layer.height)
        x += layer.width


def world_front(sheets):
    """Ground and buildings of the world strip, the sky above them stays clear for the background."""
    rocks = blocks.build()
    foundation_tiles = blocks.build_foundation()
    grass_tiles = blocks.build_grass()
    random_source = random.Random(5)
    image = Image.new("RGBA", (WORLD_BLOCKS * SIZE, VIEW[1]))
    for row, layer in enumerate(["Soil"] * 8 + ["Sandstone"] * 3):
        for x in range(WORLD_BLOCKS):
            if 3 <= x < 37 and row < 3:
                tiles = foundation_tiles
            elif row == 0:
                tiles = grass_tiles
            else:
                tiles = rocks[layer][0]
            image.alpha_composite(tiles[random_source.randrange(blocks.VARIANTS)], (x * SIZE, GROUND + row * SIZE))
    # The biggest heap at blocks 5 to 12, the buildings 1 block after it and 2 blocks apart
    heap = sheets["SpoilHeap"][-1]
    image.alpha_composite(heap, (5 * SIZE, GROUND - heap.height))
    for name, x in (("Warehouse", 14), ("ContractBoard", 24), ("Shop", 29)):
        building = sheets[name][0]
        image.alpha_composite(building, (x * SIZE, GROUND - building.height))
    return image


def view(sheets, front, camera, time, figure, flock_x, gust):
    """One frame of the camera, its left edge at the camera pixel of the world, time in seconds."""
    image = Image.new("RGBA", VIEW, SKY)
    for name in ("Mountains", "Forest"):
        tiled(image, sheets[name][0], camera * SCROLL[name], GROUND + UNDER)
    for x, height, index in CLOUDS:
        screen = (x + CLOUD_WIND * time - camera * SCROLL["Clouds"]) % CLOUD_SPAN - CLOUD_FRAME[0]
        place(image, sheets["Clouds"][index], screen, GROUND - height - CLOUD_FRAME[1])
    if flock_x is not None:
        for across, up, phase in FLOCK:
            # A bird beats its wings a while, then glides on the level frame
            beat = (time * 0.45 + phase) % 1
            frame = (0, 1, 2, 1)[int(time * 9 + phase * 4) % 4] if beat < 0.6 else 1
            bob = 1.5 * math.sin(time * 2.2 + phase * 6)
            place(image, sheets["Bird"][frame], flock_x + across - camera * SCROLL["Birds"], GROUND - 150 + up + bob)
    place(image, front, -camera, 0)
    # Leaves fly in front of the buildings and behind the miner
    for x, height, frame in gust:
        place(image, sheets["Leaf"][frame], x - camera, GROUND - height)
    for layer, x in figure:
        place(image, layer, x - camera, GROUND - miner.CELL)
    return image


def walk(time):
    """Feet of the miner and his frame, he walks right from column 8 for 5 s at 5 blocks per second, then stands."""
    feet = 8 * SIZE + SIZE / 2 + 80 * min(time, 5.0)
    if time < 5.0:
        pose = miner.POSES["Walk"][int(time * miner.WALK_FRAMES_PER_SECOND) % len(miner.POSES["Walk"])]
    else:
        pose = miner.POSES["Idle"][int(time * 2) % len(miner.POSES["Idle"])]
    return feet, [(miner.legs(pose), feet - miner.CELL / 2), (miner.body(pose, 1), feet - miner.CELL / 2)]


def camera_at(feet):
    """Left edge of the camera centered on the feet, held inside the world strip."""
    return min(max(feet - VIEW[0] / 2, 0), WORLD_BLOCKS * SIZE - VIEW[0])


def leaves(time, start):
    """Leaves of a gust near the ground, the wind carries them right with a sway, each tumbles at its own pace."""
    random_source = random.Random("Gust")
    gust = []
    for index in range(8):
        speed = random_source.uniform(110, 140)
        # 1 to 4 blocks above the ground, the leaves do not sink
        height = random_source.uniform(16, 64)
        delay = index * 0.35
        phase = random_source.uniform(0, 2 * math.pi)
        variant = random_source.randrange(len(LEAVES))
        flown = time - start - delay
        if flown < 0:
            continue
        gust.append((
            camera_at(walk(start)[0]) - 8 + speed * flown,
            height + 6 * math.sin(flown * 4 + phase),
            variant * len(LEAF_FRAMES) + int(flown * 9 + phase) % len(LEAF_FRAMES),
        ))
    return gust


def surface_view(sheets, front):
    """Camera view at the buildings with the miner standing on the grass, the view of every preview of the surface."""
    feet = 19 * SIZE + SIZE / 2
    pose = miner.POSES["Idle"][0]
    figure = [(miner.legs(pose), feet - miner.CELL / 2), (miner.body(pose, 1), feet - miner.CELL / 2)]
    camera = camera_at(feet)
    return view(sheets, front, camera, 0, figure, camera * SCROLL["Birds"] + 420, [])


def preview(sheets, building_sheets):
    """Sprites on the sky, then the camera view at the buildings, all at twice the game's pixels."""
    scale = 2
    label_width = 150
    font = ImageFont.load_default(14)

    def enlarged(image, factor):
        on_sky = Image.new("RGBA", image.size, SKY)
        on_sky.alpha_composite(image)
        return on_sky.resize((image.width * factor, image.height * factor), Image.NEAREST)

    rows = [
        ("Mountains", [enlarged(sheets["Mountains"][0], scale)]),
        ("Forest", [enlarged(sheets["Forest"][0], scale)]),
        ("EdgeForest", [enlarged(sprites.sheet(sheets["EdgeForest"]), scale)]),
        ("Clouds", [enlarged(sprites.sheet(sheets["Clouds"]), scale)]),
        ("Bird, Leaf", [enlarged(sprites.sheet(sheets["Bird"]), 6), enlarged(grid(sheets["Leaf"], len(LEAF_FRAMES)), 6)]),
    ]
    front = world_front(building_sheets)
    scene = surface_view(sheets, front)
    rows.append(("Camera view", [scene.resize((VIEW[0] * scale, VIEW[1] * scale), Image.NEAREST)]))

    result = Image.new(
        "RGB",
        (
            label_width + max(sum(image.width + 16 for image in images) for _, images in rows),
            16 + sum(max(image.height for image in images) + 16 for _, images in rows),
        ),
        sprites.PREVIEW_BACKGROUND
    )
    draw = ImageDraw.Draw(result)
    top = 16
    for name, images in rows:
        draw.text((16, top + 4), name, font=font, fill=sprites.PREVIEW_LABEL)
        left = label_width
        for image in images:
            result.paste(image, (left, top))
            left += image.width + 16
        top += max(image.height for image in images) + 16
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "background.png")

    # 10 s at 15 frames per second: 5 s of walking, then a gust while the miner stands
    frames = []
    for index in range(150):
        time = index / 15
        feet, figure = walk(time)
        camera = camera_at(feet)
        flock_x = camera_at(walk(2.5)[0]) * SCROLL["Birds"] + 680 - 60 * (time - 2.5) if time >= 2.5 else None
        frame = view(sheets, front, camera, time, figure, flock_x, leaves(time, 5.5))
        frames.append(frame.resize((VIEW[0] * scale, VIEW[1] * scale), Image.NEAREST).convert("RGB"))
    frames[0].save(sprites.PREVIEWS / "background.gif", save_all=True, append_images=frames[1:], duration=67, loop=0)


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built, buildings.build())
