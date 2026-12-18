#!/usr/bin/env python3
"""Deny Everything: a cat caught on the keyboard. Stdlib-only PNG painter."""
import math
import os
import struct
import zlib

S = 2                 # supersampling factor
W = H = 1024
IW = W * S
INK = (23, 32, 46)
WHITE = (255, 252, 240)

FONT = {
    "A": ("01110","10001","10001","11111","10001","10001","10001"),
    "B": ("11110","10001","10001","11110","10001","10001","11110"),
    "C": ("01110","10001","10000","10000","10000","10001","01110"),
    "D": ("11100","10010","10001","10001","10001","10010","11100"),
    "E": ("11111","10000","10000","11110","10000","10000","11111"),
    "F": ("11111","10000","10000","11110","10000","10000","10000"),
    "G": ("01110","10001","10000","10111","10001","10001","01111"),
    "H": ("10001","10001","10001","11111","10001","10001","10001"),
    "I": ("01110","00100","00100","00100","00100","00100","01110"),
    "J": ("00111","00010","00010","00010","00010","10010","01100"),
    "K": ("10001","10010","10100","11000","10100","10010","10001"),
    "L": ("10000","10000","10000","10000","10000","10000","11111"),
    "M": ("10001","11011","10101","10101","10001","10001","10001"),
    "N": ("10001","11001","10101","10011","10001","10001","10001"),
    "O": ("01110","10001","10001","10001","10001","10001","01110"),
    "P": ("11110","10001","10001","11110","10000","10000","10000"),
    "Q": ("01110","10001","10001","10001","10101","10010","01101"),
    "R": ("11110","10001","10001","11110","10100","10010","10001"),
    "S": ("01111","10000","10000","01110","00001","00001","11110"),
    "T": ("11111","00100","00100","00100","00100","00100","00100"),
    "U": ("10001","10001","10001","10001","10001","10001","01110"),
    "V": ("10001","10001","10001","10001","10001","01010","00100"),
    "W": ("10001","10001","10001","10101","10101","10101","01010"),
    "X": ("10001","01010","00100","00100","00100","01010","10001"),
    "Y": ("10001","10001","01010","00100","00100","00100","00100"),
    "Z": ("11111","00001","00010","00100","01000","10000","11111"),
    "0": ("01110","10001","10011","10101","11001","10001","01110"),
    "1": ("00100","01100","00100","00100","00100","00100","01110"),
    "2": ("01110","10001","00001","00110","01000","10000","11111"),
    "3": ("11111","00010","00100","00010","00001","10001","01110"),
    "4": ("00010","00110","01010","10010","11111","00010","00010"),
    "5": ("11111","10000","11110","00001","00001","10001","01110"),
    "6": ("00110","01000","10000","11110","10001","10001","01110"),
    "7": ("11111","00001","00010","00100","01000","01000","01000"),
    "8": ("01110","10001","10001","01110","10001","10001","01110"),
    "9": ("01110","10001","10001","01111","00001","00010","01100"),
    ";": ("00000","00110","00110","00000","00110","00110","01000"),
    ":": ("00000","00110","00110","00000","00110","00110","00000"),
    "!": ("00100","00100","00100","00100","00100","00000","00100"),
    "?": ("01110","10001","00001","00110","00100","00000","00100"),
    ".": ("00000","00000","00000","00000","00000","00110","00110"),
    "-": ("00000","00000","00000","01110","00000","00000","00000"),
    "/": ("00001","00010","00010","00100","01000","01000","10000"),
    "'": ("00100","00100","01000","00000","00000","00000","00000"),
    " ": ("00000",) * 7,
}


class Canvas:
    def __init__(self):
        self.px = bytearray(IW * IW * 3)

    def _span(self, y, x0, x1, col):
        y = int(y); x0 = max(0, int(x0)); x1 = min(IW - 1, int(x1))
        if y < 0 or y >= IW or x1 < x0:
            return
        i = (y * IW + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, col):
        for yy in range(int(y * S), int((y + h) * S)):
            self._span(yy, x * S, (x + w) * S - 1, col)

    def rrect(self, x, y, w, h, r, col):
        self.rect(x + r, y, w - 2 * r, h, col)
        self.rect(x, y + r, w, h - 2 * r, col)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.ellipse(cx, cy, r, r, col)

    def ellipse(self, cx, cy, rx, ry, col):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            dy = (yy / S - cy) / ry
            if abs(dy) >= 1:
                continue
            dx = rx * math.sqrt(1 - dy * dy)
            self._span(yy, (cx - dx) * S, (cx + dx) * S, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(yy, xs[i] * S, xs[i + 1] * S, col)

    def line(self, x1, y1, x2, y2, w, col):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)

    def arc(self, cx, cy, rx, ry, a0, a1, w, col):
        steps = 40
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, col)
            prev = p

    def text(self, s, cx, y, scale, col, align="c"):
        tw = len(s) * 6 * scale - scale
        x = cx - tw / 2 if align == "c" else cx
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                for c in range(5):
                    if glyph[row][c] == "1":
                        self.rect(x + c * scale, y + row * scale,
                                  scale + 0.6, scale + 0.6, col)
            x += 6 * scale
        return tw


def outlined_ellipse(c, cx, cy, rx, ry, fill, ow=9):
    c.ellipse(cx, cy, rx + ow, ry + ow, INK)
    c.ellipse(cx, cy, rx, ry, fill)


def outlined_rrect(c, x, y, w, h, r, fill, ow=8):
    c.rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, INK)
    c.rrect(x, y, w, h, r, fill)


def draw_paw(c, cx, cy, scale, fur, beans=True):
    """One huge foreground paw, toes up, pink pads showing."""
    for dx, dy, r in ((-0.78, -0.52, 0.34), (-0.27, -0.78, 0.38),
                      (0.27, -0.78, 0.38), (0.78, -0.52, 0.34)):
        outlined_ellipse(c, cx + dx * 105 * scale, cy + dy * 95 * scale,
                         r * 105 * scale, r * 118 * scale, fur, 7 * scale)
    outlined_ellipse(c, cx, cy, 118 * scale, 92 * scale, fur, 8 * scale)
    if beans:
        for dx, dy in ((-0.78, -0.52), (-0.27, -0.78), (0.27, -0.78), (0.78, -0.52)):
            c.ellipse(cx + dx * 105 * scale, cy + dy * 95 * scale,
                      17 * scale, 22 * scale, (244, 130, 150))
        c.ellipse(cx, cy + 18 * scale, 46 * scale, 34 * scale, (244, 130, 150))
        c.ellipse(cx - 42 * scale, cy - 8 * scale, 20 * scale, 26 * scale, (244, 130, 150))
        c.ellipse(cx + 42 * scale, cy - 8 * scale, 20 * scale, 26 * scale, (244, 130, 150))


def draw_paw_press(c, cx, cy, scale, fur, dark):
    """Paw seen from above, squashing keys down: toes at the front edge,
    pads hidden against the keys, toe grooves and pressure creases."""
    # wrist coming in from behind / above
    c.line(cx - 30 * scale, cy - 150 * scale, cx, cy - 40 * scale,
           118 * scale, INK)
    c.line(cx - 30 * scale, cy - 150 * scale, cx, cy - 40 * scale,
           96 * scale, fur)
    # toe bumps along the front (bottom) edge
    for dx in (-0.82, -0.28, 0.28, 0.82):
        outlined_ellipse(c, cx + dx * 104 * scale, cy + 58 * scale,
                         40 * scale, 48 * scale, fur, 7 * scale)
    # main pad of the paw
    outlined_ellipse(c, cx, cy, 126 * scale, 96 * scale, fur, 8 * scale)
    # toe grooves
    for dx in (-0.55, 0.0, 0.55):
        c.line(cx + dx * 104 * scale, cy + 34 * scale,
               cx + dx * 112 * scale, cy + 96 * scale, 9 * scale, INK)
    # fur stripes on the wrist
    for dy in (-118, -88):
        c.line(cx - 58 * scale, cy + dy * scale,
               cx + 34 * scale, cy + (dy + 14) * scale, 17 * scale, dark)
    # little claws just peeking out, caught mid-press
    for dx in (-0.82, -0.28, 0.28, 0.82):
        tx = cx + dx * 104 * scale
        c.poly([(tx - 11 * scale, cy + 100 * scale),
                (tx + 11 * scale, cy + 100 * scale),
                (tx, cy + 128 * scale)], WHITE)


def draw_keyboard(c, accent, accent_label, accent_side):
    # desk + keyboard slab in chunky perspective, a full third of frame
    c.poly([(0, 1024), (0, 806), (1024, 806), (1024, 1024)], (58, 44, 66))
    c.poly([(16, 1024), (76, 738), (948, 738), (1008, 1024)], INK)
    c.poly([(36, 1012), (92, 754), (932, 754), (988, 1012)], (44, 56, 84))
    rows = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,./"]
    for ri, row in enumerate(rows):
        y = 768 + ri * 74
        inset = 112 - ri * 18
        kw = (1024 - 2 * inset) / 10
        for ki, ch in enumerate(row):
            x = inset + ki * kw
            c.rrect(x + 4, y, kw - 8, 60, 10, (226, 232, 245))
            c.rrect(x + 4, y + 46, kw - 8, 14, 7, (168, 178, 205))
            if ch in FONT:
                c.text(ch, x + kw / 2, y + 14, 4, (44, 56, 84))
    # the one guilty oversized accent key; label sits clear of the paw
    if accent_side == "r":
        ax, label_cx = 556, 640
    else:
        ax, label_cx = 64, 196
    outlined_rrect(c, ax, 916, 404, 92, 16, accent, 7)
    c.text(accent_label, label_cx, 942, 6, WHITE)


def draw_cat(c, fur, dark, cream, mood, tilt=0):
    cx = 512 + tilt
    # flattened, caught-in-the-act ears (tips splayed sideways)
    for sgn in (-1, 1):
        ear = [(cx + sgn * 150, 300), (cx + sgn * 400, 268),
               (cx + sgn * 345, 452), (cx + sgn * 190, 425)]
        c.poly([(x + (10 if x > cx else -10), y - 6) for x, y in ear], INK)
        c.poly(ear, fur)
        inner = [(cx + sgn * 210, 330), (cx + sgn * 345, 305),
                 (cx + sgn * 308, 408), (cx + sgn * 222, 398)]
        c.poly(inner, (244, 150, 160))
    # body blob; the keyboard is drawn over its lower half later
    outlined_ellipse(c, cx, 792, 318, 205, fur, 9)
    c.ellipse(cx, 815, 195, 148, cream)
    # the enormous denying head, high enough to bare the whole keyboard
    outlined_ellipse(c, cx, 494, 342, 256, fur, 10)
    # forehead stripes
    for dx, ln in ((-130, 70), (-45, 92), (45, 92), (130, 70)):
        c.line(cx + dx, 238, cx + dx * 0.82, 238 + ln, 26, dark)
    for sgn in (-1, 1):  # cheek stripes
        c.line(cx + sgn * 315, 508, cx + sgn * 248, 528, 22, dark)
        c.line(cx + sgn * 302, 588, cx + sgn * 240, 593, 22, dark)
    # muzzle
    c.ellipse(cx, 638, 185, 112, cream)
    # huge innocent eyes, pupils slid sideways toward the viewer
    look = {"deny": -34, "whistle": 38, "surrender": 0}[mood]
    for sgn in (-1, 1):
        ex = cx + sgn * 138
        outlined_ellipse(c, ex, 468, 82, 100, WHITE, 8)
        c.ellipse(ex + look, 472, 40, 58, (32, 90, 70))
        c.ellipse(ex + look, 476, 23, 42, INK)
        c.circle(ex + look - 13, 444, 14, WHITE)
        c.circle(ex + look + 15, 502, 7, WHITE)
        # raised guilty brows, high and helpless
        c.arc(ex, 362, 80, 44, 195, 345, 16, INK)
    # blush of shame
    for sgn in (-1, 1):
        c.ellipse(cx + sgn * 262, 606, 46, 26, (248, 160, 140))
    # nose + mouth per mood
    c.poly([(cx - 34, 594), (cx + 34, 594), (cx, 632)], INK)
    c.poly([(cx - 26, 598), (cx + 26, 598), (cx, 626)], (238, 96, 120))
    if mood == "deny":          # tiny shocked "who, me?" O
        outlined_ellipse(c, cx, 682, 30, 38, (120, 40, 55), 7)
        c.ellipse(cx, 698, 17, 15, (240, 130, 150))
    elif mood == "whistle":     # lips pursed, totally innocent
        outlined_ellipse(c, cx + 44, 678, 24, 18, (120, 40, 55), 7)
        c.arc(cx - 30, 656, 55, 34, 20, 150, 11, INK)
    else:                       # wavy caught-out grimace
        pts = [(cx - 78 + i * 26, 680 + (14 if i % 2 else -10)) for i in range(7)]
        for a, b in zip(pts, pts[1:]):
            c.line(a[0], a[1], b[0], b[1], 13, INK)
    # whiskers
    for sgn in (-1, 1):
        for dy, ang in ((-26, -34), (4, 0), (34, 34)):
            c.line(cx + sgn * 120, 626 + dy * 0.4,
                   cx + sgn * 400, 626 + ang, 8, WHITE)


def draw_monitor(c, screen, glow, banner, banner_col, lines):
    outlined_rrect(c, 78, 42, 868, 408, 34, (30, 38, 58), 9)
    c.rrect(104, 68, 816, 356, 22, screen)
    c.rect(104, 68, 816, 52, glow)
    for i, col in enumerate(((240, 90, 90), (250, 200, 80), (90, 220, 140))):
        c.circle(148 + i * 46, 94, 15, col)
    c.text(banner, 560, 76, 6, WHITE)
    y = 132
    for text, scale, col in lines:
        c.text(text, 512, y, scale, col)
        y += 7 * scale + 10
    # blinking cursor block after the gibberish
    c.rect(858, y - 8, 34, 54, (120, 255, 190))


def variant_a(c):
    """EMAIL SENT: paw crushing the red SEND key, orange cat, teal room."""
    for i in range(32):
        t = i / 31
        c.rect(0, i * 32, 1024, 33,
               (int(16 + 26 * t), int(62 + 30 * t), int(84 + 26 * t)))
    c.circle(512, 520, 470, (34, 110, 118))
    draw_monitor(c, (18, 44, 66), (214, 48, 64), "EMAIL SENT!",
                 (214, 48, 64),
                 [("ASDFGHJKL;;;;", 8, (140, 255, 205)),
                  ("QWERTYUIOP!!", 7, (255, 224, 130))])
    fur, dark, cream = (245, 146, 52), (196, 96, 30), (255, 238, 205)
    draw_cat(c, fur, dark, cream, "deny")
    draw_keyboard(c, (214, 48, 64), "SEND", "r")
    # a keycap popped clean off by the typing, mid-flight
    for dy in (618, 648, 678):
        c.line(94, dy, 40, dy, 9, WHITE)
    outlined_rrect(c, 104, 596, 92, 92, 14, WHITE, 7)
    c.text("A", 150, 618, 7, (214, 48, 64))
    # flying envelope gag, clear of the head, speed lines behind it
    for dy in (492, 528, 564):
        c.line(826, dy, 762, dy, 9, WHITE)
    outlined_rrect(c, 838, 462, 158, 106, 12, WHITE, 7)
    c.line(850, 476, 917, 528, 9, (214, 48, 64))
    c.line(984, 476, 917, 528, 9, (214, 48, 64))
    draw_paw_press(c, 252, 884, 0.88, fur, dark)   # left paw on the keys
    draw_paw_press(c, 858, 892, 1.13, fur, dark)   # huge paw crushing SEND


def variant_b(c):
    """Whistling innocent: grey cat looks away, tail presses ENTER."""
    for i in range(32):
        t = i / 31
        c.rect(0, i * 32, 1024, 33,
               (int(52 + 30 * t), int(36 + 18 * t), int(96 + 20 * t)))
    c.circle(512, 520, 470, (92, 66, 150))
    draw_monitor(c, (26, 30, 74), (86, 60, 170), "NEW MESSAGE",
                 (86, 60, 170),
                 [("HJKL;;;;ASDF", 9, (170, 230, 255)),
                  ("ZXCVBNM????", 8, (255, 190, 230))])
    fur, dark, cream = (150, 162, 190), (96, 108, 140), (238, 242, 252)
    draw_cat(c, fur, dark, cream, "whistle")
    draw_keyboard(c, (40, 190, 110), "ENTER", "r")
    # musical notes: the whistling alibi
    for nx, ny, s in ((828, 470, 1.0), (912, 396, 0.8), (770, 386, 0.66)):
        c.ellipse(nx, ny, 26 * s, 19 * s, (255, 214, 90))
        c.line(nx + 24 * s, ny - 4, nx + 24 * s, ny - 86 * s, 11 * s, (255, 214, 90))
        c.poly([(nx + 24 * s, ny - 86 * s), (nx + 66 * s, ny - 66 * s),
                (nx + 24 * s, ny - 44 * s)], (255, 214, 90))
    # striped tail snaking in from the left to press ENTER by itself
    tail = [(90, 700), (210, 800), (420, 872), (640, 906), (792, 926)]
    for a, b in zip(tail, tail[1:]):
        c.line(a[0], a[1], b[0], b[1], 74, INK)
    for a, b in zip(tail, tail[1:]):
        c.line(a[0], a[1], b[0], b[1], 56, fur)
    for tx, ty in ((250, 820), (470, 882), (660, 910)):
        c.line(tx, ty - 26, tx + 18, ty + 26, 20, dark)
    draw_paw_press(c, 300, 890, 0.9, fur, dark)
    outlined_ellipse(c, 852, 940, 62, 44, fur, 8)   # tail tip on ENTER


def variant_c(c):
    """Paws up surrender: cream cat, one paw raised, other on DELETE."""
    for i in range(32):
        t = i / 31
        c.rect(0, i * 32, 1024, 33,
               (int(20 + 22 * t), int(84 + 26 * t), int(58 + 18 * t)))
    c.circle(512, 520, 470, (44, 140, 96))
    draw_monitor(c, (14, 52, 44), (230, 140, 30), "DELETING...",
                 (230, 140, 30),
                 [("ASDFASDF;;;;", 9, (190, 255, 170)),
                  ("OOPS OOPS!!", 8, (255, 220, 140))])
    fur, dark, cream = (250, 224, 178), (214, 168, 104), (255, 248, 232)
    draw_cat(c, fur, dark, cream, "surrender", tilt=36)
    draw_keyboard(c, (214, 48, 64), "DELETE", "l")
    # raised surrender paw beside the head, pads to camera
    c.line(238, 760, 196, 560, 96, INK)
    c.line(238, 760, 196, 560, 76, fur)
    draw_paw(c, 190, 478, 1.02, fur)
    draw_paw_press(c, 800, 902, 1.12, fur, dark)  # other paw still on keys
    # sweat drops of guilt
    for dx, dy in ((-330, 330), (352, 300), (318, 420)):
        cx, cy = 512 + dx, dy
        c.poly([(cx, cy - 44), (cx - 24, cy + 18), (cx + 24, cy + 18)], (140, 220, 255))
        c.circle(cx, cy + 16, 24, (140, 220, 255))


VARIANTS = {"A": variant_a, "B": variant_b, "C": variant_c}
CHOSEN = "A"


def render(variant):
    c = Canvas()
    VARIANTS[variant](c)
    # box downscale 2x for anti-aliasing
    out = bytearray(W * H * 3)
    src = c.px
    for y in range(H):
        r0 = (2 * y) * IW * 3
        r1 = r0 + IW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            out[o] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[o + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2
            out[o + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2
            o += 3
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    variant = os.environ.get("CAT_VARIANT", CHOSEN).upper()
    if variant not in VARIANTS:
        variant = CHOSEN
    rgb = render(variant)
    if os.path.isdir("/output"):
        write_png("/output/entry.png", rgb)
    else:
        write_png(os.path.join(os.getcwd(), "entry.png"), rgb)


if __name__ == "__main__":
    main()
