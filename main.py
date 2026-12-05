#!/usr/bin/env python3
"""Draw a deterministic editorial image for 5 December 2026.

Pure standard library only. The program writes one PNG to
$MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png in the grader.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

INK = (16, 24, 40)
PAPER = (246, 239, 222)
CREAM = (255, 250, 235)
RED = (214, 48, 49)
GOLD = (244, 180, 65)
TEAL = (21, 145, 155)
SKY = (76, 170, 220)
DEEP = (10, 25, 47)
GREEN = (72, 160, 96)
VIOLET = (109, 88, 180)
WHITE = (255, 255, 255)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "01010", "00100", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
}


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def blend(self, x, y, color, alpha):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            for k in range(3):
                self.px[i + k] = int(self.px[i + k] * (1 - alpha) + color[k] * alpha)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(color)

    def vgrad(self, x0, y0, x1, y1, top, bottom):
        span = max(1, y1 - y0 - 1)
        for y in range(y0, y1):
            t = (y - y0) / span
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.rect(x0, y, x1, y + 1, c)

    def circle(self, cx, cy, r, color):
        rr = r * r
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            for x in range(cx - r, cx + r + 1):
                dx = x - cx
                if dx * dx + dy * dy <= rr:
                    self.set(x, y, color)

    def ring(self, cx, cy, r, width, color):
        outer = r * r
        inner = max(0, r - width) ** 2
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            for x in range(cx - r, cx + r + 1):
                d = (x - cx) ** 2 + dy * dy
                if inner <= d <= outer:
                    self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        half = width // 2
        for s in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * s / steps))
            y = int(round(y0 + (y1 - y0) * s / steps))
            for yy in range(y - half, y + half + 1):
                for xx in range(x - half, x + half + 1):
                    self.set(xx, yy, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i, (x0, y0) in enumerate(pts):
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1] + 1, y + 1, color)

    def text(self, x, y, s, color, scale=2, spacing=1):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  cx + (gx + 1) * scale, y + (gy + 1) * scale, color)
            cx += (5 + spacing) * scale
        return cx

    def text_w(self, s, scale=2, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def center_text(self, cx, y, s, color, scale=2, spacing=1):
        self.text(cx - self.text_w(s, scale, spacing) // 2, y, s, color, scale, spacing)


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_png(path, canvas):
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(canvas.px[y * row:(y + 1) * row])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def panel(c, x, y, w, h, title, line, color):
    c.rect(x + 8, y + 10, x + w + 8, y + h + 10, (5, 12, 24))
    c.rect(x, y, x + w, y + h, CREAM)
    c.rect(x, y, x + w, y + 12, color)
    c.center_text(x + w // 2, y + h - 58, title, INK, 3, 1)
    c.center_text(x + w // 2, y + h - 30, line, (70, 76, 88), 2, 1)


def draw():
    c = Canvas()
    c.vgrad(0, 0, W, H, (13, 35, 68), (5, 12, 28))
    # faint latitude grid and deterministic stars
    for gy in range(170, 640, 46):
        c.line(40, gy, 984, gy, (35, 72, 110), 1)
    for gx in range(80, 980, 72):
        c.line(gx, 160, gx, 640, (28, 62, 98), 1)
    for i in range(90):
        x = (i * 137 + 41) % W
        y = 165 + ((i * 89 + 17) % 460)
        c.rect(x, y, x + 3, y + 3, (150, 190, 220))

    # masthead
    c.rect(0, 0, W, 154, PAPER)
    c.rect(0, 146, W, 158, RED)
    c.center_text(512, 24, "THE WORLD", INK, 8, 2)
    c.center_text(512, 92, "SATURDAY 5 DECEMBER 2026", RED, 3, 1)
    c.text(34, 34, "ONE DAY", INK, 2, 1)
    c.text(34, 58, "ONE IMAGE", INK, 2, 1)
    c.text(W - 34 - c.text_w("WORLD NEWS", 2, 1), 34, "WORLD NEWS", INK, 2, 1)
    c.text(W - 34 - c.text_w("IN ONE FRAME", 2, 1), 58, "IN ONE FRAME", INK, 2, 1)

    # central globe with sunrise arc and orbit
    cx, cy, r = 512, 405, 205
    c.ring(cx, cy, 238, 5, GOLD)
    c.ring(cx, cy, 258, 2, (120, 170, 210))
    c.circle(cx, cy, r, (35, 118, 160))
    c.ellipse(cx - 55, cy - 45, 150, 120, (55, 150, 185))
    continents = [
        [(390, 300), (455, 265), (505, 292), (480, 345), (420, 355), (388, 330)],
        [(500, 360), (565, 335), (610, 375), (580, 440), (520, 455), (495, 405)],
        [(615, 300), (675, 285), (705, 330), (665, 370), (620, 350)],
        [(430, 455), (500, 440), (535, 495), (480, 545), (430, 510)],
        [(590, 470), (650, 455), (675, 500), (625, 530), (590, 505)],
    ]
    for pts in continents:
        c.poly(pts, (240, 198, 92))
    for pts in continents:
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            c.line(p[0], p[1], q[0], q[1], (255, 232, 160), 2)
    c.ring(cx, cy, r, 4, CREAM)
    for a in range(-70, 71, 14):
        rad = math.radians(a)
        x0 = int(cx + math.cos(rad) * r)
        y0 = int(cy + math.sin(rad) * r)
        x1 = int(cx + math.cos(rad) * (r + 42))
        y1 = int(cy + math.sin(rad) * (r + 42))
        c.line(x0, y0, x1, y1, GOLD, 3)
    c.circle(748, 252, 26, GOLD)
    c.ring(748, 252, 38, 3, GOLD)
    c.rect(306, 646, 718, 678, (7, 20, 40))
    c.center_text(cx, 652, "A PLANET IN MOTION", CREAM, 3, 1)

    # six story panels
    px = [36, 362, 688]
    py = [686, 836]
    pw, ph = 300, 132
    panel(c, px[0], py[0], pw, ph, "WEATHER", "STORMS AND SUN", SKY)
    c.circle(px[0] + 82, py[0] + 38, 19, GOLD)
    c.ellipse(px[0] + 150, py[0] + 40, 48, 18, WHITE)
    c.ellipse(px[0] + 188, py[0] + 32, 38, 15, WHITE)
    for i in range(5):
        c.line(px[0] + 122 + i * 20, py[0] + 56, px[0] + 114 + i * 20, py[0] + 70, SKY, 3)

    panel(c, px[1], py[0], pw, ph, "MARKETS", "SIGNALS MOVE", GREEN)
    pts = [(px[1] + 45, py[0] + 62), (px[1] + 95, py[0] + 46), (px[1] + 140, py[0] + 56),
           (px[1] + 190, py[0] + 28), (px[1] + 250, py[0] + 40)]
    for i in range(len(pts) - 1):
        c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], GREEN, 5)
    for p in pts:
        c.circle(p[0], p[1], 6, RED)
    c.line(px[1] + 40, py[0] + 72, px[1] + 260, py[0] + 72, INK, 2)

    panel(c, px[2], py[0], pw, ph, "TECHNOLOGY", "AI AT WORK", VIOLET)
    bx, by = px[2] + 110, py[0] + 24
    c.rect(bx, by, bx + 80, by + 44, VIOLET)
    c.rect(bx + 20, by + 13, bx + 60, by + 31, CREAM)
    for i in range(4):
        c.line(bx + 10 + i * 20, by - 9, bx + 10 + i * 20, by, VIOLET, 4)
        c.line(bx - 12, by + 7 + i * 11, bx, by + 7 + i * 11, VIOLET, 4)
        c.line(bx + 80, by + 7 + i * 11, bx + 92, by + 7 + i * 11, VIOLET, 4)

    panel(c, px[0], py[1], pw, ph, "CITIES", "STREETS WAKE", RED)
    heights = [42, 58, 34, 50, 38]
    for i, hh in enumerate(heights):
        x = px[0] + 42 + i * 48
        c.rect(x, py[1] + 72 - hh, x + 34, py[1] + 72, INK)
        for wy in range(py[1] + 78 - hh, py[1] + 64, 12):
            for wx in range(x + 7, x + 28, 12):
                c.rect(wx, wy, wx + 5, wy + 5, GOLD)

    panel(c, px[1], py[1], pw, ph, "SPORT", "GAMES DECIDE", GOLD)
    c.circle(px[1] + 105, py[1] + 44, 25, WHITE)
    c.ring(px[1] + 105, py[1] + 44, 25, 3, INK)
    c.poly([(px[1] + 105, py[1] + 32), (px[1] + 116, py[1] + 41), (px[1] + 111, py[1] + 54),
            (px[1] + 99, py[1] + 54), (px[1] + 94, py[1] + 41)], INK)
    c.rect(px[1] + 194, py[1] + 60, px[1] + 226, py[1] + 72, INK)
    c.circle(px[1] + 210, py[1] + 36, 10, INK)
    c.poly([(px[1] + 201, py[1] + 45), (px[1] + 219, py[1] + 45), (px[1] + 224, py[1] + 61),
            (px[1] + 196, py[1] + 61)], INK)

    panel(c, px[2], py[1], pw, ph, "PEOPLE", "VOICES RISE", TEAL)
    for i in range(4):
        x = px[2] + 70 + i * 52
        c.circle(x, py[1] + 34, 11, TEAL)
        c.line(x, py[1] + 46, x, py[1] + 72, TEAL, 6)
        c.line(x, py[1] + 52, x - 15, py[1] + 36, TEAL, 5)
        c.line(x, py[1] + 52, x + 15, py[1] + 36, TEAL, 5)

    # ticker
    c.rect(0, 984, W, H, RED)
    c.center_text(512, 997, "CLIMATE - MARKETS - TECHNOLOGY - CITIES - SPORT - PEOPLE", WHITE, 2, 1)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), draw())


if __name__ == "__main__":
    main()
