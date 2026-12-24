"""Writes every logo file from one description of the shapes: vector files, pictures and icons.

    python brand/build.py            write everything below brand/
    python brand/build.py --check    fail if a file differs from what this would write

Only the standard library. The letters are outlines of Hanken Grotesk (OFL-1.1), kept in letters.json.
"""
from __future__ import annotations

import json
import math
import re
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
RED, INK, PAPER = "#e2452b", "#1d1a18", "#f6f1e7"
# Text beside the name, on light and on dark ground.
QUIET = {"light": "#6b625a", "dark": "#a79c90"}

# Every mark is the same red block, and below it what this product does. In units of a square with 240 on each side.
BLOCK = [("M", 62, 16), ("L", 178, 16), ("L", 178, 132), ("L", 62, 132), ("Z",)]


def polygon(*points: tuple[float, float]) -> list:
    return [("M", *points[0]), *(("L", *p) for p in points[1:]), ("Z",)]


def circle(x: float, y: float, r: float) -> list:
    k = r * 0.552285
    return [
        ("M", x - r, y),
        ("C", x - r, y - k, x - k, y - r, x, y - r),
        ("C", x + k, y - r, x + r, y - k, x + r, y),
        ("C", x + r, y + k, x + k, y + r, x, y + r),
        ("C", x - k, y + r, x - r, y + k, x - r, y),
        ("Z",),
    ]


# What the block stands on, and what is red besides the block.
MARKS = {
    # It walks. Together with the block this is an R.
    "project": (polygon((62, 144), (106, 144), (106, 224), (62, 224)) + polygon((120, 144), (169, 144), (213, 224), (160, 224)), []),
    # It draws: a pencil that writes in red.
    "studio": (polygon((62, 144), (178, 144), (136, 202), (104, 202)), polygon((109.5, 210), (130.5, 210), (120, 224))),
    # Two banks meet at the crank. The launcher leaves a short asymmetric flame.
    "engine": (polygon((36, 144), (90, 144), (120, 192), (150, 144), (204, 144), (151, 224), (89, 224)), []),
    "launcher": (polygon((63, 144), (177, 144), (159, 178), (144, 168), (114, 224), (104, 188), (90, 201)), []),
}
NAMES = {"project": "Project", "studio": "Studio", "engine": "Engine", "launcher": "Launcher"}


def small(name: str, size: int) -> tuple[list, list, list]:
    """The same mark for a square with few pixels: all straight edges lie between pixels, and tiny parts are left out."""
    block = {16: 8, 20: 10, 24: 11, 32: 14, 40: 18, 48: 21}[size]
    base = {16: 5, 20: 6, 24: 8, 32: 10, 40: 12, 48: 15}[size]
    gap = 1 if size < 40 else 2
    left, top = (size - block) // 2, (size - block - gap - base) // 2
    right, y, end = left + block, top + block + gap, top + block + gap + base
    red = polygon((left, top), (right, top), (right, top + block), (left, top + block))
    middle = (left + right) / 2
    if name == "project":
        leg = max(3, round(block * 0.38))
        foot = round(block * 0.45)
        kick = right + round(block * 0.27)
        ink = polygon((left, y), (left + leg, y), (left + leg, end), (left, end))
        return red, ink + polygon((left + leg + 1, y), (left + leg + 1 + foot, y), (kick, end), (kick - foot, end)), []
    if name == "studio":
        if size < 32:
            return red, polygon((left, y), (right, y), (middle, end)), []
        tip = end - max(2, round(base * 0.22))
        half = block * 0.14
        slim = block * 0.1
        return red, polygon((left, y), (right, y), (middle + half, tip - 1), (middle - half, tip - 1)), polygon((middle - slim, tip), (middle + slim, tip), (middle, end))
    if name == "engine":
        wing, heel = round(block * 0.72), round(block * 0.26)
        peak = y + round(base * 0.60)
        return red, polygon((middle - wing, y), (middle - heel, y), (middle, peak), (middle + heel, y),
                            (middle + wing, y), (middle + heel, end), (middle - heel, end)), []
    if size < 24:
        return red, polygon((left, y), (right, y), (right - 1, y + 3), (middle + 1, y + 2), (middle - 1, end)), []
    return red, polygon((left, y), (right, y), (middle + block * .34, y + base * .45),
                        (middle + block * .21, y + base * .29), (middle - block * .06, end),
                        (middle - block * .14, y + base * .54), (middle - block * .26, y + base * .73)), []


# ---- Vector files ----


def text(path: list) -> str:
    number = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    return "".join(p[0] + " ".join(number(v) for v in p[1:]) for p in path)


def parse(path: str) -> list:
    out = []
    for kind, numbers in re.findall(r"([MLQCZ])([^MLQCZ]*)", path):
        out.append((kind, *(float(n) for n in re.findall(r"-?[\d.]+", numbers))))
    return out


def moved(path: list, scale: float, x: float, y: float) -> list:
    return [(p[0], *(v * scale + (x if n % 2 == 0 else y) for n, v in enumerate(p[1:]))) for p in path]


def shapes(name: str, ink: str, red: str) -> list[tuple[str, list]]:
    base, detail = MARKS[name]
    return [(red, BLOCK), (ink, base), *([(red, detail)] if detail else [])]


def word(letters: dict, name: str, colour: str, dot: str, x: float, y: float) -> list[tuple[str, list]]:
    """The outlines of a word. In `Rubrix`, the dot of the i is the block again, and number 5 in the list."""
    out = [(colour if n != 5 or name != "Rubrix" else dot, moved(parse(p), 1.0, x, y)) for n, p in enumerate(letters[name]["paths"])]
    return out


def lockup(letters: dict, name: str, ground: str) -> tuple[float, float, list]:
    ink = INK if ground == "light" else PAPER
    scale = 0.43
    # The feet of the mark stand on the line of the letters. The banks and the leg of the R reach beyond the block.
    left = 36 if name == "engine" else 62
    parts = [(c, moved(p, scale, -left * scale, 100 - 224 * scale)) for c, p in shapes(name, ink, RED)]
    at = {"project": 78.0, "studio": 66.0, "engine": 86.0, "launcher": 66.0}[name]
    parts += word(letters, "Rubrix", ink, ink, at, 100)
    parts += word(letters, NAMES[name], QUIET[ground], QUIET[ground], at + letters["Rubrix"]["width"] + 24, 100)
    return at + letters["Rubrix"]["width"] + 24 + letters[NAMES[name]]["width"], 122, parts


def svg(width: float, height: float, parts: list, title: str, before: str = "") -> bytes:
    body = "".join(f'  <path fill="{c}" d="{text(p)}"/>\n' for c, p in parts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" role="img">\n  <title>{title}</title>\n{before}{body}</svg>\n'.encode()


# ---- Pictures ----


def flat(path: list) -> list[list[tuple[float, float]]]:
    """Curves become short lines."""
    rings, ring, at = [], [], (0.0, 0.0)
    for p in path:
        kind, n = p[0], p[1:]
        if kind == "M":
            ring = [n]
            at = n
        elif kind == "L":
            ring.append(n)
            at = n
        elif kind in "QC":
            points = [at, *zip(n[::2], n[1::2])]
            steps = 24
            for s in range(1, steps + 1):
                now, t = points, s / steps
                while len(now) > 1:
                    now = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(now, now[1:])]
                ring.append(now[0])
            at = points[-1]
        elif ring:
            rings.append(ring)
            ring = []
    return rings


def cover(path: list, width: int, height: int) -> list[list[float]]:
    """How much of each pixel a shape covers, exactly. Adds up signed areas from left to right."""
    rows = [[0.0] * (width + 2) for _ in range(height)]
    for ring in flat(path):
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            if y0 == y1:
                continue
            sign = 1.0
            if y0 > y1:
                x0, y0, x1, y1, sign = x1, y1, x0, y0, -1.0
            slope = (x1 - x0) / (y1 - y0)
            for row in range(max(0, math.floor(y0)), min(height, math.ceil(y1))):
                a, b = max(y0, row), min(y1, row + 1)
                if b <= a:
                    continue
                left, right = x0 + (a - y0) * slope, x0 + (b - y0) * slope
                if left > right:
                    left, right = right, left
                line, tall = rows[row], (b - a) * sign
                left, right = max(0.0, min(width, left)), max(0.0, min(width, right))
                first, last = int(left), int(right)
                if first == last:
                    part = (left + right) / 2 - first
                    line[first] += tall * (1 - part)
                    line[first + 1] += tall * part
                    continue
                each, done = tall / (right - left), 0.0
                for pixel in range(first, last + 1):
                    low, high = max(left, pixel), min(right, pixel + 1)
                    if high <= low:
                        continue
                    own = each * (high - low)
                    part = (low + high) / 2 - pixel
                    line[pixel] += own * (1 - part)
                    line[pixel + 1] += own * part
                    done += own
    for line in rows:
        total = 0.0
        for n, value in enumerate(line):
            total += value
            line[n] = min(1.0, abs(total))
    return rows


def rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[n : n + 2], 16) for n in (1, 3, 5))


def paint(parts: list, width: int, height: int) -> list[bytearray]:
    """Lays shapes over each other on nothing. Colours are not multiplied with the opacity, as PNG wants it."""
    colour = [[(0, 0, 0)] * width for _ in range(height)]
    opaque = [[0.0] * width for _ in range(height)]
    for c, path in parts:
        value, area = rgb(c), cover(path, width, height)
        for y in range(height):
            for x in range(width):
                a = area[y][x]
                if a <= 0.0005:
                    continue
                below = opaque[y][x] * (1 - a)
                total = a + below
                old = colour[y][x]
                colour[y][x] = tuple((v * a + o * below) / total for v, o in zip(value, old))
                opaque[y][x] = total
    lines = []
    for y in range(height):
        line = bytearray()
        for x in range(width):
            line += bytes(min(255, round(v)) for v in colour[y][x])
            line.append(min(255, round(opaque[y][x] * 255)))
        lines.append(line)
    return lines


def png(lines: list[bytearray]) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    head = struct.pack(">IIBBBBB", len(lines[0]) // 4, len(lines), 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(l) for l in lines), 9)) + chunk(b"IEND", b"")


# ---- Icons ----


def rounded(size: float, edge: float, radius: float) -> list:
    low, high, k = edge, size - edge, radius * 0.447715
    return [
        ("M", low + radius, low), ("L", high - radius, low), ("C", high - k, low, high, low + k, high, low + radius),
        ("L", high, high - radius), ("C", high, high - k, high - k, high, high - radius, high),
        ("L", low + radius, high), ("C", low + k, high, low, high - k, low, high - radius),
        ("L", low, low + radius), ("C", low, low + k, low + k, low, low + radius, low), ("Z",),
    ]


def icon(name: str, size: float) -> list:
    """A tile of paper with the mark on it. A thin edge keeps it together on a light desktop."""
    line = max(1.0, size / 64)
    tile = [("#d9cfbe", rounded(size, 0, size * 0.14)), (PAPER, rounded(size, line, size * 0.14 - line * 0.6))]
    if size in (16, 20, 24, 32, 40, 48):
        red, ink, tip = small(name, int(size))
        return [*tile, (RED, red), (INK, ink), *([(RED, tip)] if tip else [])]
    scale = size * 0.84 / 240
    middle = 0 if name != "project" else -size * 0.02
    return tile + [(c, moved(p, scale, size / 2 - 120 * scale + middle, size / 2 - 120 * scale)) for c, p in shapes(name, INK, RED)]


def ico(name: str) -> bytes:
    sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
    images = [png(paint(icon(name, s), s, s)) for s in sizes]
    at = 6 + 16 * len(images)
    head = struct.pack("<HHH", 0, 1, len(images))
    for size, image in zip(sizes, images):
        head += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(image), at)
        at += len(image)
    return head + b"".join(images)


def everything() -> dict[str, bytes]:
    letters = json.loads((HERE / "letters.json").read_text(encoding="utf-8"))
    files = {}
    for name, title in NAMES.items():
        full = f"Rubrix {title}"
        for ground, ink, red in (("", INK, RED), ("-dark", PAPER, RED), ("-ink", INK, INK), ("-paper", PAPER, PAPER)):
            files[f"svg/{name}{ground}.svg"] = svg(240, 240, shapes(name, ink, red), full)
        for ground in ("light", "dark"):
            files[f"svg/{name}-name{'' if ground == 'light' else '-dark'}.svg"] = svg(*lockup(letters, name, ground), full)
        files[f"svg/{name}-icon.svg"] = svg(256, 256, icon(name, 256.0), full)
        files[f"png/{name}.png"] = png(paint([(c, moved(p, 512 / 240, 0, 0)) for c, p in shapes(name, INK, RED)], 512, 512))
        files[f"png/{name}-dark.png"] = png(paint([(c, moved(p, 512 / 240, 0, 0)) for c, p in shapes(name, PAPER, RED)], 512, 512))
        for size in (64, 256):
            files[f"png/{name}-icon-{size}.png"] = png(paint(icon(name, size), size, size))
        files[f"ico/rubrix-{name}.ico"] = ico(name)
    for ground, ink in (("", INK), ("-dark", PAPER)):
        parts = word(letters, "Rubrix", ink, RED, 0, 78)
        files[f"svg/rubrix{ground}.svg"] = svg(294, 82, parts, "Rubrix")
        files[f"png/rubrix{ground}.png"] = png(paint([(c, moved(p, 3, 0, 0)) for c, p in parts], 882, 246))
    return files


def unpacked(content: bytes) -> bytes:
    """Two versions of zlib pack the same pixels differently. So files are compared with their pixels unpacked."""
    out, at = b"", 0
    while (start := content.find(b"IDAT", at)) >= 0:
        size = struct.unpack(">I", content[start - 4 : start])[0]
        out += content[at : start - 4] + zlib.decompress(content[start + 4 : start + 4 + size])
        at = start + 8 + size
    # An icon also has a list that says where its pictures begin.
    return out[6 + 16 * content[4] :] if content[:4] == b"\0\0\1\0" else out + content[at:]


def main() -> int:
    wrong = []
    for name, content in everything().items():
        path = HERE / name
        if "--check" in sys.argv:
            if not path.exists() or unpacked(path.read_bytes()) != unpacked(content):
                wrong.append(name)
            continue
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(content)
    if wrong:
        print("differs from build.py: " + ", ".join(wrong))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
