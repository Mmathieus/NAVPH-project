"""
Ore overlays of Meine Mine, 16 x 16 px with transparency, laid over any rock, with a preview.

Run from the repo root: python art/ores.py
Every ore gets a sheet of 3 variants in MeineMine/Assets/Sprites/Blocks/, the preview goes to art/previews/ores.png.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

import blocks
import palette
import sprites

SIZE = sprites.SIZE

# Grain shapes, digits are tones of the ore ramp from 0 darkest to 4 lightest.
# o is the outline, a dot stays transparent, every pixel keeps the color of its ore.
SMALL_GRAINS = ((".oo.", "o43o", "o21o", ".oo."), (".o.", "o3o", ".o."), (".oo.", "o32o", ".oo."))
COAL_CHUNKS = ((".00.", "0310", "0110", ".00."), ("000", "031", "000"), (".0", "03", "0."))
DIAMOND_CRYSTALS = ((".o.", "o4o", "o2o", ".o."), (".o.", "o4o", "o1o", ".o."), (".o.", "o3o", ".o."))

# Rocks an ore can lie in by its depth range in GDD 6.2 and boundaries that wave by 3 blocks, the main rock first
HOSTS = {
    "Coal": ("Sandstone", "Limestone"),
    "CopperOre": ("Sandstone", "Limestone"),
    "IronOre": ("Limestone", "Sandstone", "Granite"),
    "SilverOre": ("Limestone", "Granite"),
    "GoldOre": ("Granite", "Limestone"),
    "Diamond": ("Granite",),
}


def colors_of(color, outline_step=-3.5, outline_alpha=255):
    """Colors of the grain letters, the ore ramp by digit and an outline darker by outline_step."""
    tones = palette.ramp(color, 1.1)
    outline = palette.shade(color, outline_step)[:3] + (outline_alpha,)
    return {str(index): tone for index, tone in enumerate(tones)} | {"o": outline}


def mirrored(shape, flip):
    return tuple(row[::-1] for row in shape) if flip else shape


def vein_cells(random_source, horizontal, taken):
    """Short thin crack, 4 to 7 px of a slightly wandering line, sometimes with a 2 px branch."""
    for _ in range(200):
        angle = random_source.uniform(-0.4, 0.4) if horizontal else random_source.uniform(0, math.pi)
        x, y = random_source.uniform(3, 13), random_source.uniform(3, 13)
        cells = []
        for _ in range(random_source.randint(4, 7)):
            cells.append((int(x), int(y)))
            angle += random_source.uniform(-0.5, 0.5)
            x, y = x + math.cos(angle), y + math.sin(angle)
        if random_source.random() < 0.5:
            branch_x, branch_y = cells[len(cells) // 2]
            turn = angle + random_source.choice((-1, 1))
            cells += [(int(branch_x + math.cos(turn) * step), int(branch_y + math.sin(turn) * step)) for step in (1, 2)]
        cells = set(cells)
        if all(1 <= cell_x < SIZE - 1 and 1 <= cell_y < SIZE - 1 for cell_x, cell_y in cells) and not cells & taken:
            return cells
    return set()


def around(cells, reach):
    """Cells within reach of a set, not in it, clipped to the tile."""
    near = set()
    for x, y in cells:
        for offset_x in range(-reach, reach + 1):
            for offset_y in range(-reach, reach + 1):
                if abs(offset_x) + abs(offset_y) <= reach and 0 <= x + offset_x < SIZE and 0 <= y + offset_y < SIZE:
                    near.add((x + offset_x, y + offset_y))
    return near - cells


def vein_marks(random_source, cells):
    """Tone marks of a thin crack, base color with a lighter pixel here and there."""
    return {cell: "3" if random_source.random() < 0.3 else "2" for cell in cells}


class Overlay:
    """Ore overlay drawn in layers, grains keep clear of everything placed before them."""

    def __init__(self, random_source):
        self.random_source = random_source
        self.image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        self.taken = set()

    def paint(self, cells, color):
        for cell in cells:
            self.image.putpixel(cell, color)

    def vein(self, colors, horizontal, halo=None):
        """Thin crack with a rim 1 px wide in the outline color, or in halo when it is given."""
        cells = vein_cells(self.random_source, horizontal, self.taken)
        self.paint(around(cells, 1), colors["o"] if halo is None else halo)
        for cell, mark in vein_marks(self.random_source, cells).items():
            self.image.putpixel(cell, colors[mark])
        self.taken |= cells | around(cells, 1)

    def grains(self, shapes, colors, count):
        """Up to count grains at random places, each with 1 px of free room around it."""
        placed, tries = 0, 0
        while placed < count and tries < 400:
            tries += 1
            shape = mirrored(self.random_source.choice(shapes), self.random_source.random() < 0.5)
            width, height = len(shape[0]), len(shape)
            left, top = self.random_source.randrange(1, SIZE - width), self.random_source.randrange(1, SIZE - height)
            area = {(left + x, top + y) for x in range(-1, width + 1) for y in range(-1, height + 1)}
            if area & self.taken:
                continue
            self.taken |= area
            for y, row in enumerate(shape):
                for x, mark in enumerate(row):
                    if mark != ".":
                        self.image.putpixel((left + x, top + y), colors[mark])
            placed += 1


def coal(random_source):
    """Short flat cracks along the bedding of sandstone and a few small chunks."""
    overlay = Overlay(random_source)
    colors = colors_of(palette.COAL, -2, 110)
    for _ in range(random_source.randint(1, 2)):
        overlay.vein(colors, True)
    overlay.grains(COAL_CHUNKS, colors, random_source.randint(2, 3))
    return overlay.image


def copper(random_source):
    """A crack or two of green malachite and small nodules."""
    overlay = Overlay(random_source)
    colors = colors_of(palette.COPPER, -3.5, 150)
    for _ in range(random_source.randint(1, 2)):
        overlay.vein(colors, False)
    overlay.grains(SMALL_GRAINS, colors, 3)
    return overlay.image


def iron(random_source):
    """A rusty crack that stains the rock right around it, small grains."""
    overlay = Overlay(random_source)
    colors = colors_of(palette.IRON, -2.5, 150)
    overlay.vein(colors, False, palette.hex_to_rgb(palette.IRON) + (70,))
    overlay.grains(SMALL_GRAINS, colors, random_source.randint(3, 4))
    return overlay.image


def silver(random_source):
    """A thin crack of native silver and small grains, the outline keeps them clear of light limestone."""
    overlay = Overlay(random_source)
    colors = colors_of(palette.SILVER, -4.8)
    overlay.vein(colors, False)
    overlay.grains(SMALL_GRAINS, colors, random_source.randint(3, 4))
    return overlay.image


def gold(random_source):
    """A thin crack of gold and small nuggets."""
    overlay = Overlay(random_source)
    colors = colors_of(palette.GOLD, -3.5, 150)
    overlay.vein(colors, False)
    overlay.grains(SMALL_GRAINS, colors, random_source.randint(3, 4))
    return overlay.image


def diamond(random_source):
    """No crack, many tiny crystals scattered through the granite."""
    overlay = Overlay(random_source)
    overlay.grains(DIAMOND_CRYSTALS, colors_of(palette.DIAMOND), random_source.randint(5, 7))
    return overlay.image


ORES = {
    "Coal": coal,
    "CopperOre": copper,
    "IronOre": iron,
    "SilverOre": silver,
    "GoldOre": gold,
    "Diamond": diamond,
}


def build():
    """Renders every ore, returns {name: overlays}."""
    ores = {}
    for name, generate in ORES.items():
        # Own random source per ore -> a change to one ore leaves the others as they are
        random_source = random.Random(name)
        ores[name] = [generate(random_source) for _ in range(blocks.VARIANTS)]
    return ores


def save(ores):
    blocks.SPRITES.mkdir(parents=True, exist_ok=True)
    for name, overlays in ores.items():
        sprites.save_sprite(sprites.sheet(overlays), blocks.SPRITES / f"{name}.png")


def dimmed(tile, level, dark):
    """Tile at a light step, the same way as in lighting_preview.py without the tint."""
    lit = Image.new("RGBA", tile.size)
    lit.putdata([(round(red * level), round(green * level), round(blue * level), 255)
                 for red, green, blue, _ in tile.get_flattened_data()])
    return Image.blend(lit, dark, min(0.75, (1 - level) * 0.7)) if level < 0.9 else lit


def on_rock(tile, overlay):
    combined = tile.copy()
    combined.alpha_composite(overlay)
    return combined


def preview(ores, rocks):
    """Overlays alone, on every rock they lie in, and at the light steps 100, 55 and 30 percent."""
    scale = 6
    cell = SIZE * scale + 8
    label_width = 150
    font = ImageFont.load_default(14)
    background = sprites.PREVIEW_BACKGROUND
    darkness = blocks.build_darkness()
    # 3 overlays, a gap, 3 overlays on rocks, a gap, 3 light steps
    columns = 3 + 1 + 3 + 1 + 3
    image = Image.new("RGB", (label_width + columns * cell, 40 + len(ores) * (cell + 6)), background)
    draw = ImageDraw.Draw(image)
    for column, title in ((0, "overlay"), (4, "on rocks"), (8, "light 100 / 55 / 30 %")):
        draw.text((label_width + column * cell, 12), title, font=font, fill=sprites.PREVIEW_CAPTION)
    checker = Image.new("RGBA", (SIZE, SIZE))
    checker.putdata([(70, 66, 64, 255) if (x // 4 + y // 4) % 2 else (52, 48, 48, 255) for y in range(SIZE) for x in range(SIZE)])
    for row, (name, overlays) in enumerate(ores.items()):
        top = 40 + row * (cell + 6)
        draw.text((16, top + SIZE * scale // 2 - 8), name, font=font, fill=sprites.PREVIEW_LABEL)
        hosts = HOSTS[name]
        tiles = [on_rock(checker, overlay) for overlay in overlays]
        tiles += [None]
        tiles += [on_rock(rocks[hosts[index % len(hosts)]][0][index], overlays[index]) for index in range(3)]
        tiles += [None]
        main_host = on_rock(rocks[hosts[0]][0][0], overlays[0])
        tiles += [dimmed(main_host, level, darkness[0]) for level in (1.0, 0.55, 0.3)]
        for column, tile in enumerate(tiles):
            if tile is not None:
                image.paste(tile.resize((SIZE * scale, SIZE * scale), Image.NEAREST), (label_width + column * cell, top))

    # Veins in a slice of rock at the game's 3x scale, a tunnel runs through the limestone
    scene_columns, scene_rows = 40, 12
    layer_of_row = ["Sandstone"] * 4 + ["Limestone"] * 4 + ["Granite"] * 4
    veins = {
        "Coal": [(3, 1), (4, 1), (5, 1), (5, 2), (6, 2)],
        "CopperOre": [(14, 2), (15, 2), (15, 3), (16, 3)],
        "IronOre": [(24, 5), (25, 5), (25, 6), (26, 6), (27, 6)],
        "SilverOre": [(8, 6), (9, 6), (9, 7), (10, 8), (10, 9)],
        "GoldOre": [(19, 9), (20, 9), (20, 10), (21, 10)],
        "Diamond": [(33, 10), (34, 10), (34, 11)],
    }
    ore_at = {cell_position: name for name, cells in veins.items() for cell_position in cells}
    dug = {(x, y) for x in range(12, 32) for y in (5, 6) if (x, y) not in ore_at}
    source = random.Random(9)
    scene = Image.new("RGBA", (scene_columns * SIZE, scene_rows * SIZE))
    for y in range(scene_rows):
        for x in range(scene_columns):
            tiles, walls = rocks[layer_of_row[y]]
            variant = source.randrange(blocks.VARIANTS)
            tile = (walls if (x, y) in dug else tiles)[variant].copy()
            if (x, y) in ore_at:
                tile.alpha_composite(ores[ore_at[(x, y)]][variant])
            scene.paste(tile, (x * SIZE, y * SIZE))
    scene = scene.resize((scene.width * 3, scene.height * 3), Image.NEAREST).convert("RGB")

    result = Image.new("RGB", (max(image.width, scene.width), image.height + scene.height + 16), background)
    result.paste(image, (0, 0))
    result.paste(scene, (0, image.height + 16))
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    result.save(sprites.PREVIEWS / "ores.png")


if __name__ == "__main__":
    built = build()
    save(built)
    preview(built, blocks.build())
