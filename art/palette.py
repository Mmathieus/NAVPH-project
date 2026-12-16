"""
Game palette and the shade ramps that sprites are built from.

Imported by the art scripts, not run on its own.
Base colors are copied from the palette* colors in docs/gdd/preamble.tex, a change goes to both places.
"""
import colorsys

SOIL = "9A6640"
SANDSTONE = "CDA46A"
LIMESTONE = "A7A9A4"
GRANITE = "6E6A75"
COAL = "2A2A31"
COPPER = "2FBF71"
IRON = "B9622B"
SILVER = "E3EAF2"
GOLD = "F7C531"
DIAMOND = "4FE3F2"
RUBBLE = "7C7068"
FOUNDATION = "8E8B85"
TORCH = "FF9E3D"
LAMP = "FFD27A"
ELECTRIC_LAMP = "EAF2FF"
DARKNESS = "101018"
MINER = "3E6A9E"
WOOD = "C8874A"
SKY = "7CC6F2"
WARNING = "E8323C"

# Hue the shades lean towards, shadows cool and highlights warm as usual in pixel art
SHADOW_HUE = 0.70
HIGHLIGHT_HUE = 0.13


def hex_to_rgb(color):
    return tuple(int(color[index:index + 2], 16) for index in (0, 2, 4))


def lean_hue(hue, target, amount):
    """Move a hue towards the target hue along the shorter way around the color wheel."""
    difference = (target - hue + 0.5) % 1 - 0.5
    return (hue + difference * amount) % 1


def shade(color, step, contrast=1.0):
    """Shade of a base color, step 0 is the base, negative darker, positive lighter."""
    red, green, blue = (channel / 255 for channel in hex_to_rgb(color))
    hue, saturation, value = colorsys.rgb_to_hsv(red, green, blue)
    amount = step * contrast
    if amount < 0:
        hue = lean_hue(hue, SHADOW_HUE, min(0.05 * -amount, 0.4))
        value *= 1 + 0.17 * amount
        saturation = min(1, saturation * (1 - 0.03 * amount))
    else:
        hue = lean_hue(hue, HIGHLIGHT_HUE, min(0.10 * amount, 0.4))
        value += (1 - value) * 0.30 * amount
        saturation *= 1 - 0.12 * amount
    return tuple(round(channel * 255) for channel in colorsys.hsv_to_rgb(hue, saturation, value)) + (255,)


# Tone indices into a ramp
DARKEST, DARK, BASE, LIGHT, LIGHTEST = range(5)


def tone(ramp, index):
    """Color of a ramp at a tone index, an index past either end stays at that end."""
    return ramp[max(DARKEST, min(LIGHTEST, index))]


def ramp(color, contrast=1.0):
    """Five shades from DARKEST to LIGHTEST, BASE is the base color itself."""
    return [shade(color, step, contrast) for step in (-2, -1, 0, 1, 2)]


def back_wall_ramp(color):
    """Darker and calmer ramp for the back wall of a dug cell."""
    red, green, blue = (channel / 255 for channel in hex_to_rgb(color))
    hue, saturation, value = colorsys.rgb_to_hsv(red, green, blue)
    hue = lean_hue(hue, SHADOW_HUE, 0.15)
    wall = colorsys.hsv_to_rgb(hue, saturation * 0.75, value * 0.42)
    return ramp("".join(f"{round(channel * 255):02X}" for channel in wall), 0.55)
