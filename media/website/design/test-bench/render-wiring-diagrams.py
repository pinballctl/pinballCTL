"""Draw the power and signal wiring sheets with Pillow."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

MEDIA = Path(__file__).resolve().parents[2] / "assets/docs/media"
FONT_DIR = Path("/System/Library/Fonts/Supplemental")
FONT_FILES = ("Arial.ttf", "Arial Bold.ttf")
if not (FONT_DIR / FONT_FILES[0]).exists():
    FONT_DIR = Path("/usr/share/fonts/truetype/liberation2")
    FONT_FILES = ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")

WIDTH = 1640
SCALE = 2
PAPER, INK, MUTED, EDGE = "#f5f7f4", "#152d34", "#47636b", "#c3d1d1"
RED, GOLD, BLACK = "#b83742", "#9a5a10", "#40505b"
TEAL, BLUE, VIOLET, PLAN = "#12756c", "#215e98", "#714586", "#82602c"
LOAD = "#9b4f28"
BOARD, BOARD_EDGE = "#cfe3d5", "#749784"


def pixels(values):
    return tuple(round(value * SCALE) for value in values)


class Sheet:
    def __init__(self, title, subtitle, height):
        self.height = height
        self.image = Image.new("RGB", pixels((WIDTH, height)), PAPER)
        self.draw = ImageDraw.Draw(self.image)
        self.fonts = {}
        self.text(44, 31, title, 45, bold=True)
        self.text(47, 92, subtitle, 20, color=MUTED)

    def text(self, x, y, text, size=17, *, bold=False, anchor="lt", color=INK):
        key = (size, bold)
        if key not in self.fonts:
            self.fonts[key] = ImageFont.truetype(str(FONT_DIR / FONT_FILES[bold]), size * SCALE)
        self.draw.text(pixels((x, y)), text, font=self.fonts[key], fill=color, anchor=anchor)

    def box(self, bounds, fill="#ffffff", outline=EDGE, radius=12, width=1):
        self.draw.rounded_rectangle(pixels(bounds), radius*SCALE, fill=fill, outline=outline, width=width*SCALE)

    def wire(self, points, color, width=4):
        self.draw.line([pixels(point) for point in points], fill=color, width=width*SCALE, joint="curve")

    def pair(self, x1, x2, y, positive):
        self.wire([(x1, y), (x2, y)], positive)
        self.wire([(x1, y+20), (x2, y+20)], BLACK)

    def terminal(self, x, y, color):
        self.draw.ellipse(pixels((x-5, y-5, x+5, y+5)), fill="#fff", outline=color, width=2*SCALE)

    def junction(self, x, y, color):
        self.draw.ellipse(pixels((x-5, y-5, x+5, y+5)), fill=color)

    def dashed(self, x1, x2, y):
        for x in range(x1, x2, 15):
            self.wire([(x, y), (min(x+8, x2), y)], PLAN, 3)

    def heading(self, x, y, title):
        self.text(x, y, title, 16, bold=True, color=MUTED)

    def terminal_pair(self, x, y, positive):
        self.terminal(x, y, positive)
        self.terminal(x, y+20, BLACK)

    def chip(self, x, y, w, h):
        self.box((x, y, x+w, y+h), "#303f47", "#192c35", 4)
        for offset in range(6, w-4, 8):
            for edge in (y, y+h):
                self.wire([(x+offset, edge-3), (x+offset, edge+3)], "#8b9ba0", 2)

    def board(self, x, y, w, h, kind):
        self.box((x, y, x+w, y+h), BOARD, BOARD_EDGE, 9, 2)
        for dx, dy in ((8, 8), (w-8, 8), (8, h-8), (w-8, h-8)):
            self.terminal(x+dx, y+dy, BOARD_EDGE)
        if kind == "screw":
            self.box((x+15, y+14, x+w-15, y+30), "#447760", "#254c41", 3)
            for pin_x in range(x+24, x+w-19, 15):
                self.terminal(pin_x, y+22, "#d5e5de")
        if kind == "esp":
            self.box((x+w-46, y+12, x+w-14, y+43), "#b4bec1", "#74858b", 4)
            self.wire([(x+w-42, y+18), (x+w-20, y+18)], "#e2e9e8", 2)
        if kind == "usb":
            self.box((x+w-36, y+18, x+w-4, y+37), "#afbfc4", "#71868b", 3)
            self.box((x+w-24, y+43, x+w-4, y+58), "#aab9be", "#71868b", 3)
        if kind != "screw":
            self.chip(x+w//3-8, y+h-39, 30, 22)

    def fuse(self, x, y, color, length=72):
        self.box((x, y-13, x+length, y+13), "#f7e9d7", "#a98960", 7, 2)
        self.wire([(x+10, y), (x+length//2-6, y), (x+length//2-1, y-6),
                   (x+length//2+5, y+6), (x+length//2+10, y), (x+length-10, y)], color, 2)
        self.terminal(x, y, color)
        self.terminal(x+length, y, color)

    def caption(self, x, y, title, detail=None):
        self.text(x, y, title, 19, bold=True, anchor="mt")
        if detail:
            self.text(x, y+27, detail, 14, anchor="mt", color=MUTED)

    def footer(self, entries, detail):
        y = self.height-70
        self.box((44, y, WIDTH-44, self.height-20), "#e5eeeb", "#d1dfdc", 8)
        x = 64
        for name, color in entries:
            self.wire([(x, y+16), (x+25, y+16)], color)
            self.text(x+34, y+10, name, 13, bold=True)
            x += 192
        self.text(64, y+32, detail, 12, color=MUTED)

    def save(self, filename):
        self.image.save(MEDIA / filename, quality=94, method=6)


def power_sheet():
    s = Sheet("Test bench · Power and distribution",
              "Follow the DC supply from the left. Each row leaving the fuse block is a separate branch.", 1000)
    for x, title in ((46, "EXTERNAL SUPPLY"), (420, "PROTECTION"), (825, "CONVERSION AND BRANCH FUSES"),
                     (1307, "POWERED COMPONENTS")):
        s.heading(x, 143, title)
    for top, bottom in ((191, 342), (363, 592), (614, 758), (779, 884)):
        s.box((802, top, 1596, bottom), "#fbfdfa", "#dce7e4")
    s.wire([(401, 177), (401, 587)], "#d3dfde", 1)
    s.text(390, 190, "BENCH BOUNDARY", 12, anchor="rt", color=MUTED)

    # Keep the 12 V negative outside the fuse block.
    s.pair(176, 221, 451, RED)
    s.pair(309, 342, 451, RED)
    s.wire([(380, 451), (457, 451)], RED)
    s.wire([(527, 451), (585, 451)], RED)
    s.wire([(380, 471), (407, 471), (407, 547), (430, 547)], BLACK)

    # External adapter, socket, removable plug and two Anderson halves.
    s.box((57, 425, 176, 493), "#34454e", "#20333e", 12, 2)
    s.wire([(91, 425), (91, 385), (66, 385)], BLACK, 6)
    s.box((49, 374, 67, 395), "#34454e", "#20333e", 4)
    s.wire([(54, 375), (54, 368)], BLACK, 2)
    s.wire([(62, 375), (62, 368)], BLACK, 2)
    for x in range(68, 166, 11):
        s.wire([(x, 432), (x, 442)], "#64767f", 2)
    s.text(117, 464, "12 V DC", 18, bold=True, anchor="mm", color="#ffffff")
    s.terminal_pair(176, 451, RED)
    s.caption(116, 510, "AUCARAUTO", "UK adapter · factory socket")
    s.box((221, 438, 258, 485), "#465460", "#233a46", 9, 2)
    s.box((258, 445, 308, 478), "#586974", "#283d48", 5, 2)
    s.wire([(256, 442), (256, 481)], "#b5c5c9", 2)
    s.caption(267, 516, "Car plug lead", "Selection pending")
    for x in (342, 361):
        s.box((x, 434, x+19, 487), "#cdd9de", "#6b838f", 3, 2)
    s.terminal_pair(342, 451, RED)
    s.terminal_pair(380, 451, RED)
    s.caption(361, 376, "Anderson", "Matched halves")
    s.fuse(457, 451, RED, 70)
    s.caption(495, 402, "Main fuse", "Positive lead")
    s.box((430, 532, 559, 563), "#edf0ef", "#91a7a6", 6)
    for x in range(442, 553, 13):
        s.terminal(x, 547, BLACK)
    s.caption(494, 574, "Common DC ground", "GND labels share this return")

    rows = (252, 438, 671, 828)
    s.box((585, 197, 747, 856), "#e2eaed", "#a6bbc3", 10, 2)
    s.wire([(585, 451), (605, 451), (605, 828)], RED)
    s.wire([(605, 451), (605, 252)], RED)
    s.terminal(585, 451, RED)
    for number, (y, title) in enumerate(zip(rows, ("Pi power", "5 V converter", "12 V panel", "Spare way")), 1):
        s.text(621, y-37, f"{number} · {title}", 15, bold=True)
        s.junction(605, y, RED)
        s.wire([(605, y), (634, y)], RED)
        if number <= 3:
            s.fuse(634, y, RED, 55)
            s.wire([(689, y), (825, y)], RED)
            s.terminal(747, y, RED)
        else:
            s.terminal(634, y, PLAN)
            s.terminal(747, y, PLAN)
    s.text(668, 875, "4-way 12 V fuse block", 17, bold=True, anchor="mt")

    # Pi path. USB is a complete cable with its own VBUS and return.
    s.board(848, 208, 168, 83, "usb")
    s.terminal(848, 252, RED)
    s.terminal(848, 272, BLACK)
    s.wire([(825, 252), (848, 252)], RED)
    s.wire([(811, 272), (848, 272)], BLACK)
    s.text(814, 284, "GND", 12, color=BLACK)
    s.text(853, 238, "VIN V", 12, bold=True)
    s.text(853, 265, "VIN G", 12, bold=True)
    s.caption(934, 299, "Pi power board", "P24 · 12 V VIN pads")
    s.board(1126, 215, 153, 74, "usb")
    s.board(1412, 216, 115, 72, "esp")
    s.wire([(1016, 243), (1126, 243)], BLUE, 6)
    s.wire([(1279, 244), (1412, 244)], BLUE, 6)
    s.text(1072, 222, "USB-C power", 13, anchor="mt", color=BLUE)
    s.text(1345, 222, "USB data + VBUS", 13, anchor="mt", color=BLUE)
    s.caption(1204, 299, "Raspberry Pi 5")
    s.caption(1466, 299, "ESP32-S3")

    # Converter output splits before the two positive fuses.
    s.box((846, 414, 1004, 480), "#394c56", "#253d49", 7, 2)
    for x in range(858, 993, 11):
        s.wire([(x, 420), (x, 430)], "#7c9098", 2)
    s.wire([(825, 438), (846, 438)], RED)
    s.wire([(813, 460), (846, 460)], BLACK)
    s.text(814, 472, "GND", 12, color=BLACK)
    for x, color, y in ((846, RED, 438), (846, BLACK, 460), (1004, GOLD, 438), (1004, BLACK, 460)):
        s.terminal(x, y, color)
    s.text(924, 448, "12 V → 5 V", 24, bold=True, anchor="mm", color="#ffffff")
    s.caption(924, 493, "DC–DC converter", "P15 · IN ± / OUT ±")
    s.wire([(1004, 438), (1032, 438), (1032, 405), (1092, 405)], GOLD)
    s.wire([(1032, 438), (1032, 521), (1092, 521)], GOLD)
    s.junction(1032, 438, GOLD)
    s.wire([(1004, 460), (1050, 460), (1050, 425), (1308, 425)], BLACK)
    s.wire([(1050, 460), (1050, 541), (1308, 541)], BLACK)
    s.junction(1050, 460, BLACK)
    for y, label, title, detail in (
        (405, "Lighting fuse", "5V_LED", "Strip power at both injection points + LED buffer"),
        (521, "Logic fuse", "5V_LOGIC", "Sensors · LCD high side · fixed-colour lamps"),
    ):
        s.fuse(1092, y, GOLD)
        s.wire([(1164, y), (1308, y)], GOLD)
        s.text(1128, y-36, label, 14, bold=True, anchor="mt")
        s.box((1308, y-20, 1574, y+59), "#fcf3e1", "#d7bd8e", 7)
        s.terminal_pair(1308, y, GOLD)
        s.text(1323, y-6, title, 18, bold=True)
        s.draw.multiline_text(pixels((1323, y+19)), detail.replace(" + LED", "\n+ LED").replace(" · fixed-colour", "\n· fixed-colour"),
                              font=s.fonts[(14, True)], fill=MUTED, spacing=4*SCALE)

    # Steady panel light and separate lamp drivers.
    s.wire([(825, 671), (939, 671), (939, 649), (1092, 649)], RED)
    s.wire([(939, 671), (939, 702), (1092, 702)], RED)
    s.junction(939, 671, RED)
    s.text(830, 646, "Fused 12 V", 15, bold=True, color=RED)
    s.wire([(956, 669), (1092, 669)], BLACK)
    s.wire([(956, 722), (1092, 722)], BLACK)
    s.text(955, 681, "GND", 12, color=BLACK)
    s.text(955, 730, "GND", 12, color=BLACK)
    s.box((1092, 629, 1568, 680), "#f8e8e9", "#e2b7ba", 7)
    s.box((1092, 688, 1568, 740), "#f8e8e9", "#e2b7ba", 7)
    s.terminal_pair(1092, 649, RED)
    s.terminal_pair(1092, 702, RED)
    s.text(1110, 646, "10 steady blue rings · LED terminals", 17, bold=True)
    s.text(1110, 705, "2 MOSFET drivers · supply terminals", 17, bold=True)
    s.text(1515, 726, "→ Signals sheet", 13, anchor="rt", color=MUTED)

    s.dashed(756, 872, 828)
    s.terminal(872, 828, PLAN)
    s.box((904, 798, 1568, 863), "#fcf0db", "#d6bc81", 8)
    s.box((926, 813, 959, 845), "#b7bec0", "#727b7c", 15, 2)
    s.terminal(942, 829, "#637478")
    s.text(977, 809, "Planned trap magnet · KK-P20/15", 18, bold=True)
    s.text(977, 836, "Leave open until branch protection, driver, suppression and duty limit are verified.", 15, color=PLAN)
    s.footer((("Fused / incoming 12 V", RED), ("5 V supply", GOLD), ("DC return", BLACK), ("USB cable", BLUE)),
             "Open circles mark terminals. Filled dots mark junctions. The launcher and route servo still need electrical designs.")
    s.save("test-bench-wiring-power.webp")


def signal_sheet():
    s = Sheet("Test bench · Signals and loads",
              "The ESP is on the left. Read across each row for signal, supply and return connections.", 1190)
    for x, title in ((46, "ESP32-S3 BREAKOUT"), (410, "INTERFACE / DRIVER"), (1030, "FIELD COMPONENTS")):
        s.heading(x, 144, title)
    rows = (200, 349, 498, 647, 796, 945)
    for y in rows:
        s.box((369, y, 1596, y+132), "#ffffff", "#dce7e4")
    s.box((48, 200, 235, 1077), BOARD, BOARD_EDGE, 12, 2)
    for y in (212, 1065):
        for x in (60, 222):
            s.terminal(x, y, BOARD_EDGE)
    s.box((74, 221, 207, 264), "#abb9bd", "#74868e", 5)
    s.text(140, 241, "USB from Pi", 15, bold=True, anchor="mm")
    s.chip(98, 298, 83, 56)
    s.text(141, 375, "Freenove", 15, anchor="mt", color=MUTED)
    s.text(141, 396, "ESP32-S3", 22, bold=True, anchor="mt")
    s.text(141, 425, "GPIO follows firmware", 13, anchor="mt", color=MUTED)
    s.text(141, 445, "manifest", 13, anchor="mt", color=MUTED)
    s.box((211, 231, 235, 1028), "#48765f", "#2b5141", 4)
    for y in rows:
        s.terminal(235, y+67, TEAL)

    # The device icons sit next to labelled connection points. Repeated
    # devices are shown once, with independent channels called out in text.
    def lane(y, line, color=TEAL, end=1030):
        s.wire([(235, y+67), (end, y+67)], color)
        s.terminal(235, y+67, color)
        s.terminal(end, y+67, color)
        s.text(252, y+53, line, 15, bold=True, color=color)

    def device(x, y, title, first, second=None):
        s.text(x, y+20, title, 21, bold=True)
        s.text(x, y+53, first, 16)
        if second:
            s.text(x, y+80, second, 15, color=MUTED)

    def bridge(y, title, ports, color=TEAL, x=501, w=257, *, paired_output=False):
        s.board(x, y+35, w, 63, "screw")
        s.text(x+w//2+10, y+78, title, 15, bold=True, anchor="mm")
        s.text(x+w//2, y+115, ports, 14, anchor="mm", color=MUTED)
        s.terminal(x, y+67, color)
        if not paired_output:
            s.terminal(x+w, y+67, color)

    y = rows[0]
    lane(y, "8 × IN", end=1105)
    s.text(464, y+35, "Receiver OUT → dedicated ESP input", 17, bold=True)
    s.text(464, y+91, "Verify 0–3.3 V signal. Use a 3.3 V pull-up or level interface as required.", 15, color=MUTED)
    for x, name in ((1105, "RX"), (1151, "TX")):
        s.box((x, y+38, x+31, y+90), "#34474f", "#20343f", 5, 2)
        s.terminal(x+15, y+55, "#6da3a6")
        s.terminal(x+15, y+72, "#9cb4b5")
        s.text(x+15, y+100, name, 12, anchor="mt", color=MUTED)
    s.terminal(1105, y+67, TEAL)
    device(1208, y, "8 break-beam pairs", "TX and RX both get 5V_LOGIC + GND", "One OUT wire per receiver")

    y = rows[1]
    lane(y, "10 × IN", end=1110)
    bridge(y, "10 contact pull-ups", "ESP inputs B7…T7  →  switch pads B8…T8")
    s.text(790, y+45, "NO contact · common return A8", 16, bold=True)
    s.text(790, y+87, "Button ring leads form a separate circuit.", 15, color=MUTED)
    s.box((1110, y+37, 1163, y+91), "#c1cdd0", "#6e8991", 20, 2)
    s.box((1120, y+47, 1153, y+81), "#4f82b6", "#335c83", 15, 2)
    s.terminal(1110, y+67, TEAL)
    device(1208, y, "10 illuminated buttons", "COM → GND · NO → interface board", "Ring + → fused 12 V · ring − → GND")

    y = rows[2]
    lane(y, "SDA / SCL", VIOLET, 1086)
    bridge(y, "I²C level shifter", "N15 / O15 low side  →  N9 / O9 high side", VIOLET)
    s.text(790, y+41, "SDA · SCL · 5V_LOGIC · GND", 16, bold=True)
    s.text(790, y+89, "LCD power leaves at P9 / Q9.", 15, color=MUTED)
    s.box((1086, y+37, 1183, y+94), BOARD, BOARD_EDGE, 6, 2)
    s.box((1096, y+49, 1173, y+81), "#355b8d", "#1a3e62", 3)
    s.text(1135, y+66, "LCD1602", 13, bold=True, anchor="mm", color="#ffffff")
    s.terminal(1086, y+67, VIOLET)
    device(1208, y, "Console LCD", "Match SDA and SCL at the display", "5 V high side · 3.3 V ESP side")

    y = rows[3]
    lane(y, "LED DATA", TEAL, 1086)
    bridge(y, "74AHCT125 + 330 Ω", "A11 input  →  X13 data + X12 return")
    s.text(789, y+92, "Power from 5V_LED distribution.", 15, color=MUTED)
    s.text(794, y+43, "Data and its ground companion", 16, bold=True)
    s.box((1086, y+47, 1183, y+84), "#3d4d52", "#2e4146", 5, 2)
    for x in range(1098, 1180, 19):
        s.box((x, y+55, x+12, y+76), "#f5e4a5", "#ad984d", 2)
    s.terminal(1086, y+67, TEAL)
    device(1208, y, "Addressable LEDs", "DIN → perimeter → status → key lights", "89 + 6 + 6 pixels · inject power twice on perimeter")

    y = rows[4]
    lane(y, "SDA / SCL", VIOLET, 1110)
    bridge(y, "PCA9685 · 3.3 V logic", "SDA / SCL + 3V3 + common GND", VIOLET)
    s.text(790, y+44, "10 separate open-drain returns", 16, bold=True)
    s.text(790, y+89, "Check each channel’s current rating.", 15, color=MUTED)
    for x, color in ((1110, "#268259"), (1134, "#d88735"), (1158, "#b64550")):
        s.box((x, y+52, x+22, y+81), color, "#4c6366", 9)
    s.terminal(1110, y+67, VIOLET)
    device(1208, y, "10 fixed-colour lamps", "Each lamp + → 5V_LOGIC", "Each lamp − → assigned PWM output")

    y = rows[5]
    lane(y, "OUT L / R", BLUE, 757)
    bridge(y, "Lamp-control pull-downs", "K9 → K10 (left)  ·  K16 → L16 (right)", BLUE, x=425, w=236)
    bridge(y, "2 MOSFET drivers", "One per lamp · 12 V supply and return", BLUE, x=757, w=257, paired_output=True)
    s.box((1110, y+38, 1166, y+94), "#a3afb2", "#667f85", 22, 2)
    s.box((1120, y+48, 1156, y+84), "#e2ad36", "#b48026", 16, 2)
    for offset in (60, 76):
        s.wire([(1014, y+offset), (1110, y+offset)], LOAD, 3)
        s.terminal(1014, y+offset, LOAD)
        s.terminal(1110, y+offset, LOAD)
    s.text(1061, y+44, "Load pair", 12, anchor="mt", color=LOAD)
    device(1208, y, "2 yellow output lamps", "Each lamp goes to its driver’s load terminals", "Verify active polarity and OFF at boot/reset")

    s.footer((("GPIO / pixel data", TEAL), ("I²C / switched return", VIOLET), ("Lamp control", BLUE), ("Switched load", LOAD)),
             "A line may represent a harness. The interface-board drawings identify individual pads and the power sheet shows the fused feeds.")
    s.save("test-bench-wiring-signals.webp")


if __name__ == "__main__":
    power_sheet()
    signal_sheet()
