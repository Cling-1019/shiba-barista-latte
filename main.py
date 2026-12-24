import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(nodes[i], nodes[i + 1] + 1):
                set_px(x, y, color)


def thick_line(x0, y0, x1, y1, r, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        circle(int(x0 + (x1 - x0) * i / steps), int(y0 + (y1 - y0) * i / steps), r, color)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


CREAM = (250, 243, 230)
WALL = (238, 220, 196)
WOOD = (146, 96, 58)
DARK = (74, 48, 32)
ORANGE = (222, 138, 62)
WHITE = (255, 252, 246)
PINK = (240, 170, 160)
TEAL = (46, 110, 108)
COFFEE = (110, 66, 38)
MILK = (252, 246, 232)


def draw():
    rect(0, 0, W, H, WALL)
    rect(0, 760, W, H, WOOD)
    rect(0, 740, W, 765, DARK)
    for x in range(60, W, 180):
        circle(x, 120, 26, (255, 214, 140))
        thick_line(x, 0, x, 94, 3, DARK)
    rect(90, 300, 330, 560, TEAL)
    rect(110, 320, 310, 540, (64, 132, 128))
    for i, y in enumerate(range(360, 520, 44)):
        rect(140, y, 280 - (i % 3) * 36, y + 12, CREAM)
    # Shiba body with apron
    ellipse(540, 700, 230, 190, ORANGE)
    polygon([(430, 560), (650, 560), (700, 880), (380, 880)], TEAL)
    rect(430, 560, 650, 600, (36, 88, 86))
    circle(540, 700, 34, (255, 214, 140))
    # ears and head
    polygon([(370, 310), (415, 105), (525, 255)], ORANGE)
    polygon([(710, 310), (665, 105), (555, 255)], ORANGE)
    polygon([(405, 275), (432, 180), (490, 255)], PINK)
    polygon([(675, 275), (648, 180), (590, 255)], PINK)
    ellipse(540, 380, 215, 195, ORANGE)
    ellipse(540, 455, 145, 105, WHITE)
    ellipse(465, 360, 26, 34, DARK)
    ellipse(615, 360, 26, 34, DARK)
    circle(473, 348, 8, WHITE)
    circle(623, 348, 8, WHITE)
    ellipse(540, 445, 34, 24, DARK)
    thick_line(540, 468, 540, 492, 5, DARK)
    thick_line(540, 492, 505, 508, 5, DARK)
    thick_line(540, 492, 575, 508, 5, DARK)
    ellipse(420, 445, 42, 26, PINK)
    ellipse(660, 445, 42, 26, PINK)
    # barista cap
    ellipse(540, 205, 150, 58, WHITE)
    rect(400, 205, 680, 238, TEAL)
    # arm holding milk pitcher, pouring
    thick_line(690, 640, 800, 560, 42, ORANGE)
    polygon([(770, 500), (870, 500), (850, 620), (790, 620)], (190, 196, 200))
    polygon([(770, 500), (730, 540), (790, 560)], (160, 168, 172))
    thick_line(760, 545, 720, 690, 7, MILK)
    # cup with latte art heart
    ellipse(700, 730, 130, 34, WHITE)
    polygon([(585, 700), (815, 700), (780, 820), (620, 820)], WHITE)
    ellipse(700, 702, 115, 30, COFFEE)
    circle(672, 696, 20, MILK)
    circle(728, 696, 20, MILK)
    polygon([(652, 700), (748, 700), (700, 742)], MILK)
    ellipse(700, 835, 150, 24, (220, 205, 180))
    # steam curls
    for x in (640, 700, 760):
        thick_line(x, 650, x - 18, 600, 6, (255, 255, 255))
        thick_line(x - 18, 600, x + 8, 555, 6, (255, 255, 255))
    # beans on counter
    for x, y in [(180, 850), (260, 890), (880, 870), (140, 920)]:
        ellipse(x, y, 34, 22, COFFEE)
        thick_line(x - 24, y, x + 24, y, 4, DARK)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
