"""
Background of the main menu in Meine Mine: the timbered entrance of an adit in a hillside at dusk (game.md 10).

Run from the repo root: python art/menu.py
The menu tells nothing of the game, the stars, the forest and the adit give it the mood of nature and mining.
The whole menu has pixels of 2 x 2 in the view, the background as well as the buttons, so their pixels are the same size.
The title in VT323 is on a board resting on the cap beam, the buttons stand in the adit right under it.
Light of torches out of sight fills the entrance of the tunnel, it darkens in steps all the way to its middle.
A path of trodden earth leads out of the adit, the dusk lights it and the light of the torches falls on its first rows.
Clouds of the game float in the sky, all in one purple of dusk.
The background moves: the torch light flickers by brightness only and the stars blink.
The clouds stand, moving in pixels of 2 x 2 they jumped and broke the layout of the sky.
The sprites go to MeineMine/Assets/Sprites/MainMenu, Unity lays the stars, the flicker and the buttons over them.
The animation goes to art/previews/menu.gif at 2x of the view.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

import background
import blocks
import icons
import key_image
import lighting_preview
import miner
import palette
import screens
import sprites
import ui
from palette import BASE, DARK, DARKEST, LIGHT

SIZE = sprites.SIZE
VIEW = background.VIEW
MENU_SCALE = 2
ART = (VIEW[0] // MENU_SCALE, VIEW[1] // MENU_SCALE)
SPRITES = sprites.SPRITES / "MainMenu"
PREVIEW = sprites.PREVIEWS / "menu.gif"
BACKGROUND = background.build()

TITLE = "Meine Mine"
# In pixels of the menu, the view has them twice as large, both are multiples of the 12.5 of VT323
TITLE_SIZE = 25
TITLE_FONT = ImageFont.truetype(str(icons.FONT), TITLE_SIZE * MENU_SCALE)
LABEL_FONT = ImageFont.truetype(str(icons.FONT), 12.5 * MENU_SCALE)
TITLE_INK = palette.hex_to_rgb(ui.BUTTON_INKS["Normal"]) + (255,)
# The outline is one pixel of the letters, so the title reads on any background
TITLE_OUTLINE = round(TITLE_SIZE * MENU_SCALE / 12.5)
BUTTONS = ("Nová hra", "Nastavenia", "Koniec")
# The label fills the button, 8 px of the menu on each side of the longest one
BUTTON_WIDTH = max(round(screens.FONT.getlength(label)) for label in BUTTONS) + 2 * 8
BUTTONS_STEP = screens.PAUSE_BUTTONS_STEP
BUTTONS_HEIGHT = (len(BUTTONS) - 1) * BUTTONS_STEP + ui.BUTTON_HEIGHT
TITLE_BOX = TITLE_FONT.getbbox(TITLE)
TITLE_HEIGHT = math.ceil((TITLE_BOX[3] - TITLE_BOX[1]) / MENU_SCALE)

# Sky over a hillside, the adit opens in its middle and its timber frame stands on the ground at the bottom
HILL_TOP = 80
GROUND = 172
OPENING = (106, 84)
OPENING_LEFT = (ART[0] - OPENING[0]) // 2
OPENING_RIGHT = OPENING_LEFT + OPENING[0]
OPENING_TOP = GROUND - OPENING[1]
BEAM = screens.BEAM
OVERHANG = screens.OVERHANG
# The board with the title rests on the cap beam, the buttons stand in the middle of the opening
BOARD = ui.panel(TITLE_BOX[2] // MENU_SCALE + 18, TITLE_HEIGHT + 12)
BOARD_TOP = OPENING_TOP - BEAM - BOARD.height + 1
TITLE_MIDDLE = OPENING_TOP - BEAM - BOARD.height // 2
BUTTONS_TOP = OPENING_TOP + (OPENING[1] - BUTTONS_HEIGHT) // 2
# Colours outside the GDD palette are picked for the menu here (assets.md 2).
# Bands of the sky from the top, the last one at the horizon behind the hill: height and colour.
# The horizon is warm, without the gold of a sunset.
# The bands beside the clouds stay dark, a purple band there would blend with them.
DUSK_SKY = (
    (10, "1C2140"),
    (8, "28294F"),
    (7, "3B315D"),
    (5, "583766"),
    (4, "7D4065"),
    (4, "A54B60"),
    (4, "C45A58"),
    (60, "D66E50"),
)
# Clouds of the game: the sprite and the left bottom corner of its frame, the whole cloud lies in the menu
CLOUDS = ((1, (6, 24)), (2, (150, 18)), (3, (226, 22)))
# One colour for the whole cloud, the menu stays calm
CLOUD_COLOR = "6E3F6C"
# None lies under a cloud, Unity lays the stars over the whole background
STARS = ((20, 6), (96, 4), (131, 19), (176, 9), (214, 3), (247, 16), (284, 7), (306, 21), (8, 20))
# Dusk dims the world to a cool blue and the forest to a dark shape, the torches light the adit warm
DUSK = (0.5, (0.7, 0.75, 1.0))
NEAR = (0.22, 0.22, 0.34)
WARM = lighting_preview.tint_of(palette.LAMP, lighting_preview.WARM_TINT)
DARKNESS = palette.hex_to_rgb(palette.DARKNESS)

# Walls, ceiling and floor of the tunnel meet in the middle of the opening.
# A pixel across is worth less depth than a pixel down, the tunnel has the shape of the opening.
VANISHING = ((OPENING_LEFT + OPENING_RIGHT) / 2, OPENING_TOP + OPENING[1] / 2)
ACROSS = OPENING[0] / OPENING[1]
# The torch light comes from the walls right inside the entrance, so it stays in the adit and the hill keeps the dusk.
# The torches themselves are not drawn.
TORCHES = ((OPENING_LEFT + 5, OPENING_TOP + 30), (OPENING_RIGHT - 5, OPENING_TOP + 30))
TORCH_REACH = 70
# Light of the torches at the entrance of the tunnel
TUNNEL_LEVEL = 0.62
PATH_LEVEL = 0.7
# The dusk gets this far onto the floor inside, the torch light this far onto the path outside
DUSK_INSIDE = 6
TORCHES_OUTSIDE = 8
# Light changes in these levels, a pixel between two of them takes one in a checker like the bands of the sky
LIGHT_LEVELS = 9

# The animation repeats after LOOP seconds, the flicker and the stars fit in it
LOOP = 8
FRAMES_PER_SECOND = 20
# Flicker as LightingView does it: share of brightness lost at the deepest, points of the noise per second
FLICKER_DEPTH = 0.08
FLICKER_SPEED = 4
# A star blinks once in its period of seconds: it fades this far into the sky and back in STAR_BLINK seconds
STAR = (236, 232, 214)
STAR_FADE = 0.8
STAR_PERIODS = (4, 8)
STAR_BLINK = 0.3


def steady(level, tint=DUSK[1]):
    """Light of the same level and tint on every pixel."""
    return lambda x, y: (level, tint)


def checker(share, x, y):
    """A share of light 0..1 in LIGHT_LEVELS levels, a pixel between two of them gets one in a checker."""
    step = 0.25 if (x + y) % 2 == 0 else 0.75
    return min(LIGHT_LEVELS - 1, math.floor(share * (LIGHT_LEVELS - 1) + step)) / (LIGHT_LEVELS - 1)


def toned(image, light_of):
    """Every pixel at its light level and tint, as key_image.lit tones a cell, a pixel without light sinks into the dark."""
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            if alpha == 0:
                continue
            level, tint = light_of(x, y)
            color = [channel * level * share for channel, share in zip((red, green, blue), tint)]
            if level < 0.9:
                mix = min(0.75, (1 - level) * 0.7)
                color = [value * (1 - mix) + dark * mix for value, dark in zip(color, DARKNESS)]
            pixels[x, y] = tuple(round(value) for value in color) + (alpha,)
    return image


def added(warm, warm_share, dusk, dusk_share):
    """Torch light and dusk add up on the dark of the palette, so the darkest pixel of the tunnel is the dark itself."""
    return tuple(
        min(255, round(dark + (torch - dark) * warm_share + (sky - dark) * dusk_share))
        for torch, sky, dark in zip(warm, dusk, DARKNESS)
    ) + (255,)


def multiplied(image, factors):
    """The layer darkened channel by channel, for a background far away in the dusk."""
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            pixels[x, y] = (round(red * factors[0]), round(green * factors[1]), round(blue * factors[2]), alpha)
    return image


def dusk_cloud(sprite):
    """A cloud of the game at dusk in CLOUD_COLOR, shade from the light of the sprite, so the puffs stay round."""
    image = sprite.copy()
    pixels = image.load()
    brightest = max(red + green + blue for red, green, blue, alpha in image.get_flattened_data() if alpha)
    for x in range(image.width):
        for y in range(image.height):
            if pixels[x, y][3]:
                shade = (sum(pixels[x, y][:3]) / brightest) ** 0.5
                pixels[x, y] = tuple(round(channel * shade) for channel in palette.hex_to_rgb(CLOUD_COLOR)) + (pixels[x, y][3],)
    return image


def sky_bands():
    """Bands of the sky at dusk with a checker of pixels between them."""
    image = Image.new("RGBA", ART)
    pixels = image.load()
    top = 0
    colors = [palette.hex_to_rgb(color) + (255,) for _, color in DUSK_SKY]
    for index, (height, _) in enumerate(DUSK_SKY):
        for y in range(top, min(top + height, ART[1])):
            for x in range(ART[0]):
                # The first row of a band mixes it with the band above
                above = index > 0 and y == top and (x + y) % 2 == 0
                pixels[x, y] = colors[index - 1] if above else colors[index]
        top += height
    return image


def clouds():
    """Clouds of the game at dusk in their places, on a layer of the whole menu: a frame reaches over its top."""
    image = Image.new("RGBA", ART)
    for sprite, (left, bottom) in CLOUDS:
        placed = Image.new("RGBA", ART)
        placed.paste(dusk_cloud(BACKGROUND["Clouds"][sprite]), (left, bottom - background.CLOUD_FRAME[1]))
        image.alpha_composite(placed)
    return image


def dusk_sky(bands, cloud_layer, time):
    """The sky at a time in seconds: stars in the darkest bands blink, each at its own moment, clouds cover them."""
    image = bands.copy()
    pixels = image.load()
    random_source = random.Random("Stars")
    for x, y in STARS:
        period = random_source.choice(STAR_PERIODS)
        # Seconds from the blink of the star, the nearer one of the two in its period
        since = (time - random_source.random() * period) % period
        fade = STAR_FADE * max(0.0, 1 - min(since, period - since) / (STAR_BLINK / 2))
        pixels[x, y] = tuple(round(star + (sky - star) * fade) for star, sky in zip(STAR, pixels[x, y][:3])) + (255,)
    image.alpha_composite(cloud_layer)
    return image


def flicker(time, torch):
    """
    Brightness of a torch 1 - FLICKER_DEPTH..1 like FlickerOf in LightingView, each torch has its own noise.
    Smooth noise of FLICKER_SPEED points a second stands in for Mathf.PerlinNoise, it repeats after LOOP.
    """
    random_source = random.Random(torch)
    points = [random_source.random() for _ in range(LOOP * FLICKER_SPEED)]
    position = time * FLICKER_SPEED
    index = math.floor(position)
    along = position - index
    start, end = points[index % len(points)], points[(index + 1) % len(points)]
    return 1 - FLICKER_DEPTH * (start + (end - start) * along * along * (3 - 2 * along))


def hill():
    """Blocks of the hillside: a row of grass, soil under it."""
    variants = random.Random(3)
    image = Image.new("RGBA", (ART[0], (ART[1] - HILL_TOP) // SIZE * SIZE + SIZE))
    for row in range(image.height // SIZE):
        for column in range(ART[0] // SIZE):
            variant = variants.randrange(blocks.VARIANTS)
            tile = key_image.GRASS[variant] if row == 0 else key_image.ROCKS["Soil"][0][variant]
            image.alpha_composite(tile, (column * SIZE, row * SIZE))
    return image


def earth(width, height, random_source):
    """Trodden earth of the path and the floor, calm: soil with low contrast, short streaks along it and a few dark crumbs."""
    soil = palette.ramp(palette.SOIL, 0.5)
    image = Image.new("RGBA", (width, height), soil[BASE])
    pixels = image.load()
    for _ in range(width * height // 18):
        x, y = random_source.randrange(width), random_source.randrange(height)
        for along in range(random_source.randint(2, 5)):
            if x + along < width:
                pixels[x + along, y] = soil[random_source.choice((DARK, DARK, LIGHT))]
    for _ in range(width * height // 60):
        pixels[random_source.randrange(width), random_source.randrange(height)] = soil[DARKEST]
    return image


def portal():
    """Timber frame of the adit: two posts and a cap beam reaching past them, pegs in the joints as on the screen frame."""
    random_source = random.Random("Adit")
    width, height = OPENING[0] + 2 * (BEAM + OVERHANG), OPENING[1] + BEAM
    image = Image.new("RGBA", (width, height))
    for left in (OVERHANG, width - OVERHANG - BEAM):
        image.alpha_composite(screens.beam(BEAM, height - BEAM + 1, random_source), (left, BEAM - 1))
    image.alpha_composite(screens.beam(width, BEAM, random_source), (0, 0))
    for left in (OVERHANG, width - OVERHANG - BEAM):
        screens.peg(image, left + BEAM // 2 - 2, BEAM // 2 - 2)
    return image


def nearness(x, y):
    """1 at the nearer torch, 0 at its reach and beyond."""
    return max(max(0.0, 1 - math.hypot(x - torch_x, y - torch_y) / TORCH_REACH) for torch_x, torch_y in TORCHES)


def depth(x, y):
    """How deep a pixel of the opening lies in the tunnel, 0 at the entrance, and if it is floor."""
    sides = min(x, OPENING[0] - 1 - x) / ACROSS
    ground = OPENING[1] - 1 - y
    return min(sides, y, ground), ground < min(sides, y)


def torch_share(x, y, position):
    """Share of the torch light at a pixel of the menu: it fades all the way to the middle, more so far from a torch."""
    return (1 - position / (OPENING[1] / 2)) ** 5 * (0.45 + 0.55 * nearness(x, y))


def tunnel(lit):
    """
    The opening as a tunnel going in: walls and ceiling of the soil of the hill, floor of the earth of the path.
    The floor gets the dusk for a few px from the entrance, so its first row goes on as the path.
    Unlit, the torches give no light and the tunnel keeps only the dusk on its floor.
    """
    rock = Image.new("RGBA", OPENING)
    for x in range(0, OPENING[0], SIZE):
        for y in range(0, OPENING[1], SIZE):
            rock.alpha_composite(key_image.ROCKS["Soil"][0][(x // SIZE + y // SIZE) % blocks.VARIANTS], (x, y))
    floor = earth(*OPENING, random.Random("Floor"))
    rock_warm = toned(rock, steady(TUNNEL_LEVEL, WARM)).load()
    floor_warm = toned(floor.copy(), steady(TUNNEL_LEVEL, WARM)).load()
    floor_dusk = toned(floor, steady(PATH_LEVEL)).load()
    image = Image.new("RGBA", OPENING)
    pixels = image.load()
    for y in range(OPENING[1]):
        for x in range(OPENING[0]):
            position, is_floor = depth(x, y)
            spot = (OPENING_LEFT + x, OPENING_TOP + y)
            warm_share = checker(torch_share(*spot, position), *spot) if lit else 0
            if is_floor:
                dusk_share = checker(max(0.0, 1 - position / DUSK_INSIDE) ** 1.5, *spot)
                pixels[x, y] = added(floor_warm[x, y], warm_share, floor_dusk[x, y], dusk_share)
            else:
                pixels[x, y] = added(rock_warm[x, y], warm_share, DARKNESS, 0)
    return image


def along_tunnel(y, x_on_ground):
    """X at row y of the line from the vanishing point through a point on the ground."""
    vanishing_x, vanishing_y = VANISHING
    return vanishing_x + (x_on_ground - vanishing_x) * (y - vanishing_y) / (GROUND - vanishing_y)


def path(image, lit):
    """
    Path under the adit only: the posts stand on it and it widens towards the viewer along the lines of the tunnel.
    The dusk lights it, the light of the torches falls from the adit on its first rows when lit.
    """
    random_source = random.Random("Path")
    texture = earth(ART[0], ART[1] - GROUND, random_source)
    warm = toned(texture.copy(), steady(TUNNEL_LEVEL, WARM)).load()
    dusk = toned(texture, steady(PATH_LEVEL)).load()
    pixels = image.load()
    for row in range(ART[1] - GROUND):
        y = GROUND + row
        # The edge wanders a pixel, a trodden path has no straight sides
        left = round(along_tunnel(y, OPENING_LEFT - BEAM)) - random_source.randint(0, 1)
        right = round(along_tunnel(y, OPENING_RIGHT + BEAM)) + random_source.randint(0, 1)
        for x in range(left, right):
            # The light leaves the adit at the nearest pixel of its floor
            exit_x = min(max(x, OPENING_LEFT), OPENING_RIGHT - 1)
            reach = max(0.0, 1 - math.hypot(x - exit_x, y - GROUND + 1) / TORCHES_OUTSIDE)
            warm_share = checker(torch_share(exit_x, GROUND - 1, 0) * reach, x, y) if lit else 0
            pixels[x, y] = added(warm[x, row], warm_share, dusk[x, row], 1)


def land(lit):
    """Forest, hill, the adit with the board and the path in front of the sky, the torches light the adit when lit."""
    image = Image.new("RGBA", ART)
    forest = BACKGROUND["Forest"][0].crop((200, 0, 200 + ART[0], 72))
    image.alpha_composite(multiplied(forest, NEAR), (0, HILL_TOP + 14 - 72))
    for layer, position, light in (
        (hill(), (0, HILL_TOP), steady(DUSK[0])),
        # The whole frame stays in the dusk, its posts take no light from the tunnel (game.md 10)
        (portal(), (OPENING_LEFT - BEAM - OVERHANG, OPENING_TOP - BEAM), steady(DUSK[0])),
        (BOARD, ((ART[0] - BOARD.width) // 2, BOARD_TOP), steady(DUSK[0])),
    ):
        placed = Image.new("RGBA", ART)
        placed.alpha_composite(layer, position)
        image.alpha_composite(toned(placed, light))
    image.paste(tunnel(lit), (OPENING_LEFT, OPENING_TOP))
    path(image, lit)
    return image


def left_torch_share():
    """Share of the left torch in the light of each pixel, the nearer torch has more -> their flickers blend without a seam."""
    share = Image.new("L", ART)
    pixels = share.load()
    (left_x, left_y), (right_x, right_y) = TORCHES
    for y in range(ART[1]):
        for x in range(ART[0]):
            left, right = math.hypot(x - left_x, y - left_y), math.hypot(x - right_x, y - right_y)
            pixels[x, y] = round(255 * right / (left + right))
    return share


def picture():
    """The background of the sprite: sky, clouds and the land lit by the torches, without the stars."""
    image = sky_bands()
    image.alpha_composite(clouds())
    image.alpha_composite(land(True))
    return image


def unlit_frames():
    """
    A frame for each torch: the land without torch light where the torches light it, the share of the torch in alpha.
    Unity lays them over the background with alpha by the flicker, the same blend as in animation().
    """
    lit, unlit = land(True).load(), land(False).load()
    left_share = left_torch_share().load()
    frames = [Image.new("RGBA", ART) for _ in TORCHES]
    for y in range(ART[1]):
        for x in range(ART[0]):
            if lit[x, y] != unlit[x, y]:
                for frame, share in zip(frames, (left_share[x, y], 255 - left_share[x, y])):
                    frame.putpixel((x, y), unlit[x, y][:3] + (share,))
    return frames


def animation():
    """Frames of the menu over LOOP seconds in pixels of the view."""
    bands, cloud_layer = sky_bands(), clouds()
    lit, unlit = land(True), land(False)
    left_share = left_torch_share()
    title_image = title()
    frames = []
    for index in range(LOOP * FRAMES_PER_SECOND):
        time = index / FRAMES_PER_SECOND
        image = dusk_sky(bands, cloud_layer, time)
        # The flicker takes away a share of the torch light only, the steps of light stay put as in the game
        left, right = (Image.blend(unlit, lit, flicker(time, torch)) for torch in range(len(TORCHES)))
        image.alpha_composite(Image.composite(left, right, left_share))
        frames.append(menu(image, title_image))
    return frames


def title():
    """
    The title with its outline in pixels of the view, smoothed like TextMeshPro, the sprite is centred on the board.
    Each layer is a colour with the letters as alpha, so the sprite blends over the board like letters drawn on it.
    """
    image = Image.new("RGBA", (TITLE_BOX[2] - TITLE_BOX[0] + 2 * TITLE_OUTLINE, TITLE_BOX[3] - TITLE_BOX[1] + 2 * TITLE_OUTLINE))
    outline = [((x, y), miner.OUTLINE) for x in (-TITLE_OUTLINE, 0, TITLE_OUTLINE) for y in (-TITLE_OUTLINE, 0, TITLE_OUTLINE)]
    for (x, y), ink in outline + [((0, 0), TITLE_INK)]:
        letters = Image.new("L", image.size)
        ImageDraw.Draw(letters).text(
            (TITLE_OUTLINE - TITLE_BOX[0] + x, TITLE_OUTLINE - TITLE_BOX[1] + y),
            TITLE,
            font=TITLE_FONT,
            fill=255
        )
        layer = Image.new("RGBA", image.size, ink)
        layer.putalpha(letters)
        image.alpha_composite(layer)
    return image


def menu(art, title_image):
    """
    The background at 2x with the title over the buttons in the middle.
    Labels are drawn in pixels of the view and smoothed like TextMeshPro, buttons are their sprite at 2x.
    """
    image = art.resize(VIEW, Image.NEAREST)
    draw = ImageDraw.Draw(image)
    image.alpha_composite(title_image, ((VIEW[0] - title_image.width) // 2, TITLE_MIDDLE * MENU_SCALE - title_image.height // 2))
    button = ui.button("Normal", BUTTON_WIDTH, ui.BUTTON_HEIGHT)
    button = button.resize((button.width * MENU_SCALE, button.height * MENU_SCALE), Image.NEAREST)
    for row, label in enumerate(BUTTONS):
        top = (BUTTONS_TOP + row * BUTTONS_STEP) * MENU_SCALE
        image.alpha_composite(button, ((VIEW[0] - button.width) // 2, top))
        # The label sits on the baseline of a button of the game, 6 px of the menu over its bottom
        draw.text(
            (VIEW[0] // 2, top + (ui.BUTTON_HEIGHT - 6) * MENU_SCALE),
            label,
            font=LABEL_FONT,
            fill=palette.hex_to_rgb(ui.BUTTON_INKS["Normal"]),
            anchor="ms"
        )
    return image


def exact(view):
    """A frame of a GIF in the exact colours of a view with 256 colours at most, Pillow maps to a palette only roughly."""
    colors = [color for _, color in view.getcolors(256)]
    indexes = {color: index for index, color in enumerate(colors)}
    frame = Image.new("P", view.size)
    frame.putdata([indexes[color] for color in view.get_flattened_data()])
    frame.putpalette([channel for color in colors for channel in color])
    return frame


def changed(view, before):
    """A frame of the pixels that differ from before in their exact colours, the others transparent at index 0."""
    indexes = {}
    frame = Image.new("P", view.size)
    frame.putdata([
        0 if color == old else indexes.setdefault(color, len(indexes) + 1)
        for color, old in zip(view.get_flattened_data(), before.get_flattened_data())
    ])
    frame.putpalette([0, 0, 0] + [channel for color in indexes for channel in color])
    frame.info["transparency"] = 0
    return frame


def save():
    """The background at the pixels of the menu, the adit unlit for each torch on a sheet and the title at the pixels of the view."""
    SPRITES.mkdir(parents=True, exist_ok=True)
    sprites.save_sprite(picture(), SPRITES / "MenuBackground.png")
    sprites.save_sprite(sprites.sheet(unlit_frames()), SPRITES / "Unlit.png")
    sprites.save_sprite(title(), SPRITES / "Title.png")


if __name__ == "__main__":
    save()
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    views = [frame.convert("RGB") for frame in animation()]
    # A frame of a GIF holds 256 colours, a view of the menu up to 340 -> the loop starts at the view with the fewest.
    # Every next frame draws only the pixels that changed, so it needs only their colours.
    start = min(range(len(views)), key=lambda index: len(views[index].getcolors(VIEW[0] * VIEW[1])))
    views = views[start:] + views[:start]
    frames = [exact(views[0])] + [changed(view, before) for before, view in zip(views, views[1:])]
    frames = [frame.resize((VIEW[0] * screens.SCALE, VIEW[1] * screens.SCALE), Image.NEAREST) for frame in frames]
    frames[0].save(
        PREVIEW,
        save_all=True,
        append_images=frames[1:],
        duration=1000 // FRAMES_PER_SECOND,
        loop=0,
        disposal=1
    )
