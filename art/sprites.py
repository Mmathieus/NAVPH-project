"""
Shared parts of the art scripts: block size, folders, sprite sheets and saving.

Imported by the art scripts, not run on its own.
"""
from pathlib import Path

from PIL import Image

SIZE = 16
REPOSITORY = Path(__file__).resolve().parent.parent
SPRITES = REPOSITORY / "MeineMine" / "Assets" / "Sprites"
PREVIEWS = REPOSITORY / "art" / "previews"


def sheet(frames):
    """Frames of the same size side by side, Unity slices them by that size."""
    width, height = frames[0].size
    image = Image.new("RGBA", (width * len(frames), height))
    for index, frame in enumerate(frames):
        image.paste(frame, (index * width, 0))
    return image


def save_sprite(image, path):
    """Writes the sprite only when its pixels changed."""
    if path.exists():
        with Image.open(path) as saved:
            # Another computer compresses the same pixels into other PNG bytes -> git would show an unchanged sprite as changed
            if saved.size == image.size and saved.convert("RGBA").tobytes() == image.tobytes():
                return
    image.save(path)
