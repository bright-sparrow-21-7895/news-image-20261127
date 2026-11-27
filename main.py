"""World news image for Friday 27 November 2026.

Draws a one-day news infographic to /output/entry.png with Pillow:
five verified stories of 27 November 2026, from the New York Times,
BBC, Reuters and NPR. When Pillow or a TrueType font is unavailable,
a self-contained standard-library renderer draws the same layout.
"""

import binascii
import math
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024
TARGET_DIR = "/output"
TARGET = "/output/entry.png"

NAVY = (15, 29, 51)
HEADER = (22, 41, 74)
ROW_BG = (27, 50, 87)
WHITE = (255, 255, 255)
SOFT = (201, 214, 232)
MUTED = (140, 160, 185)
GOLD = (232, 184, 75)
RED = (192, 57, 43)

# Five stories, each first reported on Friday 27 November 2026.
STORIES = [
    {
        "tag": "KUWAIT",
        "color": (192, 57, 43),
        "headline": "Drone strike kills two Italians in Kuwait",
        "detail": "Kuwait says an Iranian drone killed two Italian "
        "workers; Iran denies responsibility. (NYT, BBC)",
    },
    {
        "tag": "GAZA",
        "color": (214, 137, 16),
        "headline": "Israel kills 10 in Gaza as Hamas weighs reply",
        "detail": "Hamas weighs its response after Israeli strikes "
        "killed 10 people in Gaza. (Reuters)",
    },
    {
        "tag": "USA",
        "color": (36, 113, 163),
        "headline": "Thanksgiving storm halts Macy's 100th parade",
        "detail": "A huge storm grounds flights and cuts power to over "
        "half a million homes; New York postpones the parade. (NPR)",
    },
    {
        "tag": "BRITAIN",
        "color": (125, 60, 152),
        "headline": "UK net migration falls to lowest since 1997",
        "detail": "Net migration drops to its lowest level since 1997, "
        "outside the pandemic years. (NYT)",
    },
    {
        "tag": "FRANCE",
        "color": (20, 143, 119),
        "headline": "Depardieu to stand trial over 2018 rape claim",
        "detail": "A Paris court orders the actor to face trial over an "
        "alleged rape in 2018. (BBC)",
    },
]

SOURCES_LINE = (
    "Sources: The New York Times \u00b7 BBC \u00b7 Reuters \u00b7 NPR"
    "  \u2014  27 November 2026"
)
CHINESE_LINE = "2026\u5e7411\u670827\u65e5 \u00b7 \u4e16\u754c\u65b0\u95fb\u4e00\u89c8"

DEJAVU_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
]
CJK_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def find_font(basename):
    """Return the first existing path for a font file, else None."""
    for folder in DEJAVU_DIRS:
        path = os.path.join(folder, basename)
        if os.path.isfile(path):
            return path
    return None


def wrap_pil(draw, text, font, max_width):
    """Split text into lines that fit max_width, measured with Pillow."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if draw.textlength(trial, font=font) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def draw_with_pillow():
    """Render the infographic with Pillow and save it to /output."""
    from PIL import Image, ImageDraw, ImageFont

    bold_path = find_font("DejaVuSans-Bold.ttf")
    regular_path = find_font("DejaVuSans.ttf")
    if bold_path is None or regular_path is None:
        raise RuntimeError("no TrueType font found for Pillow path")

    title_font = ImageFont.truetype(bold_path, 72)
    date_font = ImageFont.truetype(bold_path, 33)
    tag_font = ImageFont.truetype(bold_path, 24)
    head_font = ImageFont.truetype(bold_path, 29)
    detail_font = ImageFont.truetype(regular_path, 22)
    small_font = ImageFont.truetype(regular_path, 19)
    number_font = ImageFont.truetype(bold_path, 30)

    img = Image.new("RGB", (WIDTH, HEIGHT), NAVY)
    draw = ImageDraw.Draw(img)

    # Header band with a red top rule and a simple globe motif.
    draw.rectangle([0, 0, WIDTH, 176], fill=HEADER)
    draw.rectangle([0, 0, WIDTH, 10], fill=RED)
    draw.text((48, 30), "WORLD NEWS", font=title_font, fill=WHITE)
    draw.text(
        (48, 112), "FRIDAY \u00b7 27 NOVEMBER 2026",
        font=date_font, fill=GOLD,
    )
    cx, cy, r = 888, 88, 54
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=3)
    draw.ellipse(
        [cx - r // 2, cy - r, cx + r // 2, cy + r], outline=GOLD, width=2
    )
    draw.line([cx - r, cy, cx + r, cy], fill=GOLD, width=2)
    draw.line(
        [cx - r + 12, cy - 26, cx + r - 12, cy - 26], fill=GOLD, width=2
    )
    draw.line(
        [cx - r + 12, cy + 26, cx + r - 12, cy + 26], fill=GOLD, width=2
    )

    # Five story rows.
    row_y, row_h, gap = 188, 140, 10
    for index, story in enumerate(STORIES):
        top = row_y + index * (row_h + gap)
        draw.rounded_rectangle(
            [48, top, WIDTH - 48, top + row_h], radius=12, fill=ROW_BG
        )
        draw.rectangle([48, top + 8, 60, top + row_h - 8], fill=story["color"])
        n_cx, n_cy, n_r = 112, top + 68, 26
        draw.ellipse(
            [n_cx - n_r, n_cy - n_r, n_cx + n_r, n_cy + n_r],
            fill=story["color"],
        )
        digit = str(index + 1)
        dw = draw.textlength(digit, font=number_font)
        dh = number_font.size
        draw.text(
            (n_cx - dw / 2, n_cy - dh / 2 - 3), digit,
            font=number_font, fill=WHITE,
        )
        draw.text((152, top + 18), story["tag"], font=tag_font,
                  fill=story["color"])
        draw.text((152, top + 50), story["headline"], font=head_font,
                  fill=WHITE)
        lines = wrap_pil(draw, story["detail"], detail_font, WIDTH - 200)
        line_y = top + 88
        for line in lines[:2]:
            draw.text((152, line_y), line, font=detail_font, fill=SOFT)
            line_y += 26

    # Footer: sources, then the date in Simplified Chinese (SC face).
    draw.text((48, 940), SOURCES_LINE, font=small_font, fill=MUTED)
    if os.path.isfile(CJK_PATH):
        cjk_font = ImageFont.truetype(CJK_PATH, 22, index=2)
        draw.text((48, 970), CHINESE_LINE, font=cjk_font, fill=GOLD)

    os.makedirs(TARGET_DIR, exist_ok=True)
    img.save(TARGET, format="PNG")
    size = os.path.getsize(TARGET)
    print(f"entry.png written by Pillow: {WIDTH}x{HEIGHT}, {size} bytes")
    if size > 1_048_576:
        raise RuntimeError(f"entry.png is {size} bytes, over the 1 MiB limit")


# --- Standard-library fallback: same layout, 5x7 bitmap letters. ---

GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "\u00b7": (".....", ".....", ".##..", ".##..", ".....", ".....", "....."),
}

FALLBACK_TEXT = [
    ("KUWAIT", "DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT",
     "KUWAIT SAYS AN IRANIAN DRONE KILLED TWO ITALIAN WORKERS. IRAN DENIES IT. (NYT, BBC)"),
    ("GAZA", "ISRAEL KILLS 10 IN GAZA AS HAMAS WEIGHS REPLY",
     "HAMAS WEIGHS ITS RESPONSE AFTER ISRAELI STRIKES KILLED 10 PEOPLE IN GAZA. (REUTERS)"),
    ("USA", "THANKSGIVING STORM HALTS MACY'S 100TH PARADE",
     "A HUGE STORM GROUNDS FLIGHTS AND CUTS POWER TO OVER HALF A MILLION HOMES. (NPR)"),
    ("BRITAIN", "UK NET MIGRATION FALLS TO LOWEST SINCE 1997",
     "NET MIGRATION DROPS TO ITS LOWEST LEVEL SINCE 1997, OUTSIDE THE PANDEMIC. (NYT)"),
    ("FRANCE", "DEPARDIEU TO STAND TRIAL OVER 2018 RAPE CLAIM",
     "A PARIS COURT ORDERS THE ACTOR TO FACE TRIAL OVER AN ALLEGED RAPE IN 2018. (BBC)"),
]


class Canvas:
    """A plain RGB canvas with rectangle, disc and bitmap-text drawing."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background) * (width * height)

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            pos = (y * self.width + x) * 3
            self.pixels[pos:pos + 3] = bytes(color)

    def fill_rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.height, y1)):
            for x in range(max(0, x0), min(self.width, x1)):
                self.set_pixel(x, y, color)

    def fill_disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def draw_ring(self, cx, cy, r, color, thick=3):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                d = math.sqrt(dx * dx + dy * dy)
                if r - thick <= d <= r:
                    self.set_pixel(cx + dx, cy + dy, color)

    def draw_text(self, x, y, text, color, scale):
        cursor = x
        for char in text.upper():
            glyph = GLYPHS.get(char, GLYPHS[" "])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "#":
                        self.fill_rect(
                            cursor + col_i * scale, y + row_i * scale,
                            cursor + (col_i + 1) * scale,
                            y + (row_i + 1) * scale, color,
                        )
            cursor += 6 * scale
        return cursor

    def text_width(self, text, scale):
        return len(text) * 6 * scale

    def wrap(self, text, scale, max_width):
        """Greedy word wrap for the bitmap font, returning up to 2 lines."""
        lines = []
        line = ""
        for word in text.split(" "):
            trial = (line + " " + word).strip()
            if self.text_width(trial, scale) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
        return lines[:2]


def png_bytes(canvas):
    """Encode the canvas as a PNG with the standard library only."""
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                         8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw += canvas.pixels[y * stride:(y + 1) * stride]
    body = b"\x89PNG\r\n\x1a\n"
    body += chunk(b"IHDR", header)
    body += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    body += chunk(b"IEND", b"")
    return body


def draw_fallback():
    """Render the same infographic without Pillow or any font file."""
    cv = Canvas(WIDTH, HEIGHT, NAVY)
    cv.fill_rect(0, 0, WIDTH, 176, HEADER)
    cv.fill_rect(0, 0, WIDTH, 10, RED)
    cv.draw_text(48, 34, "WORLD NEWS", WHITE, 5)
    cv.draw_text(48, 112, "FRIDAY \u00b7 27 NOVEMBER 2026", GOLD, 3)
    cv.draw_ring(888, 88, 54, GOLD, 3)
    cv.fill_rect(888 - 54, 86, 888 + 55, 90, GOLD)
    row_y, row_h, gap = 188, 140, 10
    for index, (tag, headline, detail) in enumerate(FALLBACK_TEXT):
        story = STORIES[index]
        top = row_y + index * (row_h + gap)
        cv.fill_rect(48, top, WIDTH - 48, top + row_h, ROW_BG)
        cv.fill_rect(48, top + 8, 60, top + row_h - 8, story["color"])
        cv.fill_disc(112, top + 68, 26, story["color"])
        cv.draw_text(104, top + 58, str(index + 1), WHITE, 3)
        cv.draw_text(152, top + 18, tag, story["color"], 2)
        cv.draw_text(152, top + 50, headline, WHITE, 2)
        line_y = top + 88
        for line in cv.wrap(detail, 2, WIDTH - 200):
            cv.draw_text(152, line_y, line, SOFT, 2)
            line_y += 26
    cv.draw_text(
        48, 940, "SOURCES: THE NEW YORK TIMES \u00b7 BBC \u00b7 REUTERS "
        "\u00b7 NPR  -  27 NOVEMBER 2026", MUTED, 2,
    )
    os.makedirs(TARGET_DIR, exist_ok=True)
    data = png_bytes(cv)
    with open(TARGET, "wb") as f:
        f.write(data)
    print(f"entry.png written by stdlib fallback: {WIDTH}x{HEIGHT}, "
          f"{len(data)} bytes")
    if len(data) > 1_048_576:
        raise RuntimeError("entry.png is over the 1 MiB limit")


def main():
    try:
        draw_with_pillow()
    except (ImportError, RuntimeError) as problem:
        print(f"Pillow path unavailable ({problem}); using stdlib fallback")
        draw_fallback()


if __name__ == "__main__":
    main()
