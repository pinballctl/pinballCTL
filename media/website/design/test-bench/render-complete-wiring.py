"""Render one continuous terminal-to-terminal view of the test bench."""
from math import hypot
from pathlib import Path
from runpy import run_path

from PIL import Image

source = run_path(str(Path(__file__).with_name("render-wiring-diagrams.py")))
Sheet = source["Sheet"]
PAPER, INK, MUTED, EDGE, RED, GOLD, BLACK, TEAL, BLUE, VIOLET, PLAN, LOAD, BOARD, BOARD_EDGE = (
    source[key] for key in ("PAPER", "INK", "MUTED", "EDGE", "RED", "GOLD", "BLACK", "TEAL", "BLUE",
                            "VIOLET", "PLAN", "LOAD", "BOARD", "BOARD_EDGE")
)
CABLE, LOGIC_3V3 = source["CABLE"], source["LOGIC_3V3"]

# FNK0099 Lite on the FNK0091 breakout. These are GPIO numbers, not header positions.
SENSOR_GPIOS = dict(zip(source["SENSORS"], range(4, 12), strict=True))
BUTTON_GPIOS = (14, 15, 16, 17, 1, 38, 39, 40, 41, 42)
ESP_GPIOS = {
    **{f"IN · {name}": pin for name, pin in SENSOR_GPIOS.items()},
    **{f"BTN{index:02}": pin for index, pin in enumerate(BUTTON_GPIOS, 1)},
    "SDA": 12,
    "SCL": 13,
    "LED DATA": 18,
    "OUT · left lamp": 21,
    "OUT · right lamp": 47,
}

s = Sheet("Pinball CTL test bench · Complete wiring",
          "Power enters at the upper left. Follow the individual conductors to the terminal on each illustrated component.", 4120, width=3000)
terminals = {}
connections = []
components = []
stripes = []

# Shared tracks are electrical distribution nodes. Each load has its own drawn
# conductor from its take-off point. No splice hardware or connector count is
# implied by the drawing.
rails = {
    "panel+": (1710, 442, 3810, RED),
    "panel−": (1735, 462, 3630, BLACK),
    "logic+": (1760, 398, 3200, GOLD),
    "logic−": (1785, 419, 2260, BLACK),
    "pixel+": (1810, 366, 2510, GOLD),
    "pixel−": (1835, 386, 2510, BLACK),
    "ground": (1860, 480, 3830, BLACK),
}
rail_taps = set()
planned_taps = []


def component(name, box, left=(), right=(), *, fill=BOARD, outline=BOARD_EDGE, subtitle="", icon=None):
    """Register one part and the terminal coordinates around its case."""
    x, y, w, h = box
    components.append((name, box, fill, outline, subtitle, icon))
    for pins, edge, anchor, step in ((left, x, "lm", 12), (right, x+w, "rm", -12)):
        for label, cy, color in pins:
            if not y <= cy <= y+h:
                raise ValueError(f"Terminal outside case: {name} {label}")
            key = (name, label)
            if key in terminals:
                raise ValueError(f"Duplicate terminal: {key}")
            terminals[key] = edge, cy, color, anchor, step


def point(name, pin):
    return terminals[(name, pin)][:2]


def line(points, color, *, planned=False, bridge=True):
    connections.append((points, color, planned, bridge))


def connect(a, b, color, *, gutter=None, planned=False):
    p, q = point(*a), point(*b)
    points = [p, q] if p[1] == q[1] else [p, (gutter, p[1]), (gutter, q[1]), q]
    if p[1] != q[1] and gutter is None:
        raise ValueError(f"Choose a gutter for {a} to {b}")
    line(points, color, planned=planned)


def tap(rail, target, *, planned=False):
    x, top, bottom, color = rails[rail]
    dest = point(*target)
    if not top <= dest[1] <= bottom:
        raise ValueError(f"Tap {rail} outside rail: {target}")
    start = (x, dest[1])
    line([start, dest], PLAN if planned else color, planned=planned)
    if not planned:
        rail_taps.add((x, dest[1], color))


def pins(labels, first, colors, step=18):
    return [(label, first+index*step, color) for index, (label, color) in enumerate(zip(labels, colors, strict=True))]


def band(title, detail, top, x=1905, right=2947):
    stripes.append((title, detail, top, x, right))


def render_line(points, color, planned, bridge):
    # The paper gap keeps a crossing distinct from a filled junction.
    for a, b in zip(points, points[1:]):
        if a == b:
            continue
        if bridge and a[1] == b[1]:
            s.wire([a, b], PAPER, 8)
        if not planned:
            s.wire([a, b], color, 3)
            continue
        length = hypot(b[0]-a[0], b[1]-a[1])
        for length_start in range(0, int(length), 13):
            factors = (length_start/length, min(length, length_start+7)/length)
            s.wire([tuple(first+(last-first)*t for first, last in zip(a, b)) for t in factors], color, 3)


def render():
    for name, detail, y, x, right in stripes:
        s.box((x, y, right, y+54), "#e5eeeb", "#d4e0dc", 7)
        s.text(x+14, y+8, name, 23, bold=True)
        s.text(x+15, y+34, detail, 14, color=MUTED)
    for x, top, bottom, color in rails.values():
        s.wire([(x, top), (x, bottom)], color, 4)
    # Lay vertical segments first so horizontal bridges remain visible at crossings.
    for points, color, planned, bridge in connections:
        for a, b in zip(points, points[1:]):
            if a[0] == b[0]:
                render_line([a, b], color, planned, False)
    for points, color, planned, bridge in connections:
        for a, b in zip(points, points[1:]):
            if a[0] != b[0]:
                render_line([a, b], color, planned, bridge)
    for x, y, color in sorted(rail_taps):
        s.junction(x, y, color)
    for x, y in planned_taps:
        s.terminal(x, y, PLAN)
    for name, (x, y, w, h), fill, outline, subtitle, icon in components:
        s.box((x, y, x+w, y+h), fill, outline, 9, 2)
        dark = fill == "#354a54"
        title_offset, title_size = (3, 12) if h < 30 else (9, 17)
        s.text(x+w/2, y+title_offset, name, title_size, bold=True, anchor="mt", color="#ffffff" if dark else INK)
        if subtitle:
            s.text(x+w/2, y+30, subtitle, 13, anchor="mt", color="#e3eeef" if dark else MUTED)
        if icon:
            icon(x, y, w, h)
    for (part, name), (x, y, color, anchor, step) in terminals.items():
        s.terminal(x, y, color)
        pin = ESP_GPIOS.get(name) if part == esp else None
        label = f"GPIO{pin} · {name}" if pin is not None else name
        s.text(x+step, y, label, 14, anchor=anchor)
    s.text(53, 548, "Distribution rails · left to right", 22, bold=True)
    legends = (
        ("12 V panel positive", RED), ("12 V panel return", BLACK),
        ("5V_LOGIC", GOLD), ("5 V logic return", BLACK), ("5V_LED", GOLD),
        ("5 V lighting return", BLACK), ("Common DC ground", BLACK),
    )
    for index, (legend, color) in enumerate(legends, 1):
        y = 575 + 26*index
        s.text(53, y, str(index), 15, bold=True)
        s.wire([(81, y+9), (117, y+9)], color, 3)
        s.text(129, y, legend, 16, color=color)
        x, _, _, _ = tuple(rails.values())[index-1]
        s.text(x+11, 502, str(index), 11, bold=True, anchor="mm")
    s.text(53, 795, "Each tap represents a separate wire from a distribution node.", 15, color=MUTED)
    s.text(53, 819, "Check the splitter layout and capacity on the carrier.", 15, color=MUTED)
    s.text(53, 856, "Dashed sensor pull-ups apply only where an external 3.3 V pull-up is needed.", 14, color=MUTED)
    s.text(53, 880, "Verify each receiver output before connecting it to the ESP.", 14, color=MUTED)
    s.text(53, 1350, "Interface board · internal connections", 23, bold=True)
    for file, y in (("bench-interface-layout-v1.png", 1390), ("bench-interface-solder-v1.png", 1955)):
        inset = Image.open(source["MEDIA"] / file).convert("RGB")
        inset.thumbnail((1560, 1200), Image.Resampling.LANCZOS)
        s.image.paste(inset, (104, 2*y))
    s.text(53, 2510, "Match pad IDs at the centre of the diagram to the corresponding pad on the board.", 14, color=MUTED)
    s.footer((("12 V", RED), ("5 V", GOLD), ("DC return", BLACK), ("3.3 V", LOGIC_3V3),
              ("GPIO / data", TEAL), ("I²C / PWM", VIOLET), ("Trigger", BLUE), ("Switched load", LOAD),
              ("Factory cable", CABLE), ("Planned / open", PLAN)),
             "Open circle = component terminal. Filled dot = junction. Small gaps at crossings indicate separate conductors. Match part markings before wiring.")
    s.save("test-bench-wiring-complete.webp")


def chip_icon(x, y, w, h):
    s.chip(x+w//2-18, y+h//2-9, 36, 18)


def dial_icon(x, y, w, h):
    s.box((x+w-107, y+h//2-19, x+w-67, y+h//2+21), "#b1c1c7", "#6a858c", 18, 2)
    s.box((x+w-100, y+h//2-12, x+w-74, y+h//2+14), "#6795be", "#345d83", 12)


def source_icon(x, y, w, h):
    for offset in range(19, w-14, 12):
        s.wire([(x+offset, y+h-18), (x+offset, y+h-10)], "#748b94", 2)


band("Power entry, protection and conversion", "12 V DC enters at the left. The factory mains lead and car socket stay intact.", 142, 46)
p24 = "Pi power board"
pi = "Raspberry Pi 5"
esp = "ESP32-S3 breakout"
iface = "Interface perfboard"
pca = "PCA9685"
power_parts = (
    ("AUCARAUTO", (46, 239, 172, 94), [], [("Car socket", 304, CABLE)], "#354a54", "External 12 V adapter", source_icon),
    ("Car plug lead", (247, 239, 175, 122), [("Plug", 304, CABLE)],
     pins(("+", "−"), 304, (RED, BLACK), 24), "#fff9ee", "Selection pending", None),
    ("Cable Anderson", (465, 239, 155, 122), pins(("+", "−"), 304, (RED, BLACK), 24),
     pins(("Mate +", "Mate −"), 304, (RED, BLACK), 24), "#e0e9ed", "", None),
    ("Panel Anderson", (655, 239, 155, 122), pins(("Mate +", "Mate −"), 304, (RED, BLACK), 24),
     pins(("+", "−"), 304, (RED, BLACK), 24), "#e0e9ed", "", None),
    ("Main fuse", (868, 239, 140, 92), [("Source", 304, RED)], [("Load", 304, RED)], "#f9ecdb", "Positive lead", None),
    ("12 V fuse block", (1088, 220, 203, 229), [("Feed", 304, RED)],
     pins(("Way 1", "Way 2", "Way 3", "Way 4 open"), 276, (RED, RED, RED, PLAN), 44), "#e0e9ed", "Three fitted branches", None),
    (p24, (1395, 205, 166, 117), pins(("VIN V", "VIN G"), 271, (RED, BLACK)),
     [("USB-C out", 272, CABLE)], BOARD, "P24 · input pads", None),
    (pi, (1644, 205, 195, 117), [("USB-C in", 272, CABLE)],
     pins(("USB-A", "Fan header"), 260, (CABLE, CABLE), 27), BOARD, "Host", chip_icon),
    ("Pi active cooler", (1960, 202, 166, 91), [("Fan plug", 287, CABLE)], [], "#e0e9ed", "Factory lead", None),
    ("12 → 5 V", (1405, 338, 166, 122), pins(("IN+", "IN−"), 391, (RED, BLACK)),
     pins(("OUT+", "OUT−"), 386, (GOLD, BLACK)), BOARD, "P15 converter", chip_icon),
    ("LED fuse", (1980, 340, 160, 56), [("Source", 366, GOLD)], [("Load", 366, GOLD)], "#f9ecdb", "", None),
    ("Logic fuse", (1980, 412, 160, 56), [("Source", 438, GOLD)], [("Load", 438, GOLD)], "#f9ecdb", "", None),
)
for name, box, left, right, fill, subtitle, icon in power_parts:
    component(name, box, left, right, fill=fill, subtitle=subtitle, icon=icon)
connect(("AUCARAUTO", "Car socket"), ("Car plug lead", "Plug"), CABLE)
for symbol, color in (("+", RED), ("−", BLACK)):
    connect(("Car plug lead", symbol), ("Cable Anderson", symbol), color)
    connect(("Cable Anderson", "Mate "+symbol), ("Panel Anderson", "Mate "+symbol), color)
connect(("Panel Anderson", "+"), ("Main fuse", "Source"), RED)
connect(("Main fuse", "Load"), ("12 V fuse block", "Feed"), RED)
connect(("12 V fuse block", "Way 1"), (p24, "VIN V"), RED, gutter=1357)
connect(("12 V fuse block", "Way 2"), ("12 → 5 V", "IN+"), RED, gutter=1344)
connect((p24, "USB-C out"), (pi, "USB-C in"), CABLE)
connect((pi, "Fan header"), ("Pi active cooler", "Fan plug"), CABLE)
line([point("Panel Anderson", "−"), (837, 328), (837, 480), (1860, 480)], BLACK)
line([(1860, 480), (1380, 480), (1380, 289), point(p24, "VIN G")], BLACK)
line([(1380, 409), point("12 → 5 V", "IN−")], BLACK)
rail_taps.add((1380, 409, BLACK))
line([point("12 V fuse block", "Way 3"), (1316, 364), (1316, 470), (1690, 470), (1690, 442), (1710, 442)], RED)
line([(1860, 480), (1735, 480), (1735, 462)], BLACK)
line([point("12 → 5 V", "OUT+"), (1598, 386), (1598, 366), point("LED fuse", "Source")], GOLD)
line([(1598, 386), (1598, 438), point("Logic fuse", "Source")], GOLD)
rail_taps.add((1598, 386, GOLD))
line([point("LED fuse", "Load"), (2190, 366), (2190, 326), (1810, 326), (1810, 366)], GOLD)
line([point("Logic fuse", "Load"), (2207, 438), (2207, 398), (1760, 398)], GOLD)
line([point("12 → 5 V", "OUT−"), (1619, 404), (1619, 386), (1835, 386)], BLACK)
line([(1619, 404), (1619, 419), (1785, 419)], BLACK)
rail_taps.add((1619, 404, BLACK))
line([(1835, 520), (1860, 520)], PLAN, planned=True)
s.text(1910, 480, "Link output return to common GND if the converter is isolated.", 14, color=MUTED)

sensor_rows = [(name, 587+index*92) for index, name in enumerate(source["SENSORS"])]
button_rows = [(name, 1410+index*75, pad) for index, (name, pad)
               in enumerate(zip(source["BUTTONS"], "BDFHJLNPRT", strict=True))]
esp_right = [("Serial USB-C", 548, CABLE)]
esp_right += [(f"IN · {name}", y+83, TEAL) for name, y in sensor_rows]
esp_right += [(f"BTN{index:02}", y+24, TEAL) for index, (_, y, _) in enumerate(button_rows, 1)]
esp_right += [
    ("3V3", 2228, LOGIC_3V3), ("GND", 2246, BLACK),
    ("SDA", 2264, VIOLET), ("SCL", 2282, VIOLET),
    ("LED DATA", 2364, TEAL),
    ("OUT · left lamp", 2471, BLUE), ("OUT · right lamp", 2495, BLUE),
    ("Trap trigger · TBD", 2775, PLAN),
]
component(esp, (885, 488, 235, 2343), right=esp_right,
          subtitle="FNK0099 Lite · FNK0091 breakout")
connect((pi, "USB-A"), (esp, "Serial USB-C"), CABLE, gutter=1886)

band("Break-beam sensors", "Each TX has two wires. Each RX has two supply wires and a separate input wire.", 529)
for name, y in sensor_rows:
    tx, rx = f"{name} TX", f"{name} RX"
    component(tx, (2135, y, 185, 43), pins(("+5 V", "GND"), y+19, (GOLD, BLACK), 17),
              fill="#e1e9ed", outline="#97aeb7")
    component(rx, (2440, y+24, 202, 68), pins(("+5 V", "GND", "OUT"), y+47, (GOLD, BLACK, TEAL)),
              fill="#e1e9ed", outline="#97aeb7")
    for part in (tx, rx):
        tap("logic+", (part, "+5 V"))
        tap("logic−", (part, "GND"))
    connect((esp, f"IN · {name}"), (rx, "OUT"), TEAL)
    resistor = f"R · {name}"
    component(resistor, (1956, y+85, 85, 20), [(" ", y+90, PLAN)], [("  ", y+90, PLAN)],
              fill="#fbefda", outline="#bb9a57")
    line([(1684, y+90), point(resistor, " ")], PLAN, planned=True)
    line([point(resistor, "  "), (2418, y+90), (2418, y+83)], PLAN, planned=True)
    planned_taps.extend(((1684, y+90), (2418, y+83)))

last_pullup = sensor_rows[-1][1]+90
line([(1684, 589), (1684, last_pullup)], PLAN, planned=True)
line([(1183, 2228), (1183, 589), (1684, 589)], PLAN, planned=True)

band("Illuminated buttons", "NO and COM are the switch contacts. The LED ring has its own 12 V and return terminals.", 1340)

iface_left = [(f"{pad}7", y+24, TEAL) for _, y, pad in button_rows]
iface_right = [(f"{pad}8", y+24, TEAL) for _, y, pad in button_rows]
iface_left += [
    ("P15 · 3V3", 2228, LOGIC_3V3), ("Q15 · GND", 2246, BLACK),
    ("N15 · SDA low", 2264, VIOLET), ("O15 · SCL low", 2282, VIOLET), ("A11 · LED_IN", 2364, TEAL),
    ("K9 · Lamp L in", 2471, BLUE), ("K16 · Lamp R in", 2495, BLUE),
]
iface_right += [
    ("A8 · COM return", 1404, BLACK), ("M9 · 5V_LOGIC", 2210, GOLD),
    ("N9 · SDA high", 2276, VIOLET), ("O9 · SCL high", 2294, VIOLET),
    ("P9 · LCD VCC", 2312, GOLD), ("Q9 · LCD GND", 2330, BLACK),
    ("X13 · Buffered data", 2409, TEAL), ("X12 · Data GND", 2427, BLACK),
    ("V7 · Reservoir +", 2457, GOLD), ("X7 · Reservoir −", 2476, BLACK),
    ("K10 · Lamp L out", 2506, BLUE), ("L16 · Lamp R out", 2532, BLUE),
]
component(iface, (1259, 1380, 281, 1173), iface_left, iface_right,
          subtitle="Pad IDs match the separate copper drawing")
for index, (name, y, pad) in enumerate(button_rows, 1):
    btn = f"BTN{index:02} · {name}"
    component(btn, (2140, y, 270, 75), pins(("NO", "Ring +", "Ring −"), y+24, (TEAL, RED, BLACK)),
              [("COM", y+24, BLACK)], fill="#e4edf4", outline="#829cae", icon=dial_icon)
    connect((esp, f"BTN{index:02}"), (iface, f"{pad}7"), TEAL)
    connect((iface, f"{pad}8"), (btn, "NO"), TEAL)
    tap("panel+", (btn, "Ring +"))
    tap("panel−", (btn, "Ring −"))
    curr = point(btn, "COM")
    approach = (curr[0]+29, curr[1]-9)
    if index == 1:
        origin = point(iface, "A8 · COM return")
        line([origin, (2480, origin[1]), (2480, approach[1]), approach, curr], BLACK)
    else:
        before = point(previous, "COM")
        depart = (before[0]+29, before[1]+9)
        line([before, depart, (2480, depart[1]), (2480, approach[1]), approach, curr], BLACK)
    previous = btn

band("LCD and addressable strips", "The interface board shifts LCD I²C to 5 V and buffers strip data. The lighting fuse feeds both injection points.", 2170)
for esp_pin, pad, color in (
    ("3V3", "P15 · 3V3", LOGIC_3V3), ("GND", "Q15 · GND", BLACK),
    ("SDA", "N15 · SDA low", VIOLET), ("SCL", "O15 · SCL low", VIOLET),
    ("LED DATA", "A11 · LED_IN", TEAL), ("OUT · left lamp", "K9 · Lamp L in", BLUE),
    ("OUT · right lamp", "K16 · Lamp R in", BLUE),
):
    connect((esp, esp_pin), (iface, pad), color)
tap("logic+", (iface, "M9 · 5V_LOGIC"))
tap("pixel+", (iface, "V7 · Reservoir +"))
tap("pixel−", (iface, "X7 · Reservoir −"))

lcd = "LCD1602 display"
component(lcd, (2140, 2241, 316, 102), pins(("SDA", "SCL", "VCC", "GND"), 2276,
          (VIOLET, VIOLET, GOLD, BLACK)), fill="#d7e5ec", icon=lambda x, y, w, h:
          s.box((x+108, y+32, x+w-22, y+h-11), "#426c9c", "#315c7f", 5))
for pair, color in zip((
    ("N9 · SDA high", "SDA"), ("O9 · SCL high", "SCL"), ("P9 · LCD VCC", "VCC"), ("Q9 · LCD GND", "GND"),
), (VIOLET, VIOLET, GOLD, BLACK), strict=True):
    connect((iface, pair[0]), (lcd, pair[1]), color)


def pixel_icon(x, y, w, h):
    for offset in range(78, w-58, 26):
        s.box((x+offset, y+49, x+offset+16, y+67), "#f0d98c", "#b5a269", 3)


strips = ("Perimeter · 89 pixels", "Status · 6 pixels", "Key lights · 6 pixels")
for index, name in enumerate(strips):
    left = pins(("DIN", "GND", "+5 V"), 2409, (TEAL, BLACK, GOLD))
    if index == 0:
        left += [("Far feed +5 V", 2481, GOLD), ("Far feed GND", 2499, BLACK)]
    right = [] if index == 2 else pins(("DOUT", "GND out", "+5 V out"), 2409, (TEAL, BLACK, GOLD))
    component(name, (1995+index*313, 2370, 245, 145 if index == 0 else 105), left, right,
              fill="#edf0d9", outline="#a6ac78", icon=pixel_icon)
    if index:
        for old, new, color in (("DOUT", "DIN", TEAL), ("GND out", "GND", BLACK), ("+5 V out", "+5 V", GOLD)):
            connect((strips[index-1], old), (name, new), color)
connect((iface, "X13 · Buffered data"), (strips[0], "DIN"), TEAL)
connect((iface, "X12 · Data GND"), (strips[0], "GND"), BLACK)
first_pixel_ground = (1975, point(strips[0], "GND")[1])
line([(1835, 2463), (1975, 2463), first_pixel_ground], BLACK)
rail_taps.update(((1835, 2463, BLACK), (*first_pixel_ground, BLACK)))
for rail, pin in (("pixel+", "+5 V"), ("pixel+", "Far feed +5 V"), ("pixel−", "Far feed GND")):
    tap(rail, (strips[0], pin))

band("Fixed-colour status lamps", "Each lamp has its own 5V_LOGIC feed and one proposed PCA9685 open-drain return, LED0–LED9.", 2570)
lamp_rows = [(i, 2696+i*48) for i in range(10)]
component(pca, (1268, 2598, 269, 573),
          pins(("SDA", "SCL", "VCC · 3V3", "GND"), 2640, (VIOLET, VIOLET, LOGIC_3V3, BLACK)),
          [(f"LED{index}", y+29, VIOLET) for index, y in lamp_rows],
          subtitle="P26 · verify current and open-drain mode", icon=chip_icon)
for esp_pin, port, color, gutter in (
    ("SDA", "SDA", VIOLET, 1152), ("SCL", "SCL", VIOLET, 1165),
    ("3V3", "VCC · 3V3", LOGIC_3V3, 1183), ("GND", "GND", BLACK, 1198),
):
    junction = (gutter, point(esp, esp_pin)[1])
    target = point(pca, port)
    line([junction, (gutter, target[1]), target], color)
    rail_taps.add((*junction, color))
for index, y in lamp_rows:
    lamp = f"Status lamp {index+1:02}"
    component(lamp, (2185, y, 223, 45), [("+", y+13, GOLD), ("−", y+29, VIOLET)],
              fill="#f7efe2", outline="#c8ae80")
    tap("logic+", (lamp, "+"))
    connect((pca, f"LED{index}"), (lamp, "−"), VIOLET)

band("F5305S modules and switched loads", "Match DC ± and OUT ± markings to the fitted board. Verify the trigger terminals and boot OFF behaviour.", 3200)
for side, top, pad, gutter in (("Left", 3280, "K10 · Lamp L out", 1582),
                               ("Right", 3455, "L16 · Lamp R out", 1621)):
    driver, lamp = f"{side} F5305S", f"{side} yellow lamp"
    component(driver, (2155, top, 232, 121),
              pins(("Trigger", "Trig return", "DC+", "DC−"), top+43, (BLUE, BLACK, RED, BLACK)),
              pins(("OUT+", "OUT−"), top+62, (LOAD, LOAD)), subtitle="JZK P16", icon=chip_icon)
    component(lamp, (2521, top+18, 232, 88), pins(("Load lead 1", "Load lead 2"), top+62, (LOAD, LOAD)),
              fill="#f7eac4", outline="#bb974a")
    connect((iface, pad), (driver, "Trigger"), BLUE, gutter=gutter)
    for track, pin in (("ground", "Trig return"), ("panel+", "DC+"), ("panel−", "DC−")):
        tap(track, (driver, pin))
    connect((driver, "OUT+"), (lamp, "Load lead 1"), LOAD)
    connect((driver, "OUT−"), (lamp, "Load lead 2"), LOAD)

top = 3630
driver, magnet = "Trap F5305S · proposed", "KK-P20/15 magnet"
component(driver, (2155, top, 232, 121), pins(("Trigger", "Trig return", "DC+", "DC−"), top+43, (PLAN,)*4),
          pins(("OUT+", "OUT−"), top+62, (PLAN, PLAN)), fill="#fbefda", outline="#bb9a57", icon=chip_icon)
component(magnet, (2521, top+18, 232, 88), pins(("Lead A", "Lead B"), top+62, (PLAN, PLAN)),
          fill="#fbefda", outline="#bb9a57")
suppression = "Suppression · TBD"
component(suppression, (2787, top+24, 163, 82), pins(("A", "B"), top+62, (PLAN, PLAN)),
          fill="#fbefda", outline="#bb9a57")
line([point("12 V fuse block", "Way 4 open"), (1331, 408), (1331, 526), (1665, 526),
      (1665, top+79), point(driver, "DC+")], PLAN, planned=True)
trigger_origin = point(esp, "Trap trigger · TBD")
trigger_dest = point(driver, "Trigger")
line([trigger_origin, (1222, trigger_origin[1]), (1222, 3183), (1640, 3183),
      (1640, trigger_dest[1]), trigger_dest], PLAN, planned=True)
tap("ground", (driver, "Trig return"), planned=True)
tap("ground", (driver, "DC−"), planned=True)
for label, lead, pin, branch_x, bend_y, approach_x in (
    ("OUT+", "Lead A", "A", 2480, 3613, 2762), ("OUT−", "Lead B", "B", 2497, 3627, 2774),
):
    connect((driver, label), (magnet, lead), PLAN, planned=True)
    branch = (branch_x, point(magnet, lead)[1])
    end = point(suppression, pin)
    line([branch, (branch_x, bend_y), (approach_x, bend_y), (approach_x, end[1]), end],
         PLAN, planned=True)
    planned_taps.append(branch)
s.text(1920, 3770, "Trap branch stays open until driver suitability, measured load, fuse, suppression and duty are verified.",
       15, color=PLAN)

band("Launcher and route servo · open", "Device terminals shown by function. Electrical parts, protection and control assignments are pending.", 3820)
for name, target, y, labels in (
    ("Launcher coil", "Launcher driver", 3895, ("Lead 1", "Lead 2")),
    ("Route servo", "Servo supply / control", 3970, ("Supply", "GND", "Signal")),
):
    terminals_at = pins(labels, y+31, (PLAN,)*len(labels), 15)
    component(name, (2521, y-5, 238, 70), terminals_at, fill="#fbefda", outline="#bb9a57")
    component(target, (2168, y-5, 233, 70), right=terminals_at, fill="#fbefda", outline="#bb9a57")
    for label in labels:
        connect((target, label), (name, label), PLAN, planned=True)

if __name__ == "__main__":
    render()
