"""Render the Test Bench photo wiring layout with Pillow.

Run from any directory with the project Python environment. Optional argument:
a font directory containing Arial.ttf and Arial Bold.ttf (or Liberation Sans).
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

website = Path(__file__).resolve().parents[2]
media = website / "assets/docs/media"
parts = media / "test-bench-parts"
fonts = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/System/Library/Fonts/Supplemental")
font_names = ("Arial.ttf", "Arial Bold.ttf")
if not (fonts / font_names[0]).exists():
    fonts = Path("/usr/share/fonts/truetype/liberation2") if len(sys.argv) == 1 else fonts
    font_names = ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")

scale = 2
width, height = 1760, 1410
rng = random.Random(36)
paper = Image.frombytes("L", (width, height), bytes(rng.choices(
    [228, 233, 237, 240, 243], weights=[2, 6, 25, 7, 3], k=width * height
)))
canvas = Image.merge("RGB", (paper.point(lambda v: v + 5), paper, paper.point(lambda v: v - 8)))
canvas = canvas.resize((width * scale, height * scale), Image.Resampling.BILINEAR)
draw = ImageDraw.Draw(canvas)
ink, secondary = "#1c2b2e", "#415655"
red, ground, orange = "#b73338", "#343940", "#c3720e"
green, cyan, purple = "#16705d", "#226f9d", "#7a5099"
brown, pending = "#715333", "#8b6a28"


def xy(point):
    return tuple(round(value * scale) for value in point)


def label(x, y, value, size=17, *, bold=False, anchor="lt", fill=ink):
    draw.text(xy((x, y)), value, font=ImageFont.truetype(str(fonts / font_names[bold]), size * scale),
              fill=fill, anchor=anchor)


def rounded(box, radius=7, **style):
    draw.rounded_rectangle(xy(box), radius * scale, **style)


def tag(x, y, value, fill=secondary):
    font = ImageFont.truetype(str(fonts / font_names[1]), 13 * scale)
    half_width = font.getlength(value) / (2 * scale) + 8
    rounded((x-half_width, y-10, x+half_width, y+10), 5, fill="#faf6eb")
    label(x, y, value, 13, bold=True, anchor="mm", fill=fill)


def rounded_path(points, radius=14):
    yield points[0]
    for a, b, c in zip(points, points[1:], points[2:]):
        def inset(point):
            length = ((point[0]-b[0])**2 + (point[1]-b[1])**2)**0.5
            ratio = min(0.5, radius / length) if length else 0
            return tuple(by + (p-by)*ratio for by, p in zip(b, point))
        start, end = inset(a), inset(c)
        for step in range(9):
            t = step / 8
            yield tuple((1-t)**2 * s + 2*t*(1-t)*m + t*t*e for s, m, e in zip(start, b, end))
    yield points[-1]


def cable(points, color, diameter=4, *, dashed=False):
    path = list(rounded_path(points))
    if dashed:
        for a, b in zip(path, path[1:]):
            length = ((a[0]-b[0])**2 + (a[1]-b[1])**2)**0.5
            for offset in range(0, int(length), 14):
                end = min(length, offset + 8)
                segment = [tuple(av + (bv-av)*t/length for av, bv in zip(a, b))
                           for t in (offset, end)]
                draw.line(list(map(xy, segment)), fill=color, width=diameter*scale)
        return
    for dx, dy, shade, thickness in ((1, 3, "#c4b9a6", diameter+3),
                                      (0, 0, "#283832", diameter+2),
                                      (0, 0, color, diameter),
                                      (0, -0.8, ImageColorHighlight[color], 1)):
        draw.line([xy((x+dx, y+dy)) for x, y in path], fill=shade, width=thickness*scale)


ImageColorHighlight = {
    red: "#e67972", ground: "#75797d", orange: "#f1b767", green: "#76bea0", cyan: "#76b6d8",
    purple: "#be9dd6", brown: "#bc9865",
}


def pair(points, color, gap=10):
    cable(points, color, 5)
    cable([(x-4, y+gap) for x, y in points], ground, 4)


def dot(x, y, color):
    draw.ellipse(xy((x-5, y-5, x+5, y+5)), fill=color, outline=ink, width=2)


def photo(name, x, y, w, h, crop=None, background="white", *, face=False):
    path = media / name if "." in name else parts / f"{name}.jpg"
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(tuple(round(value * dimension) for value, dimension in zip(crop, im.size*2)))
    im.thumbnail(xy((w, h)), Image.Resampling.LANCZOS)
    # Remove connected studio background while preserving white parts and lettering.
    sample = im.getpixel((0, 0)) if background == "sample" else (255, 255, 255)
    delta = ImageChops.difference(im, Image.new("RGB", im.size, sample))
    channels = delta.split()
    difference = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
    mask = difference.point(lambda value: 255 if value > 28 else 0)
    mask = pad_mask(mask)
    for edge in ((0, 0), (mask.width-1, 0), (0, mask.height-1), (mask.width-1, mask.height-1)):
        ImageDraw.floodfill(mask, edge, 100, thresh=0)
    mask = mask.crop((1, 1, mask.width-1, mask.height-1))
    mask = mask.point(lambda value: 0 if value == 100 else 255).filter(ImageFilter.GaussianBlur(0.65))
    if face:
        mask = Image.new("L", im.size)
        ImageDraw.Draw(mask).ellipse((0, 0, im.width-1, im.height-1), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(0.65))
    at = (round(x*scale - im.width/2), round(y*scale - im.height/2))
    shadow = mask.filter(ImageFilter.GaussianBlur(5)).point(lambda value: value*43//100)
    canvas.paste("#6b5d49", (at[0]+5, at[1]+8, at[0]+5+im.width, at[1]+8+im.height), shadow)
    canvas.paste(im, at, mask)


def pad_mask(mask):
    expanded = Image.new("L", (mask.width+2, mask.height+2))
    expanded.paste(mask, (1, 1))
    return expanded


def caption(x, y, title, detail=""):
    label(x, y, title, 19, bold=True, anchor="mt")
    if detail:
        label(x, y+25, detail, 14, anchor="mt", fill=secondary)


# The power loom runs left to right. Return runs are shown alongside their feed
# or enclosed in a labelled cable bundle. Route crossings have no junction.
pair([(198, 237), (345, 237), (502, 237)], red)
cable([(652, 237), (784, 237)], red, 5)
cable([(652, 247), (710, 247)], ground, 4)
cable([(822, 237), (967, 237)], red, 5)
cable([(710, 247), (710, 294), (1272, 294), (1272, 253)], ground)
cable([(1034, 262), (1034, 325), (145, 325), (145, 424)], red, 5)
cable([(1054, 262), (1054, 355), (444, 355), (444, 418)], red, 5)
cable([(1076, 259), (1076, 381), (1497, 381), (1497, 412)], red, 5)
cable([(1497, 381), (1630, 381), (1630, 412)], red, 5)
dot(1497, 381, red)
cable([(1436, 381), (1436, 917), (1240, 917), (1240, 955)], red, 5)
dot(1436, 381, red)
cable([(1274, 264), (1274, 308), (168, 308), (168, 424)], ground)
cable([(1286, 264), (1286, 341), (465, 341), (465, 418)], ground)
cable([(1300, 265), (1300, 396), (1650, 396), (1650, 417)], ground)
cable([(1518, 396), (1518, 418)], ground)
dot(1518, 396, ground)
cable([(1300, 396), (1300, 923), (1260, 923), (1260, 955)], ground)
dot(1300, 396, ground)
# Proposed actuator feeds intentionally end at the design boundary.
cable([(1089, 259), (1089, 307), (1581, 307), (1581, 260)], pending, 3, dashed=True)

# Host power and data, converters and the two downstream fuse holders.
cable([(142, 485), (142, 620)], ground, 12)
cable([(233, 668), (361, 668)], cyan, 10)
cable([(428, 481), (428, 547), (343, 547), (343, 590)], orange, 5)
cable([(428, 547), (567, 547), (567, 590)], orange, 5)
dot(428, 547, orange)
cable([(470, 480), (470, 533), (318, 533), (318, 634), (339, 634),
       (339, 776), (58, 776), (58, 1225), (163, 1225)], ground, 4)
cable([(470, 533), (591, 533), (591, 636), (563, 636),
       (563, 773), (967, 773)], ground, 4)
dot(470, 533, ground)
cable([(343, 619), (343, 766), (62, 766), (62, 1215), (167, 1215)], orange, 5)
cable([(567, 619), (567, 763), (977, 763)], orange, 5)
pair([(740, 763), (740, 706)], orange)
dot(740, 763, orange)
dot(736, 773, ground)
pair([(567, 754), (567, 834), (123, 834), (123, 889)], orange)
dot(567, 754, orange)
dot(563, 764, ground)
pair([(343, 750), (343, 789), (702, 789), (702, 707)], orange)
dot(343, 750, orange)
dot(339, 760, ground)

# USB-powered ESP, interface-board breakouts, display and panel indicators.
cable([(516, 645), (645, 645)], purple, 9)
cable([(516, 686), (608, 686), (608, 902), (138, 902)], green, 8)
cable([(517, 628), (576, 628), (576, 606), (1138, 606)], purple, 6)
cable([(793, 673), (1016, 673)], purple, 9)
cable([(791, 691), (829, 691), (829, 906), (960, 906), (960, 955)], cyan, 9)
cable([(796, 625), (853, 625), (853, 530), (1448, 530), (1448, 454)], cyan)
cable([(809, 626), (869, 626), (869, 551), (1590, 551), (1590, 454)], cyan)
cable([(1475, 457), (1475, 496)], brown, 6)
cable([(1609, 458), (1609, 496)], brown, 6)
cable([(730, 704), (730, 1093), (128, 1093), (128, 1199), (167, 1199)], green, 5)
cable([(1235, 605), (1340, 605), (1340, 808), (1721, 808), (1721, 1189), (1650, 1189)], purple, 10)

# Sensor and console harness fan-outs; wide jackets carry the conductors labelled
# beside each branch. Each drop serves a single physical device or sensor pair.
sensor_x = [104 + index*81 for index in range(8)]
cable([(104, 901), (sensor_x[-1]+14, 901)], green, 9)
cable([(sensor_x[0]-18, 887), (sensor_x[-1]+8, 887)], orange, 4)
cable([(sensor_x[0]-11, 882), (sensor_x[-1]+21, 882)], ground, 4)
for x in sensor_x:
    cable([(x+14, 901), (x+14, 953)], green, 4)
    cable([(x-18, 887), (x-18, 950)], orange, 3)
    cable([(x-11, 882), (x-11, 950)], ground, 3)
    cable([(x+8, 887), (x+8, 950)], orange, 3)
    cable([(x+21, 882), (x+21, 950)], ground, 3)

button_x = [904 + index*83 for index in range(10)]
cable([(button_x[0], 954), (button_x[-1], 954)], cyan, 8)
cable([(button_x[0], 967), (button_x[-1], 967)], red, 4)
cable([(button_x[0], 975), (button_x[-1], 975)], ground, 4)
cable([(1240, 950), (1240, 967)], red, 5)
cable([(1260, 952), (1260, 975)], ground, 4)
dot(1240, 967, red)
dot(1260, 975, ground)
for x in button_x:
    cable([(x-9, 954), (x-9, 1009)], cyan, 5)
    cable([(x+3, 967), (x+3, 1009)], red, 3)
    cable([(x+11, 975), (x+11, 1009)], ground, 3)

status_x = [992 + index*74 for index in range(10)]
cable([(status_x[0], 1189), (status_x[-1], 1189)], purple, 8)
cable([(977, 763), (977, 793), (1705, 793), (1705, 1175), (status_x[0]-8, 1175)], orange, 5)
dot(977, 763, orange)
for x in status_x:
    cable([(x, 1189), (x, 1231)], purple, 5)
    cable([(x-8, 1175), (x-8, 1231)], orange, 3)

# Lighting data order and the second power injection point.
cable([(410, 1204), (507, 1204)], green, 6)
cable([(581, 1204), (666, 1204)], green, 6)
pair([(410, 1214), (507, 1214)], orange)
pair([(581, 1214), (666, 1214)], orange)
pair([(132, 1215), (132, 1268), (377, 1268), (377, 1221)], orange)
dot(132, 1215, orange)
dot(128, 1225, ground)

# Large components and harness connection points.
photo("p28-aucarauto", 142, 213, 160, 155, background="sample")
rounded((338, 219, 427, 254), 13, fill="#303536", outline="#182021", width=2*scale)
rounded((343, 223, 410, 231), 4, fill="#535e5d")
rounded((421, 228, 442, 242), 4, fill="#717472")
photo("p29-sentorise", 580, 222, 169, 93, (0.03, 0.03, 0.97, 0.57))
photo("p18", 803, 230, 95, 54, (0.83, 0.64, 0.96, 0.91))
photo("p17", 1020, 228, 149, 117, (0, 0.11, 0.63, 0.79))
photo("p22", 1272, 226, 124, 85)
photo("p24-geeekpi", 150, 451, 166, 103)
photo("p15", 448, 449, 117, 112)
for x in (343, 567):
    photo("p18", x, 602, 74, 48, (0.83, 0.64, 0.96, 0.91))
photo("p11", 151, 674, 176, 126)
photo("p14", 437, 672, 167, 128, (0.04, 0, 0.96, 0.84))
photo("p13", 437, 666, 39, 81, (0.1, 0.06, 0.4, 0.69))
photo("bench-interface-realistic-v1.png", 724, 665, 158, 101, (0.16, 0.15, 0.83, 0.84), background="sample")
photo("p08-single", 1070, 680, 142, 80, (0, 0, 1, 0.47))
photo("p26-hailege-pca9685", 1186, 609, 117, 71, (0.3, 0.02, 0.98, 0.55))
# The indicator-channel bundle originates at the PCA9685.
# The two short branches carry power and ground to the respective drivers.
for x in (1475, 1609):
    photo("p16", x, 433, 92, 69, (0.02, 0.13, 0.48, 0.44))
    photo("p07-indicator", x, 517, 78, 60, (0.02, 0, 0.9, 0.52))

# No electrical connection past the proposed-branch handoff.
rounded((1410, 150, 1715, 271), 12, fill="#f5ead4", outline="#ae8e50", width=2*scale)
photo("p30-kk-p20-15-reference", 1472, 209, 96, 63, (0.05, 0.28, 0.95, 0.72), background="sample")
label(1530, 171, "PLANNED 12 V", 14, bold=True, fill=pending)
label(1530, 195, "KK-P20/15 trap magnet", 16, bold=True)
label(1530, 222, "Driver and protection TBD", 13)
label(1530, 244, "Leave the branch open", 13)

sensor_names = ("T1", "T2", "T3", "Ready", "Onfield", "Bump 1", "Bump 2", "Drain")
for index, (x, name) in enumerate(zip(sensor_x, sensor_names)):
    photo("p05-treedix-two-pairs", x-14, 957, 24, 53, (0.46, 0.050, 0.56, 0.265))
    photo("p05-treedix-two-pairs", x+14, 957, 24, 53, (0.70, 0.045, 0.79, 0.263))
    label(x, 995, name, 14, bold=True, anchor="mt")

button_names = ("Start", "Fire", "Lock", "Ramp", "Orbit", "Target", "Bump 1", "Bump 2", "L flip", "R flip")
for x, name in zip(button_x, button_names):
    photo("p06", x, 1021, 57, 68, (0.58, 0.20, 1, 0.86))
    label(x, 1061, name, 13, bold=True, anchor="mt")

for index, x in enumerate(status_x):
    # The product photo shows five colours, each supplied twice.
    left = (0.01, 0.17, 0.34, 0.50, 0.67)[index % 5]
    photo("p25-gebildet-indicators", x, 1241, 46, 46,
          (left, 0.63, left+0.11, 0.775), face=True)
    label(x, 1276, str(index+1), 13, bold=True, anchor="mt")

for x, w, h, crop in ((290, 243, 88, None), (545, 81, 42, (0.13, 0.44, 0.88, 0.67)),
                       (710, 81, 42, (0.13, 0.44, 0.88, 0.67))):
    photo("p09-tesfish-2m", x, 1210, w, h, crop)

# Headings and labels are drawn independently of raster part photos.
label(45, 35, "Pinball CTL test bench", 50, bold=True)
label(47, 99, "Overhead wiring loom  /  component photos and harness routes", 24, fill=secondary)
label(1715, 63, "BENCH WIRING PLAN", 16, bold=True, anchor="rt", fill=secondary)
label(1715, 91, "Layout view · zoom for labels", 15, anchor="rt", fill=secondary)

for x, y, title, detail in (
    (144, 281, "AUCARAUTO adapter", "P28 · factory UK plug and car socket"),
    (389, 265, "Car-socket pigtail", "Verify rating, fit and polarity"),
    (580, 271, "Anderson disconnect", "P29 · matched cable and panel halves"),
    (803, 268, "Main fuse", "P18 · inline, positive only"),
    (1008, 153, "12 V fuse block", "P17 · Pi / 5 V / 12 V panel / spare"),
    (1270, 153, "Common return", "P22 · ground distribution"),
    (160, 510, "Pi 5 power board", "P24 · 12 V VIN: V / G"),
    (613, 450, "12 V → 5 V converter", "P15 · lighting and logic"),
    (151, 735, "Raspberry Pi 5", "P10–P12 · cooler / microSD"),
    (437, 731, "ESP32-S3 + breakout", "P13/P14 · USB-powered"),
    (724, 729, "Interface board", ""),
    (1074, 720, "I²C LCD1602", "P08 · 5 V logic rail"),
    (1236, 656, "PCA9685", "P26 · 3.3 V logic"),
    (1542, 340, "Flipper lamp drivers", "P16 · left and right"),
    (1542, 570, "Yellow output lamps", "P07 · left and right"),
):
    caption(x, y, title, detail)

tag(631, 322, "PI BRANCH", red)
tag(713, 355, "CONVERTER BRANCH", red)
tag(1259, 376, "12 V PANEL BRANCH", red)
tag(1090, 306, "SPARE WAY / PLANNED", pending)
tag(142, 570, "USB-C POWER")
tag(291, 667, "USB DATA + POWER", cyan)
tag(343, 563, "5 V LIGHTING FUSE", orange)
tag(567, 564, "5 V LOGIC FUSE", orange)
tag(579, 644, "3V3 / GND / I/O", purple)
tag(930, 606, "SDA / SCL / 3V3 / GND", purple)
tag(912, 673, "LCD · 5 V / GND / SDA / SCL", purple)
tag(989, 552, "LEFT / RIGHT DRIVER CONTROL", cyan)
tag(1361, 917, "STEADY 12 V RING BUS", red)
tag(663, 788, "LED BUFFER / RESERVOIR SPUR", orange)
tag(886, 762, "5 V LOGIC DISTRIBUTION", orange)
tag(518, 837, "5 V / GND", orange)
tag(109, 1092, "LED DATA + GND", green)
tag(464, 1194, "DATA / 5 V", green)
tag(624, 1194, "DATA / 5 V", green)
tag(372, 1270, "SECOND POWER FEED", orange)
tag(1497, 809, "10 SWITCHED RETURNS", purple)

label(74, 803, "8 break-beam pairs", 24, bold=True)
label(75, 855, "5 V + GND to both heads · separate 3.3 V-safe receiver input per pair", 15, fill=secondary)
label(890, 862, "10 illuminated buttons", 24, bold=True)
label(891, 891, "One NO input per button · separate steady 12 V rings", 15, fill=secondary)
label(73, 1111, "Addressable lighting", 24, bold=True)
label(73, 1142, "5 V power / return and chained data", 15, fill=secondary)
label(289, 1253, "89 perimeter pixels", 15, bold=True, anchor="mt")
label(543, 1238, "6 status", 15, bold=True, anchor="mt")
label(709, 1238, "6 key lights", 15, bold=True, anchor="mt")
label(956, 1121, "10 fixed-colour status lamps", 24, bold=True)
label(957, 1150, "5 V common feed · individual PCA9685 open-drain returns", 15, fill=secondary)

label(852, 1298, "Prototype 2 launcher and route servo · wiring pending selection", 14,
      bold=True, anchor="mm", fill=pending)
rounded((45, 1318, 1715, 1381), 10, fill="#e0daca")
for ix, (color, name) in enumerate(((red, "12 V"), (ground, "Ground / USB power"), (orange, "Fused 5 V"),
                                    (green, "Sensor / pixel signal"), (cyan, "Control / USB data"),
                                    (purple, "I²C / mixed I/O"), (brown, "Switched lamp loads"),
                                    (pending, "Planned branch"))):
    x = 65 + ix*206
    cable([(x, 1341), (x+28, 1341)], color, 4, dashed=color == pending)
    label(x+36, 1342, name, 13, bold=True, anchor="lm")
label(65, 1364, "Colours identify routes. Dot = junction; plain crossing = no connection. Wide cables represent bundled conductors.", 13, fill=secondary, anchor="lm")
label(1695, 1364, "Photo composite · sizes and terminal positions are illustrative", 13, fill=secondary, anchor="rm")

canvas.save(media / "test-bench-wiring-loom.webp", quality=93, method=6)
