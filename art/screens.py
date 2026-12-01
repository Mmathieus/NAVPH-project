"""
Sketch of the screens of the contract board, the shop, the pause and the windows over the game in Meine Mine.

Run from the repo root: python art/screens.py
The layout is the Screens canvas of the Game scene: a field of 320 x 180 in the middle of the view.
A frame of beams in the dark wood of the HUD lies round the field.
The field is the paper of the notes on the board, in the shop it is a price list.
The frame with the paper is one sprite for every screen and window, MeineMine/Assets/Sprites/UI/ScreenFrame.png.
The dots of the end screen statistics are MeineMine/Assets/Sprites/UI/Leader.png, Unity tiles one dot with its gap.
Rows are the Paper recess, buttons the Button and tiers the TierDot of art/ui.py.
Text in a recess stays light as in the HUD, text straight on the field is dark.
The previews go to art/previews/screens_board.png, screens_shop.png, screens_pause.png and screens_settings.png.
They show the surface with the HUD at 2x.
Every screen dims the whole picture behind it, the HUD too (game.md 10).
screens_rescue.png has the pause with each state of the rescue button (game.md 9).
The tip goes to screens_tip.png in the mine, screens_tips.png has all tips of GDD 7.3 on one sheet.
A window fits its text, a sentence on a line in the middle (game.md 9).
Unity cuts a window out of the frame in Tiled mode, the corners stay and the beams and paper between them are cut to its size.
No window is larger than the screens, so nothing repeats.
The tip, the accident summary and the questions are such windows.
The accident summary goes to screens_summary.png.
A rescue paid in money with 4 kinds of lost pieces is over a free rescue with 6 kinds, which wrap to a second line.
screens_questions.png has the questions before leaving to the menu and before giving up over the pause.
The settings replace the pause in its frame (game.md 9).
The end screen has a title for the victory and each reason of a defeat (game.md 3), the statistics and Do menu.
It stands over the dimmed background of the menu, screens_end.png has each ending under each other.
"""
import random

from PIL import Image, ImageChops, ImageDraw, ImageFont

import background
import buildings
import hud
import icons
import miner
import palette
import sprites
import ui
from palette import BASE, DARK, DARKEST, LIGHT, LIGHTEST

FIELD = (320, 180)
# A beam with its outline, the horizontal beams reach past the upright ones like in a timber frame
BEAM = 12
OVERHANG = 4
WINDOW = (FIELD[0] + 2 * (BEAM + OVERHANG), FIELD[1] + 2 * BEAM)
WINDOW_POSITION = ((background.VIEW[0] - WINDOW[0]) // 2, (background.VIEW[1] - WINDOW[1]) // 2)
FIELD_POSITION = (BEAM + OVERHANG, BEAM)
# Border of the frame sprite in Unity at the sides and at the top and bottom, it reaches up to the paper
FRAME_BORDER = FIELD_POSITION
SCALE = 2
FONT = hud.FONT
TEXT = hud.TEXT
KEY = hud.KEY
# Text straight on the paper has the dark outline of items
INK = miner.OUTLINE
OUTLINE = miner.OUTLINE

# The dark wood of the HUD with more contrast, so the grain shows on a beam this thick
BEAMS = palette.ramp(ui.WOOD_COLOR, 0.9)
PAPER = buildings.PAPER

# The game moment of the HUD sketch in art/hud.py
CONTRACTS = (
    ((("Striebro", 5, 5), ("Železo", 10, 10), ("Žula", 20, 20)), 235),
    ((("Zlato", 4, 10), ("Striebro", 5, 5)), 375),
    ((("Diamant", 0, 5),), 400),
)
# Rows of the board: the margin under the last one is the margin at the sides
BOARD_ROW = (308, 46)
BOARD_ROWS_TOP = 20
BOARD_ROWS_STEP = 54
# Money of the HUD sketch, a button with a higher price is disabled
MONEY = 260
# Name, icon, tiers, bought tiers and the price of the next one
UPGRADES = (
    ("Krompáč", "PickaxeIcon", 4, 3, 300),
    ("Lampa", "LampIcon", 3, 2, 200),
    ("Kôš", "BasketIcon", 3, 2, 120),
)
# Carriers bought of the limit and the price of the next one, the first costs 20 and each next one twice as much (GDD 5)
CARRIERS = ("3/4", 160)
# Name, icon, pieces of the limit, price and whether it is at its limit
SUPPLIES = (
    ("Fakľa", "TorchIcon", "5/10", 2, False),
    ("Výstuž", "SupportIcon", "8/10", 5, False),
    ("Rebrík", "LadderIcon", "14/20", 1, False),
    ("Lekárnička", "FirstAidKitIcon", "1/1", 75, True),
)
# Health of the HUD sketch and the price of the treatment
TREATMENT = ("80/100", 20)
# Rows of the shop: upgrades and the carrier on the left, supplies on the right (game.md 9)
SHOP_ROW = (151, 27)
SHOP_COLUMNS = (6, 163)
SHOP_ROWS_TOP = 20
SHOP_ROWS_STEP = 31
# The treatment alone in the middle under both columns, the margin under it is the margin at the sides
TREATMENT_ROW = ((FIELD[0] - SHOP_ROW[0]) // 2, FIELD[1] - 6 - SHOP_ROW[1])
SHOP_BUTTON_WIDTH = 30
# A disabled button dims its coin by the share its text dims, Unity tints the coin Image with this colour
DISABLED_COIN_TINT = tuple(
    min(255, round(255 * disabled / normal))
    for disabled, normal in zip(palette.hex_to_rgb(ui.BUTTON_INKS["Disabled"]), palette.hex_to_rgb(ui.BUTTON_INKS["Normal"]))
) + (255,)

# A window that stops the game dims it (GDD 7.1)
DIM = OUTLINE[:3] + (110,)
# The pause of GDD 7.1 at the moment of the HUD sketch: moving between screens on top, the rescue apart at the bottom
PAUSE_BUTTONS = ("Pokračovať", "Nastavenia", "Do menu")
# The rescue that pays all money and spends a free rescue needs the width, every button of the pause has it
PAUSE_BUTTON_WIDTH = 150
PAUSE_BUTTONS_STEP = 25
# States of the rescue button (game.md 9): free rescues left, label, money paid, what more it spends and whether it is enabled.
# It pays the price, depth 82 makes it 214, or it pays all money and spends a free rescue, or the game is lost.
# On the surface it is disabled, the price at depth 0 is 50.
RESCUES = {
    "paid": (3, "Záchrana", 214, "", True),
    "free": (2, "Záchrana", 120, " + bezplatná", True),
    "defeat": (0, "Vzdať sa", None, "", True),
    "surface": (3, "Záchrana", 50, "", False),
}
CONTROLS = (
    ("A, D", "Pohyb"),
    ("W, S", "Lezenie"),
    ("ľavé tlač.", "Kopanie"),
    ("pravé tlač.", "Výstuž"),
    ("F", "Fakľa"),
    ("R", "Rebrík"),
    ("Q", "Lekárnička"),
    ("E", "Interakcia"),
    ("C", "Odvoz"),
    ("Esc", "Pauza"),
)
# The controls fill a recess from the header to the bottom margin, right of the buttons
CONTROLS_BOX = (170, 20, FIELD[0] - 6 - 170, FIELD[1] - 6 - 20)
CONTROLS_STEP = 15
# Tips of GDD 7.3 by sentence, the tip of the cracking ceiling is the one shown in the mine
TIPS = (
    ("Splň všetky zákazky.", "Chodíš klávesami A a D, kopeš ľavým tlačidlom.", "Ovládanie je v pauze (Esc)."),
    ("Kôš je plný.", "Vylož ho pri sklade klávesou E."),
    ("Dopravca sa k tebe nedostane.", "Vykop schody alebo postav rebrík."),
    ("V sklade je dosť na splnenie zákazky.", "Odovzdáš ju pri tabuli klávesou E."),
    ("Hlbšie svieti iba lampa.", "Fakľu postavíš klávesou F."),
    ("Praskajúci strop spadne.", "Nabudúce ho skôr podopri výstužou (pravé tlačidlo)."),
    ("Zdravie sa samo nedoplní.", "Ošetrenie je v obchode, lekárničku použiješ klávesou Q."),
    ("Dopravca vymení plný kôš sám.", "Klávesou C ho pošleš hneď."),
    ("Rebrík postavíš klávesou R.", "Lezieš po ňom klávesami W a S."),
)
CEILING_TIP = 5
# Buttons of one window have one width and stand in its middle under the text, OK first
TIP_BUTTONS = ("OK", "Vypnúť tipy")
SUMMARY_BUTTONS = ("OK",)
QUESTION_BUTTONS = ("Áno", "Nie")
WINDOW_BUTTON_WIDTH = 70
WINDOW_MARGIN = 6
# The digits of a line sit on the middle of an icon in it, as in a row of the shop
DIGITS_TOP, DIGITS_BOTTOM = FONT.getbbox("0")[1::2]
# Questions of game.md 9 over the pause with the rescue state that leads to them, Esc is Nie
QUESTIONS = (
    ("paid", ("Hra sa neuloží a celý postup sa stratí.", "Odísť do menu?")),
    ("defeat", ("Hra skončí prehrou.", "Vzdať sa?")),
)
# Pieces lost with the basket of the HUD sketch, 26 of 40, the most valuable first and the spoil last
LOST_PIECES = (
    ("Zlato", 3),
    ("Striebro", 5),
    ("Žula", 14),
    ("Hlušina", 4),
)
# The most kinds a basket gathers, at the wavy boundary of limestone and granite (GDD 6.2)
MANY_LOST_PIECES = (
    ("Zlato", 3),
    ("Striebro", 5),
    ("Železo", 6),
    ("Žula", 12),
    ("Vápenec", 8),
    ("Hlušina", 4),
)
# Text of a window is never wider than the paper of the other screens, a longer list wraps after a comma
TEXT_WIDTH = FIELD[0] - 2 * WINDOW_MARGIN
# A label and its number on one line without a colon are two spaces of VT323 apart (Splnené, Bezplatné záchrany)
LABEL_GAP = 10
# Background of the sheet with all tips, the dark of the HUD preview
SHEET = (24, 22, 26)
# Settings of GDD 7.1: a volume from 0 to 100 or whether a switch is on
SETTINGS = (
    ("Hudba", 70),
    ("Zvuky", 100),
    ("Celá obrazovka", True),
)
# Controls start past the longest label, the rows have the step of the pause buttons
SETTINGS_CONTROLS_LEFT = 90
SLIDER_HEIGHT = 9
HANDLE = (7, 13)
SWITCH_SIZE = 11
# End screen of GDD 7.1, the title is twice the 12.5 of VT323 (game.md 10)
TITLE_FONT = ImageFont.truetype(str(icons.FONT), 25)
STATISTICS = ("Čas hry", "Najväčšia hĺbka", "Vykopané bloky", "Splnené zákazky", "Zarobené peniaze", "Nehody")
# Each ending: the title, the sentence on its reason and the statistics of a game that ended so.
# A miner dies after spending all 3 free rescues, so that game has at least 4 accidents.
ENDINGS = (
    ("Výhra", "Všetky zákazky splnené.", ("58 min", "99", "2846", "11/11", "5230", "2")),
    ("Prehra", "Nedostatok peňazí na záchranu.", ("41 min", "74", "1912", "6/11", "2140", "5")),
    ("Prehra", "Nedostatok diamantov na poslednú zákazku.", ("52 min", "98", "2377", "10/11", "4380", "2")),
)
# Rows of the statistics in the middle, with the step of the controls in the pause.
# Left edge of the labels, top of the first row and the width to the right edge of the values.
STATISTICS_ROWS = (78, 52, 164)
# Dots leading from a label to its value are the ink thinned halfway into the paper, a dot every 3 px
LEADER = tuple((ink + paper) // 2 for ink, paper in zip(INK, PAPER[BASE]))
LEADER_STEP = 3


def write(draw, left, top, text, color, width=0):
    """Text aligned to the top of its box like TextMeshPro, to the left, or to the right edge of a box with a width."""
    if width:
        draw.text((left + width, top), text, font=FONT, fill=color, anchor="ra")
    else:
        draw.text((left, top), text, font=FONT, fill=color)


def put_button(image, left, top, width, label, enabled):
    """Enamel button with its label, Unity centres the label on its cap height of 7 px."""
    state = "Normal" if enabled else "Disabled"
    button = ui.button(state, width, ui.BUTTON_HEIGHT)
    ImageDraw.Draw(button).text(
        (width // 2, ui.BUTTON_HEIGHT - 6),
        label,
        font=FONT,
        fill=palette.hex_to_rgb(ui.BUTTON_INKS[state]),
        anchor="ms"
    )
    image.alpha_composite(button, (left, top))


# Reward of a board row, a word over the coin and sum, left edge and top of the word's text box in the row.
# The block is centred between the counts of the items, which end at 112, and the button at 232, for a sum of 3 digits.
# Vertically its middle is the middle of the button.
REWARD_LEFT = 156
REWARD_TOP = 8
# The sum is a line under the word, 1 px more than the 11 px of text lines: the coin is taller than the letters
REWARD_LINE = 12


def reward_block(image, coin, left, top, reward):
    """The word Odmena over the coin of the money in the HUD and the sum, both lines start on one edge."""
    left, top = left + REWARD_LEFT, top + REWARD_TOP
    write(ImageDraw.Draw(image), left, top, "Odmena", TEXT)
    # The coin has 2 px of empty edge -> its picture starts on the edge of the text, 1 px above the text like in the HUD
    image.alpha_composite(coin, (left - 2, top + REWARD_LINE - 1))
    # 5 px after the 12 px picture of the coin, as in the slots of the HUD
    write(ImageDraw.Draw(image), left + 17, top + REWARD_LINE, str(reward), TEXT)


def board_content(image, coin):
    """Title, completed contracts and the three rows of the board, the first contract can be completed."""
    draw = ImageDraw.Draw(image)
    write(draw, 6, 4, "Tabuľa zákaziek", INK)
    # A label of a value starts with a capital like in the HUD.
    # The count ends on the margin at the side, the label is LABEL_GAP before it whatever the count (Horizontal Layout Group).
    completed = "8/11"
    count_left = FIELD[0] - 6 - part_width(completed)
    write(draw, count_left - LABEL_GAP - part_width("Splnené"), 4, "Splnené", INK)
    write(draw, count_left, 4, completed, INK)
    for index, (items, reward) in enumerate(CONTRACTS):
        left, top = 6, BOARD_ROWS_TOP + index * BOARD_ROWS_STEP
        completable = all(have >= need for _, have, need in items)
        image.alpha_composite(ui.recess("Highlighted" if completable else "Paper", *BOARD_ROW), (left, top))
        for line, (name, have, need) in enumerate(items):
            # The main item names the contract, the others are grey as in the HUD
            color = TEXT if line == 0 else KEY
            write(draw, left + 4, top + 3 + line * 11, name, color)
            write(draw, left + 76, top + 3 + line * 11, f"{have}/{need}", color, 36)
        reward_block(image, coin, left, top, reward)
        put_button(image, left + 232, top + 13, 70, "Odovzdať", completable)


def shop_row(image, left, top, icon, name, state, price, enabled):
    """
    Row of the shop on one line: the icon, the name, the state and the price button at the right edge.
    The state is a text or the tiers and bought tiers of an upgrade, it ends 6 px before the button.
    """
    width, height = SHOP_ROW
    image.alpha_composite(ui.recess("Paper", width, height), (left, top))
    image.alpha_composite(icon, (left + 4, top + (height - icon.height) // 2))
    button_left, button_top = left + width - 4 - SHOP_BUTTON_WIDTH, top + 4
    # The digits of the text sit on the digits of the price, 6 px under the top of the button
    digits_top, digits_bottom = FONT.getbbox("0")[1::2]
    text_top = button_top + 6 - digits_top
    draw = ImageDraw.Draw(image)
    write(draw, left + 24, text_top, name, TEXT)
    state_right = button_left - 6
    if isinstance(state, str):
        write(draw, left, text_top, state, TEXT, state_right - left)
    else:
        tiers, bought = state
        middle = text_top + (digits_top + digits_bottom) // 2
        # Dots 2 px apart, their middle on the middle of the digits
        step = ui.TIER_DOT_SIZE + 2
        for tier in range(tiers):
            dot = ui.tier_dot("Full" if tier < bought else "Empty")
            image.alpha_composite(dot, (state_right - tiers * step + 2 + tier * step, middle - ui.TIER_DOT_SIZE // 2))
    put_button(image, button_left, button_top, SHOP_BUTTON_WIDTH, str(price), enabled)


def shop_content(image, sheets):
    """Headers of the columns, upgrades and the carrier on the left, supplies on the right and the treatment under them."""
    draw = ImageDraw.Draw(image)
    write(draw, SHOP_COLUMNS[0], 4, "Vylepšenia", INK)
    write(draw, SHOP_COLUMNS[1], 4, "Zásoby", INK)
    # An upgrade shows its bought tier, the icon and the full dots
    upgrades = [(sheets[icon][bought - 1], name, (tiers, bought), price, price <= MONEY) for name, icon, tiers, bought, price in UPGRADES]
    count, price = CARRIERS
    upgrades.append((sheets["CarrierIcon"][0], "Dopravca", count, price, price <= MONEY))
    supplies = [
        (sheets[icon][0], name, count, price, not at_limit and price <= MONEY)
        for name, icon, count, price, at_limit in SUPPLIES
    ]
    for left, rows in zip(SHOP_COLUMNS, (upgrades, supplies)):
        for row, content in enumerate(rows):
            shop_row(image, left, SHOP_ROWS_TOP + row * SHOP_ROWS_STEP, *content)
    health, price = TREATMENT
    shop_row(image, *TREATMENT_ROW, sheets["TreatmentIcon"][0], "Ošetrenie", health, price, price <= MONEY)


def beam(width, height, random_source):
    """Timber beam in the dark outline of items, grain along its longer side, lit from the top left."""
    horizontal = width >= height
    length, thickness = (width, height) if horizontal else (height, width)
    image = Image.new("RGBA", (width, height), BEAMS[BASE])
    pixels = image.load()

    def put(along, across, color):
        pixels[(along, across) if horizontal else (across, along)] = color

    # Grain runs a long way along the beam and steps a row now and then
    for _ in range(length * thickness // 40):
        across = random_source.randint(2, thickness - 3)
        start = random_source.randrange(length)
        color = BEAMS[random_source.choice((DARK, DARK, LIGHT))]
        for along in range(start, min(length - 1, start + random_source.randint(10, 40))):
            if random_source.random() < 0.08:
                across = min(thickness - 3, max(2, across + random_source.choice((-1, 1))))
            put(along, across, color)
    # The side to the light catches it, the other lies in shadow
    for along in range(length):
        put(along, 1, BEAMS[LIGHTEST])
        put(along, thickness - 2, BEAMS[DARKEST])
    ImageDraw.Draw(image).rectangle((0, 0, width - 1, height - 1), outline=OUTLINE)
    return image


# Wooden peg that holds a joint: O the hole in the beam, L the lit end of the peg, D its shaded side
PEG = (
    ".OO.",
    "OLLO",
    "OLDO",
    ".OO.",
)


def peg(image, x, y):
    colors = {"O": OUTLINE, "L": BEAMS[LIGHT], "D": BEAMS[DARK]}
    for down, row in enumerate(PEG):
        for right, mark in enumerate(row):
            if mark != ".":
                image.putpixel((x + right, y + down), colors[mark])


def framed(field):
    """The field in a frame of beams: upright beams at the sides, the top and bottom beams over them and reaching past them."""
    random_source = random.Random("ScreenBeams")
    width, height = field.width + 2 * (BEAM + OVERHANG), field.height + 2 * BEAM
    image = Image.new("RGBA", (width, height))
    image.alpha_composite(field, FIELD_POSITION)
    for left in (OVERHANG, width - OVERHANG - BEAM):
        image.alpha_composite(beam(BEAM, height - 2 * BEAM + 2, random_source), (left, BEAM - 1))
    for top in (0, height - BEAM):
        image.alpha_composite(beam(width, BEAM, random_source), (0, top))
        # A peg holds the joint over every upright beam
        for left in (OVERHANG, width - OVERHANG - BEAM):
            peg(image, left + BEAM // 2 - 2, top + BEAM // 2 - 2)
    return image


def specked(ramp, shares, seed, size):
    """Field of a base colour with specks of its lighter and darker tone, in the given shares of base, light and dark."""
    random_source = random.Random(seed)
    image = Image.new("RGBA", size)
    for y in range(size[1]):
        for x in range(size[0]):
            image.putpixel((x, y), ramp[random_source.choices((BASE, LIGHT, DARK), shares)[0]])
    return image


def paper(size=FIELD):
    """Paper of the notes on the board sprite, nearly plain."""
    return specked(PAPER, (94, 3, 3), "ScreenPaper", size)


# The frame with the empty paper, the scene lays the content of each screen over it
SCREEN_FRAME = framed(paper())


def price_button(image, left, top, width, label, coin, price, enabled):
    """Enamel button with a label, the coin of the HUD and a price in its middle, the price may go on in words."""
    put_button(image, left, top, width, "", enabled)
    label_width, price_width = FONT.getlength(label + " "), FONT.getlength(price)
    # The coin picture is 12 px with 2 px of empty edge, 5 px before the price as in the slots of the HUD
    start = left + round(width - label_width - 12 - 5 - price_width) // 2
    draw = ImageDraw.Draw(image)
    ink = palette.hex_to_rgb(ui.BUTTON_INKS["Normal" if enabled else "Disabled"])
    if not enabled:
        coin = ImageChops.multiply(coin, Image.new("RGBA", coin.size, DISABLED_COIN_TINT))
    baseline = top + ui.BUTTON_HEIGHT - 6
    draw.text((start, baseline), label, font=FONT, fill=ink, anchor="ls")
    image.alpha_composite(coin, (round(start + label_width) - 2, top + (ui.BUTTON_HEIGHT - 12) // 2 - 2))
    draw.text((round(start + label_width) + 17, baseline), price, font=FONT, fill=ink, anchor="ls")


def pause_content(image, coin, rescue):
    """Title and buttons on the left, the free rescues and the rescue at its bottom, the controls in a recess on the right."""
    draw = ImageDraw.Draw(image)
    write(draw, 6, 4, "Pauza", INK)
    for row, label in enumerate(PAUSE_BUTTONS):
        put_button(image, 6, 20 + row * PAUSE_BUTTONS_STEP, PAUSE_BUTTON_WIDTH, label, True)
    box_left, box_top, box_width, box_height = CONTROLS_BOX
    # The rescue ends on the bottom of the controls, the free rescues over it explain what it will spend
    rescue_top = box_top + box_height - ui.BUTTON_HEIGHT
    free_rescues, label, paid, more, enabled = RESCUES[rescue]
    # The free rescues in the middle over the button, the label and the count read as one
    free_label, free_count = "Bezplatné záchrany", str(free_rescues)
    free_left = 6 + (PAUSE_BUTTON_WIDTH - part_width(free_label) - LABEL_GAP - part_width(free_count)) // 2
    write(draw, free_left, rescue_top - 17, free_label, INK)
    write(draw, free_left + part_width(free_label) + LABEL_GAP, rescue_top - 17, free_count, INK)
    if paid is None:
        put_button(image, 6, rescue_top, PAUSE_BUTTON_WIDTH, label, enabled)
    else:
        price_button(image, 6, rescue_top, PAUSE_BUTTON_WIDTH, label, coin, f"{paid}{more}", enabled)
    write(draw, box_left, 4, "Ovládanie", INK)
    image.alpha_composite(ui.recess("Paper", box_width, box_height), (box_left, box_top))
    for row, (key, action) in enumerate(CONTROLS):
        # The key is grey as in the HUD, the action has the colour of the text
        row_top = box_top + 4 + row * CONTROLS_STEP
        write(draw, box_left + 8, row_top, key, KEY)
        write(draw, box_left + 80, row_top, action, TEXT)


def slider(image, left, top, width, volume):
    """
    Track of a board row with a fill and a handle of button enamel on its end.
    The handle stays inside the track, so its middle runs 3 px from each end.
    """
    image.alpha_composite(ui.recess("Paper", width, SLIDER_HEIGHT), (left, top))
    end = left + HANDLE[0] // 2 + round((width - HANDLE[0]) * volume / 100)
    # The yellow of the switch and the bought tiers, the white of the HUD bars has nearly the colour of the paper
    ImageDraw.Draw(image).rectangle((left + 2, top + 2, end, top + SLIDER_HEIGHT - 3), fill=ui.LAMP[BASE])
    image.alpha_composite(
        ui.button("Normal", *HANDLE),
        (end - HANDLE[0] // 2, top + (SLIDER_HEIGHT - HANDLE[1]) // 2)
    )


def switch(image, left, middle, on):
    """Small box of a board row, on with a full dot of a tier in its middle."""
    top = middle - SWITCH_SIZE // 2
    image.alpha_composite(ui.recess("Paper", SWITCH_SIZE, SWITCH_SIZE), (left, top))
    if on:
        inset = (SWITCH_SIZE - ui.TIER_DOT_SIZE) // 2
        image.alpha_composite(ui.tier_dot("Full"), (left + inset, top + inset))


def settings_content(image):
    """Title, a row for each setting with its label on the paper and the control on the right, Back at the bottom in the middle."""
    draw = ImageDraw.Draw(image)
    write(draw, 6, 4, "Nastavenia", INK)
    digits_top = FONT.getbbox("0")[1]
    number_width = round(FONT.getlength("100"))
    for row, (label, value) in enumerate(SETTINGS):
        top = 20 + row * PAUSE_BUTTONS_STEP
        middle = top + ui.BUTTON_HEIGHT // 2
        # The digits of the label sit on the middle of the row as on a button
        write(draw, 6, top + 6 - digits_top, label, INK)
        if isinstance(value, bool):
            switch(image, SETTINGS_CONTROLS_LEFT, middle, value)
        else:
            width = FIELD[0] - 6 - number_width - 6 - SETTINGS_CONTROLS_LEFT
            slider(image, SETTINGS_CONTROLS_LEFT, middle - SLIDER_HEIGHT // 2, width, value)
            write(draw, FIELD[0] - 6 - number_width, top + 6 - digits_top, str(value), INK, number_width)
    put_button(image, (FIELD[0] - WINDOW_BUTTON_WIDTH) // 2, FIELD[1] - 6 - ui.BUTTON_HEIGHT, WINDOW_BUTTON_WIDTH, "Späť", True)


def end_content(image, coin, ending):
    """
    The title and the sentence on its reason in the middle, the statistics under them, Do menu at the bottom.
    A statistic is a row: its label on the left, the value on the right edge, dots lead from one to the other.
    """
    title, sentence, values = ending
    draw = ImageDraw.Draw(image)
    draw.text(((FIELD[0] - round(TITLE_FONT.getlength(title))) // 2, 4), title, font=TITLE_FONT, fill=INK)
    write(draw, (FIELD[0] - part_width(sentence)) // 2, 30, sentence, INK)
    left, top, width = STATISTICS_ROWS
    coin_left, coin_top, coin_right, coin_bottom = coin.getbbox()
    for row, (label, value) in enumerate(zip(STATISTICS, values)):
        row_top = top + row * CONTROLS_STEP
        write(draw, left, row_top, label, INK)
        write(draw, left, row_top, value, INK, width)
        value_left = left + width - part_width(value)
        if label == "Zarobené peniaze":
            # The coin of the HUD 5 px before the sum, as in the slots of the HUD
            image.alpha_composite(coin, (value_left - 5 - coin_right, row_top + picture_offset(coin_bottom - coin_top) - coin_top))
            value_left -= 5 + coin_right - coin_left
        # Dots on the bottom row of the digits, 3 px from the label and from the value
        for x in range(left + part_width(label) + 3, value_left - 3, LEADER_STEP):
            draw.point((x, row_top + DIGITS_BOTTOM - 1), LEADER)
    put_button(image, (FIELD[0] - WINDOW_BUTTON_WIDTH) // 2, FIELD[1] - 6 - ui.BUTTON_HEIGHT, WINDOW_BUTTON_WIDTH, "Do menu", True)


def parts_of(line):
    """A line of a window is a text or a row of parts: a text, an icon, or a gap in px."""
    return (line,) if isinstance(line, str) else line


def part_width(part):
    if isinstance(part, str):
        return round(FONT.getlength(part))
    if isinstance(part, int):
        return part
    left, _, right, _ = part.getbbox()
    return right - left


def picture_offset(height):
    """Top of an icon under the top of the text, the middle of the digits on its middle as the coin in the HUD."""
    return (DIGITS_TOP + DIGITS_BOTTOM + 1) // 2 - height // 2


def line_rows(line):
    """
    Room of a line above its text and its height, an icon taller than the letters adds to both.
    An icon keeps 1 px from the letters of the lines around it, text lines are 11 px apart.
    """
    pictures = [part.getbbox() for part in parts_of(line) if isinstance(part, Image.Image)]
    height = max((bottom - top for _, top, _, bottom in pictures), default=0)
    if not height:
        return 0, 11
    first = picture_offset(height)
    above, below = max(0, 1 - first), max(0, first + height - 11)
    return above, 11 + above + below


def dialog_window(lines, buttons):
    """
    A window in a frame of beams that fits its text, a line in the middle and the buttons under it.
    The field is as wide as the longest line, but never narrower than the buttons.
    The frame is ScreenFrame cut to the size of the window as Unity draws it in Tiled mode.
    """
    buttons_width = len(buttons) * WINDOW_BUTTON_WIDTH + (len(buttons) - 1) * WINDOW_MARGIN
    widths = [sum(part_width(part) for part in parts_of(line)) for line in lines]
    width = max(max(widths), buttons_width) + 2 * WINDOW_MARGIN
    # The buttons are 6 px under the last line
    buttons_top = 4 + sum(line_rows(line)[1] for line in lines) + 7
    height = buttons_top + ui.BUTTON_HEIGHT + WINDOW_MARGIN
    window = ui.tiled(SCREEN_FRAME, FRAME_BORDER, width + 2 * FRAME_BORDER[0], height + 2 * FRAME_BORDER[1])
    # The content goes on the paper of the window, which is laid back in its place after
    field = window.crop((*FIELD_POSITION, FIELD_POSITION[0] + width, FIELD_POSITION[1] + height))
    draw = ImageDraw.Draw(field)
    top = 4
    for line, line_width in zip(lines, widths):
        above, height = line_rows(line)
        text_top, left = top + above, (width - line_width) // 2
        for part in parts_of(line):
            if isinstance(part, str):
                write(draw, left, text_top, part, INK)
            elif isinstance(part, Image.Image):
                picture_left, picture_top, _, picture_bottom = part.getbbox()
                field.alpha_composite(
                    part,
                    (left - picture_left, text_top + picture_offset(picture_bottom - picture_top) - picture_top)
                )
            left += part_width(part)
        top += height
    for column, label in enumerate(buttons):
        left = (width - buttons_width) // 2 + column * (WINDOW_BUTTON_WIDTH + WINDOW_MARGIN)
        put_button(field, left, buttons_top, WINDOW_BUTTON_WIDTH, label, True)
    window.paste(field, FIELD_POSITION)
    return window


def tip_window(sentences):
    return dialog_window(sentences, TIP_BUTTONS)


def lost_lines(pieces):
    """
    The lost pieces after their label on lines of at most TEXT_WIDTH, a piece is never split from its count.
    TextMeshPro wraps the same way with a no-break space between the name and the count.
    """
    # From the basket, the baskets of the carriers reach the warehouse (game.md 5)
    lines = ["Stratené z koša:"]
    for index, (name, count) in enumerate(pieces):
        piece = f"{name} {count}" + ("," if index < len(pieces) - 1 else "")
        if part_width(f"{lines[-1]} {piece}") <= TEXT_WIDTH:
            lines[-1] = f"{lines[-1]} {piece}"
        else:
            lines.append(piece)
    return tuple(lines)


def summary_lines(rescue, coin, pieces):
    """
    Lines of the summary after an accident or a rescue from the pause (GDD 7.3), the rescue after the state of its button.
    The price is said as on the button, with the coin.
    """
    free_rescues, _, paid, more, _ = RESCUES[rescue]
    return (
        ("Záchrana: ", coin, 5, f"{paid}{more}"),
        *lost_lines(pieces),
        # The free rescue this rescue spent is no longer left
        f"Bezplatné záchrany: {free_rescues - bool(more)}",
    )


def dimmed(view):
    """The game behind a window that stops it."""
    image = view.copy()
    image.alpha_composite(Image.new("RGBA", image.size, DIM))
    return image


def centred(view, window):
    image = view.copy()
    image.alpha_composite(window, ((image.width - window.width) // 2, (image.height - window.height) // 2))
    return image


def tip_sheet():
    """All tips of GDD 7.3 under each other in the middle of a dark sheet."""
    windows = [tip_window(sentences) for sentences in TIPS]
    gap = 8
    width = max(window.width for window in windows) + 2 * gap
    image = Image.new("RGBA", (width, sum(window.height + gap for window in windows) + gap), SHEET)
    top = gap
    for window in windows:
        image.alpha_composite(window, ((width - window.width) // 2, top))
        top += window.height + gap
    return image


def under_each_other(views):
    """Previews of the whole view under each other, 8 px of the sheet between them."""
    gap = 8
    image = Image.new("RGBA", (views[0].width, len(views) * (views[0].height + gap) - gap), SHEET)
    for row, view in enumerate(views):
        image.alpha_composite(view, (0, row * (view.height + gap)))
    return image


def save_preview(image, path):
    image.resize((image.width * SCALE, image.height * SCALE), Image.NEAREST).convert("RGB").save(path)


def end_screens(coin):
    """
    Each ending over the background of the menu, under each other.
    The background is dimmed like the game behind a screen, so its beams do not run into those of the frame.
    """
    # menu.py imports this module -> imported here, not at the top
    import menu

    art = menu.dusk_sky(menu.sky_bands(), menu.clouds(), 0)
    art.alpha_composite(menu.land(True))
    menu_view = dimmed(art.resize(background.VIEW, Image.NEAREST))
    views = []
    for ending in ENDINGS:
        image = paper()
        end_content(image, coin, ending)
        views.append(centred(menu_view, framed(image)))
    save_preview(under_each_other(views), sprites.PREVIEWS / "screens_end.png")


def leader():
    """One dot of the leader and the gap to the next one, Unity tiles it from the label to the value."""
    image = Image.new("RGBA", (LEADER_STEP, 1))
    image.putpixel((0, 0), LEADER)
    return image


def save():
    ui.SPRITES.mkdir(parents=True, exist_ok=True)
    sprites.save_sprite(SCREEN_FRAME, ui.SPRITES / "ScreenFrame.png")
    sprites.save_sprite(leader(), ui.SPRITES / "Leader.png")


def preview():
    """Each screen over the dimmed surface with the HUD, the tips and the rescue states, at twice the game's pixels."""
    sheets = icons.build()
    coin = sheets["CoinIcon"][0]
    view = hud.hud(background.surface_view(background.build(), background.world_front(buildings.build())), sheets)
    sprites.PREVIEWS.mkdir(parents=True, exist_ok=True)
    screens = {}
    for name, content in (
        ("board", lambda image: board_content(image, coin)),
        ("shop", lambda image: shop_content(image, sheets)),
        ("pause", lambda image: pause_content(image, coin, "paid")),
        ("settings", settings_content),
    ):
        image = paper()
        content(image)
        screens[name] = framed(image)
    for name, screen in screens.items():
        save_preview(centred(dimmed(view), screen), sprites.PREVIEWS / f"screens_{name}.png")
    # The pause in each state of the rescue button under each other
    pauses = []
    for rescue in RESCUES:
        image = paper()
        pause_content(image, coin, rescue)
        pauses.append(framed(image))
    sheet = Image.new("RGBA", (WINDOW[0] + 16, len(pauses) * (WINDOW[1] + 8) + 8), SHEET)
    for row, pause in enumerate(pauses):
        sheet.alpha_composite(pause, (8, 8 + row * (WINDOW[1] + 8)))
    save_preview(sheet, sprites.PREVIEWS / "screens_rescue.png")
    mine = dimmed(hud.hud(hud.mine(), sheets))
    save_preview(centred(mine, tip_window(TIPS[CEILING_TIP])), sprites.PREVIEWS / "screens_tip.png")
    save_preview(tip_sheet(), sprites.PREVIEWS / "screens_tips.png")
    # The summary over the surface the miner wakes up on, the rescue paid in money over the one that spent a free rescue
    summaries = [
        centred(dimmed(view), dialog_window(summary_lines(rescue, coin, pieces), SUMMARY_BUTTONS))
        for rescue, pieces in (("paid", LOST_PIECES), ("free", MANY_LOST_PIECES))
    ]
    save_preview(under_each_other(summaries), sprites.PREVIEWS / "screens_summary.png")
    # A question stands over the pause and dims it too, so its beams do not run into those of the pause
    questions = []
    for rescue, sentences in QUESTIONS:
        image = paper()
        pause_content(image, coin, rescue)
        questions.append(centred(dimmed(centred(dimmed(view), framed(image))), dialog_window(sentences, QUESTION_BUTTONS)))
    save_preview(under_each_other(questions), sprites.PREVIEWS / "screens_questions.png")
    end_screens(coin)


if __name__ == "__main__":
    save()
    preview()
