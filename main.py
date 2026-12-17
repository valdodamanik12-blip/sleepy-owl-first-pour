"""Sleepy owl barista pouring a crooked latte heart.

Pure-stdlib flat illustration rendered to a 1024x1024 PNG.
The scene is built from scanline-filled shapes: a dawn cafe, a ruffled
owl in an apron (one eye half shut), a tilted milk pitcher, and a big
foreground mug whose latte heart leans hilariously to one side.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y + 1, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def curve(p0, p1, p2, w, c):
    prev = p0
    for i in range(1, 61):
        t = i / 60
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        line(prev[0], prev[1], x, y, w, c)
        prev = (x, y)


def heart(cx, cy, s, c, lean=0.0, squash=1.0):
    """Parametric heart; lean shears it sideways so the tip drifts."""
    pts = []
    for i in range(90):
        t = i / 90 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + (x / 16 + lean * (-y / 16)) * s,
                    cy - y / 16 * s * squash))
    poly(pts, c)


def gradient(top, bottom, y1=H):
    for y in range(y1):
        t = y / max(1, y1 - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        rect(0, y, W, y + 1, c)


# palette
CREAM = (252, 238, 214); WALL = (247, 220, 180); WOOD = (146, 92, 58)
WOOD_D = (112, 66, 40); TEAL = (43, 122, 120); TEAL_D = (30, 92, 94)
BROWN = (140, 94, 60); BROWN_D = (104, 66, 40); BELLY = (250, 231, 199)
CORAL = (232, 106, 82); CORAL_D = (196, 76, 58); COFFEE = (94, 52, 32)
MILK = (255, 250, 238); STEEL = (176, 188, 196); STEEL_D = (128, 142, 152)
INK = (58, 40, 30); AMBER = (240, 166, 52); PINK = (244, 160, 140)


def cafe():
    gradient((253, 233, 196), (244, 205, 158))
    # arched dawn window, right
    rect(690, 90, 960, 470, (255, 214, 150))
    ellipse(825, 95, 135, 70, (255, 214, 150))
    circle(880, 190, 52, (255, 190, 92))
    circle(880, 190, 72, (255, 205, 120))
    circle(880, 190, 52, (255, 190, 92))
    ellipse(770, 250, 80, 26, (255, 240, 214))
    ellipse(900, 320, 90, 30, (255, 240, 214))
    rect(690, 90, 706, 470, WOOD_D); rect(944, 90, 960, 470, WOOD_D)
    rect(817, 60, 833, 470, WOOD_D); rect(690, 268, 960, 284, WOOD_D)
    rect(678, 462, 972, 486, WOOD)
    # shelf with cups, left
    rect(56, 300, 330, 322, WOOD)
    for i, col in enumerate([CORAL, TEAL, AMBER]):
        x = 84 + i * 86
        poly([(x, 252), (x + 54, 252), (x + 46, 300), (x + 8, 300)], col)
        ellipse(x + 27, 252, 27, 8, CREAM)
    # bunting
    curve((30, 60), (300, 150), (560, 55), 5, WOOD_D)
    cols = [CORAL, TEAL, AMBER, PINK, TEAL, CORAL]
    for i, col in enumerate(cols):
        x = 70 + i * 82
        y = 78 + int(38 * math.sin(i / 5 * math.pi))
        poly([(x, y), (x + 52, y - 6), (x + 26, y + 52)], col)
    # hanging lamp
    line(470, 0, 470, 96, 6, INK)
    poly([(408, 160), (532, 160), (492, 96), (448, 96)], TEAL_D)
    circle(470, 172, 20, (255, 214, 120))
    # counter
    rect(0, 790, W, H, WOOD)
    rect(0, 790, W, 822, (170, 112, 72))
    for y in (880, 950):
        rect(0, y, W, y + 6, WOOD_D)


def owl():
    cx, cy = 392, 520
    # tail + feet behind counter line
    poly([(300, 720), (250, 820), (360, 800)], BROWN_D)
    # body
    ellipse(cx, cy + 90, 185, 235, BROWN)
    ellipse(cx, cy + 150, 128, 165, BELLY)
    # belly scallops
    for r in range(3):
        for i in range(3):
            ellipse(cx - 62 + i * 62, cy + 105 + r * 58, 26, 15, (240, 214, 170))
    # ruffled ear tufts
    poly([(252, 330), (218, 210), (292, 268), (278, 196), (348, 282)], BROWN_D)
    poly([(532, 330), (566, 210), (492, 268), (506, 196), (436, 282)], BROWN_D)
    # head
    ellipse(cx, cy - 120, 178, 160, BROWN)
    # stray ruffled feathers on top
    for dx, dy in [(-40, -278), (0, -292), (42, -276)]:
        curve((cx + dx, cy + dy + 30), (cx + dx + 18, cy + dy), (cx + dx + 44, cy + dy + 16), 11, BROWN_D)
    # face mask (two overlapping discs -> heart-ish owl face)
    circle(cx - 72, cy - 128, 86, BELLY)
    circle(cx + 72, cy - 128, 86, BELLY)
    poly([(cx - 130, cy - 90), (cx + 130, cy - 90), (cx, cy + 28)], BELLY)
    # left eye: wide open, amber
    circle(cx - 72, cy - 132, 46, (255, 255, 255))
    circle(cx - 72, cy - 132, 34, AMBER)
    circle(cx - 72, cy - 132, 18, INK)
    circle(cx - 84, cy - 146, 8, (255, 255, 255))
    # right eye: half shut, heavy lid sliding down
    circle(cx + 72, cy - 132, 46, (255, 255, 255))
    circle(cx + 72, cy - 128, 32, AMBER)
    circle(cx + 72, cy - 126, 16, INK)
    ellipse(cx + 72, cy - 162, 50, 34, BROWN)          # drooping lid
    curve((cx + 26, cy - 140), (cx + 72, cy - 124), (cx + 118, cy - 142), 9, BROWN_D)
    circle(cx + 62, cy - 138, 6, (255, 255, 255))
    # sleepy brow over open eye, blush, beak
    curve((cx - 116, cy - 196), (cx - 72, cy - 210), (cx - 30, cy - 198), 10, BROWN_D)
    ellipse(cx - 132, cy - 62, 30, 17, PINK)
    ellipse(cx + 132, cy - 62, 30, 17, PINK)
    poly([(cx - 24, cy - 84), (cx + 24, cy - 84), (cx, cy - 48)], (238, 140, 52))
    # apron
    poly([(cx - 118, cy + 44), (cx + 118, cy + 44), (cx + 148, cy + 332),
          (cx - 148, cy + 332)], TEAL)
    rect(cx - 118, cy + 44, cx + 118, cy + 66, TEAL_D)
    line(cx - 104, cy + 48, cx - 66, cy - 30, 16, TEAL_D)
    line(cx + 104, cy + 48, cx + 66, cy - 30, 16, TEAL_D)
    # apron pocket with a tiny heart
    rect(cx - 52, cy + 196, cx + 52, cy + 272, TEAL_D)
    heart(cx, cy + 232, 26, PINK)
    # left wing resting, right wing reaching to pitcher
    ellipse(cx - 168, cy + 128, 56, 132, BROWN_D)
    ellipse(cx - 150, cy + 110, 40, 104, BROWN)
    curve((cx + 150, cy + 70), (cx + 250, cy + 60), (cx + 292, cy + 18), 74, BROWN_D)
    # sleepy Zzz drifting up-left
    for (zx, zy, s) in [(196, 210, 26), (150, 150, 36), (96, 78, 48)]:
        line(zx, zy, zx + s, zy, 9, TEAL_D)
        line(zx + s, zy, zx, zy + s, 9, TEAL_D)
        line(zx, zy + s, zx + s, zy + s, 9, TEAL_D)


def mug_and_pour():
    # saucer + big foreground mug
    ellipse(742, 918, 238, 42, (238, 214, 186))
    ellipse(742, 906, 238, 42, CREAM)
    poly([(560, 640), (924, 640), (892, 900), (592, 900)], CORAL)
    ellipse(742, 900, 150, 26, CORAL_D)
    # handle
    curve((918, 690), (1010, 720), (902, 838), 34, CORAL_D)
    curve((918, 690), (1010, 720), (902, 838), 20, CORAL)
    # coffee surface
    ellipse(742, 642, 182, 52, COFFEE)
    ellipse(742, 638, 168, 45, (116, 68, 40))
    # THE crooked heart: big left lobe, small right lobe, tip leaning hard
    heart(730, 630, 98, MILK, lean=0.42, squash=0.46)
    circle(648, 618, 13, MILK)       # extra blob where the pour landed
    circle(838, 660, 11, MILK)       # stray drip
    circle(812, 690, 7, MILK)
    # steam curls behind the pitcher
    for x0 in (618, 866):
        curve((x0, 566), (x0 - 30, 506), (x0 + 4, 456), 8, (250, 236, 210))
    # tilted steel pitcher above-left of the mug, spout down
    poly([(612, 430), (726, 392), (752, 512), (648, 552)], STEEL)
    ellipse(670, 412, 62, 20, STEEL_D)
    ellipse(670, 410, 50, 15, MILK)
    poly([(726, 392), (782, 430), (736, 452)], STEEL_D)   # spout
    curve((620, 446), (566, 470), (632, 528), 18, STEEL_D)  # handle
    ellipse(690, 478, 34, 52, (196, 208, 216))            # shine
    # milk stream arcing from spout into the mug
    curve((764, 438), (782, 540), (742, 618), 13, MILK)
    curve((764, 438), (782, 540), (742, 618), 6, (255, 255, 255))
    for (x, y, r) in [(712, 606, 7), (776, 600, 6), (742, 588, 5)]:
        circle(x, y, r, MILK)
    # feather tips gripping the pitcher base
    for dx in (-26, 0, 26):
        ellipse(668 + dx, 548, 17, 26, BROWN_D)
    # scattered coffee beans on the counter
    for (x, y) in [(150, 920), (210, 958), (920, 962), (90, 872)]:
        ellipse(x, y, 24, 16, COFFEE)
        curve((x - 18, y), (x, y - 8), (x + 18, y), 5, (70, 38, 22))


def save(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    cafe()
    owl()
    mug_and_pour()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
