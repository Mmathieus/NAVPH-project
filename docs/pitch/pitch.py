"""
Idea Pitch slides for 2 minutes in the style of the GDD.

Run from the repo root: python docs/pitch/pitch.py
Writes docs/pitch/out/pitch.pptx, then PowerPoint embeds the font into it and exports pitch.pdf beside it.
Needs python-pptx, pdftocairo, desktop PowerPoint and Roboto Slab installed in Windows.
Diagrams are cut out of docs/gdd/out/main.pdf, the title picture and GIFs come from art/previews/ written by art/pitch_scenes.py.
"""
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageChops
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.lang import MSO_LANGUAGE_ID
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

REPOSITORY = Path(__file__).resolve().parents[2]
GDD = REPOSITORY / "docs" / "gdd" / "out" / "main.pdf"
PREVIEWS = REPOSITORY / "art" / "previews"
# GIF recorded in the game, a frame stands in for it on its slide until the file exists
GAMEPLAY = REPOSITORY / "docs" / "pitch" / "gameplay.gif"
OUTPUT = REPOSITORY / "docs" / "pitch" / "out" / "pitch.pptx"

FONT = "Roboto Slab"
# Colours of the GDD, copied from docs/gdd/preamble.tex
INK = RGBColor.from_string("1F2933")
MUTED = RGBColor.from_string("6B7280")
ACCENT = RGBColor.from_string("8B4513")
CARD = RGBColor.from_string("F4EFE6")

# Slide 16:9, every position and size below is in inches
WIDTH, HEIGHT, MARGIN = 13.333, 7.5, 0.6
# Points start under the title rule, each takes one line, pictures fill the area between them and the bottom
POINTS_TOP, POINT_STEP = 1.65, 0.48
BOTTOM = 6.95
GAP = 0.3
# Width of the name of the game at 48 pt in Roboto Slab Bold, the rule under it is as wide
NAME_WIDTH = 3.86

# Page of the GDD PDF and a box in points that holds the figure and only white paper around it
# The boxes follow GDD 1.3, a figure that moved on its page needs a new box
FIGURES = {
    "game_loop": (2, 45, 71, 505, 204),
    "hazard_overview": (4, 298, 72, 252, 146),
    "depth_progress": (7, 95, 198, 410, 140),
}
# Pixels per inch of the cut figures, sharp even across the whole slide
RESOLUTION = 400


def figure(name, folder):
    """Cut a figure out of the GDD PDF and trim the white paper around it."""
    page, *box = FIGURES[name]
    left, top, width, height = (str(round(value * RESOLUTION / 72)) for value in box)
    subprocess.run(
        [
            "pdftocairo", "-png", "-singlefile", "-r", str(RESOLUTION), "-f", str(page), "-l", str(page),
            "-x", left, "-y", top, "-W", width, "-H", height, str(GDD), str(folder / name),
        ],
        check=True
    )
    path = folder / f"{name}.png"
    with Image.open(path) as cut:
        picture = cut.convert("RGB")
    picture.crop(ImageChops.difference(picture, Image.new("RGB", picture.size, "white")).getbbox()).save(path)
    return path


def text(
    slide,
    content,
    left,
    top,
    width,
    height,
    size,
    bold=False,
    color=INK,
    anchor=MSO_ANCHOR.TOP,
    alignment=PP_ALIGN.LEFT,
    lead=""
):
    """Add one paragraph in the font of the GDD, a lead before it stands out in bold accent like a field name of the GDD."""
    frame = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height)).text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.paragraphs[0].alignment = alignment
    for part, heavy, tone in ((lead, True, ACCENT), (content, bold, color)) if lead else ((content, bold, color),):
        run = frame.paragraphs[0].add_run()
        run.text = part
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = heavy
        run.font.color.rgb = tone
        # Without the language PowerPoint underlines Slovak words as misspelled English
        run.font.language_id = MSO_LANGUAGE_ID.SLOVAK


def bar(slide, left, top, width, height, color=ACCENT):
    """Add a flat rectangle without outline and shadow."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False


def ratio(path):
    """Width of a picture against its height."""
    with Image.open(path) as picture:
        return picture.width / picture.height


def row(slide, paths, top):
    """Pictures side by side at one height, as large as fits between the top and the bottom of the slide."""
    ratios = [ratio(path) for path in paths]
    gaps = GAP * (len(paths) - 1)
    height = min(BOTTOM - top, (WIDTH - 2 * MARGIN - gaps) / sum(ratios))
    left = (WIDTH - height * sum(ratios) - gaps) / 2
    for path, share in zip(paths, ratios):
        slide.shapes.add_picture(
            str(path),
            Inches(left),
            Inches(top + (BOTTOM - top - height) / 2),
            Inches(height * share),
            Inches(height)
        )
        left += height * share + GAP


def titled(deck, title):
    """New blank slide with a title over an accent rule."""
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    text(slide, title, MARGIN, 0.45, WIDTH - 2 * MARGIN, 0.75, 32, bold=True, anchor=MSO_ANCHOR.BOTTOM)
    bar(slide, MARGIN, 1.32, WIDTH - 2 * MARGIN, 0.03)
    return slide


def points(slide, lines):
    """Short points under the title, each on one line behind a square mark, returns the top of the area left for pictures."""
    for index, line in enumerate(lines):
        # A point that opens with a label and a colon has the label as its lead
        label, colon, rest = line.rpartition(": ")
        bar(slide, MARGIN, POINTS_TOP + index * POINT_STEP + (POINT_STEP - 0.11) / 2, 0.11, 0.11)
        text(
            slide,
            rest,
            MARGIN + 0.3,
            POINTS_TOP + index * POINT_STEP,
            WIDTH - 2 * MARGIN - 0.3,
            POINT_STEP,
            20,
            anchor=MSO_ANCHOR.MIDDLE,
            lead=label + colon
        )
    return POINTS_TOP + len(lines) * POINT_STEP + 0.25


def build(folder):
    """The deck, figures cut out of the GDD go through the folder."""
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(WIDTH), Inches(HEIGHT)
    deck.core_properties.title = "Meine Mine"
    deck.core_properties.author = "Matúš Totcimak, Tomáš Ján Černega"

    # 1 Premise: what the game is, how it looks and who makes it, all centred
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    text(
        slide,
        "Meine Mine",
        MARGIN,
        0.35,
        WIDTH - 2 * MARGIN,
        0.9,
        48,
        bold=True,
        anchor=MSO_ANCHOR.BOTTOM,
        alignment=PP_ALIGN.CENTER
    )
    bar(slide, (WIDTH - NAME_WIDTH) / 2, 1.38, NAME_WIDTH, 0.06)
    # 18 pt is the largest size that keeps the premise on one line
    text(
        slide,
        "2D ťažobná hra, v ktorej sa dá kopať kdekoľvek, no každé rozhodnutie má realistické následky.",
        MARGIN,
        1.6,
        WIDTH - 2 * MARGIN,
        0.45,
        18,
        anchor=MSO_ANCHOR.MIDDLE,
        alignment=PP_ALIGN.CENTER
    )
    # The width follows from the height, the picture is cut to stay narrower than the premise above it
    slide.shapes.add_picture(
        str(PREVIEWS / "pitch_title.png"),
        Inches((WIDTH - 4.2 * ratio(PREVIEWS / "pitch_title.png")) / 2),
        Inches(2.25),
        height=Inches(4.2)
    )
    text(
        slide,
        "Matúš Totcimak, Tomáš Ján Černega",
        MARGIN,
        6.62,
        WIDTH - 2 * MARGIN,
        0.35,
        16,
        color=MUTED,
        anchor=MSO_ANCHOR.MIDDLE,
        alignment=PP_ALIGN.CENTER
    )

    # 2 How it plays: both loops
    slide = titled(deck, "Ako sa hrá")
    row(
        slide,
        [figure("game_loop", folder)],
        points(slide, ["Baňa: plánovanie, kopanie, odvoz surovín", "Povrch: zákazky a nákup lepšej výbavy"])
    )

    # 3 What already runs: the game itself
    slide = titled(deck, "Čo už beží")
    top = points(slide, ["Kopanie, kôš, rebríky, pád z výšky, sklad, zákazky a obchod"])
    if GAMEPLAY.exists():
        row(slide, [GAMEPLAY], top)
    else:
        # Frame 16:9 as the game view
        bar(slide, (WIDTH - (BOTTOM - top) * 16 / 9) / 2, top, (BOTTOM - top) * 16 / 9, BOTTOM - top, CARD)
        text(
            slide,
            "GIF z hry",
            MARGIN,
            top,
            WIDTH - 2 * MARGIN,
            BOTTOM - top,
            20,
            color=MUTED,
            anchor=MSO_ANCHOR.MIDDLE,
            alignment=PP_ALIGN.CENTER
        )

    # 4 Hook: the mine is the opponent
    slide = titled(deck, "Baňa je protivník")
    row(
        slide,
        [figure("hazard_overview", folder), PREVIEWS / "pitch_darkness.gif"],
        points(slide, ["Strop, tma a zvuky vopred varujú", "Hráč volí medzi rýchlym ziskom a bezpečnosťou"])
    )

    # 5 Player motivation: contracts lead down to the diamonds
    slide = titled(deck, "Motivácia")
    row(
        slide,
        [figure("depth_progress", folder)],
        points(
            slide,
            ["11 zákaziek vedie hráča postupne nadol", "Odmeny zaplatia lepšiu výbavu a dopravcov", "Cieľ je 5 diamantov na dne bane"]
        )
    )

    # 6 Target market
    slide = titled(deck, "Pre koho")
    row(
        slide,
        [PREVIEWS / "pitch_dig.gif", PREVIEWS / "pitch_climb.gif", PREVIEWS / "pitch_walk.gif"],
        points(slide, ["Pre hráčov, ktorí chcú, aby kopanie malo váhu", "1 hráč, 15+ minút"])
    )
    return deck


def export(draft, path):
    """PowerPoint saves the draft as the deck with the font embedded and writes the PDF beside it."""
    # Saved over itself the deck stays as python-pptx wrote it, without the font -> the draft lies elsewhere
    # 24 = ppSaveAsOpenXMLPresentation with -1 = msoTrue for embedded TrueType fonts, 32 = ppSaveAsPDF
    # PowerPoint quits only when no other presentation is open in it
    script = (
        "$powerpoint = New-Object -ComObject PowerPoint.Application; "
        f"$deck = $powerpoint.Presentations.Open('{draft}', 0, 0, 0); "
        f"$deck.SaveAs('{path}', 24, -1); "
        f"$deck.SaveAs('{path.with_suffix('.pdf')}', 32); "
        "$deck.Close(); "
        "if ($powerpoint.Presentations.Count -eq 0) { $powerpoint.Quit() }"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", script], check=True)
    with zipfile.ZipFile(path) as package:
        if not any(name.startswith("ppt/fonts/") for name in package.namelist()):
            raise SystemExit(f"PowerPoint embedded no font into {path.name}, is {FONT} installed?")


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        build(Path(folder)).save(Path(folder) / OUTPUT.name)
        export(Path(folder) / OUTPUT.name, OUTPUT)
