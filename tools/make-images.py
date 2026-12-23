#!/usr/bin/env python3
"""Generate the site's placeholder images.

Not part of any build: the outputs are committed, so run this only when you
want to regenerate them. Everything here can be replaced with Canva/Figma
exports at the same paths and sizes.

    pip install pillow fonttools brotli
    python3 tools/make-images.py                 # photo, favicons, default OGs
    python3 tools/make-images.py --guide reply-prompt PROMPT "Reply to any awkward message in 10 seconds."

    python3 tools/make-images.py --all-guides    # redraw every guide's preview

The second form writes assets/og/og-<slug>.png for one guide. The third reads
the keyword and title from each page.
"""

import argparse
import glob
import html
import io
import os
import re
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")

INK = (10, 10, 10)
PAPER = (255, 255, 255)
MUTED = (38, 38, 38)
SOFT = (242, 242, 242)


def ttfont(name):
    """Load one of the subset WOFF2 files as a TTFont."""
    return TTFont(os.path.join(FONTS, name + ".woff2"))


def pil_font(name, size, weight=None):
    """Pillow can't read WOFF2 directly, so decompress it in memory first."""
    font = ttfont(name)
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    buf.seek(0)
    out = ImageFont.truetype(buf, size)
    if weight:
        out.set_variation_by_axes([weight])
    return out


def draw_tracked(draw, xy, text, font, fill, tracking=0.0):
    """Draw text with letter-spacing (tracking is in em, like CSS)."""
    x, y = xy
    # Position each glyph by the width of the text up to and including it, minus
    # its own width, so the font's kerning applies between neighbours.
    for i, ch in enumerate(text):
        offset = draw.textlength(text[: i + 1], font=font) - draw.textlength(ch, font=font) + i * tracking * font.size
        draw.text((x + offset, y), ch, font=font, fill=fill)
    return x + tracked_width(draw, text, font, tracking)


def tracked_width(draw, text, font, tracking=0.0):
    return draw.textlength(text, font=font) + tracking * font.size * (len(text) - 1)


def wrap(draw, text, font, max_width, tracking=0.0):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if tracked_width(draw, trial, font, tracking) <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


# --- photo placeholder ------------------------------------------------------


def make_photo():
    out = os.path.join(ROOT, "assets", "img")
    if os.path.exists(os.path.join(out, "photo.jpg")):
        return  # never overwrite a real photo; delete it to get the placeholder back
    size = 208  # 2x the 104px display size
    img = Image.new("RGB", (size, size), SOFT)
    d = ImageDraw.Draw(img)
    f = pil_font("plus-jakarta-sans-800", 24)
    lines = ["[YOUR", "PHOTO]"]
    asc, desc = f.getmetrics()
    lh = asc + desc
    y = (size - lh * len(lines)) / 2
    for line in lines:
        w = d.textlength(line, font=f)
        d.text(((size - w) / 2, y), line, font=f, fill=MUTED)
        y += lh
    img.save(os.path.join(out, "photo.jpg"), quality=82, optimize=True, progressive=True)
    img.save(os.path.join(out, "photo.webp"), quality=80, method=6)


# --- OG images: the comic look in its Neon colours ---------------------------

SKY, DOT, NIGHT = (43, 18, 115), (69, 35, 156), (25, 8, 80)
PLUM, GOLD, PINK, CYAN = (20, 7, 47), (255, 210, 31), (255, 46, 136), (18, 216, 255)


def city(img):
    """The city from assets/img/city.svg, hanging upside down from the top."""
    d = ImageDraw.Draw(img)
    for name, color in (("city", NIGHT), ("city-lights", (142, 113, 56))):
        path = re.search(r' d="([^"]+)"', open(os.path.join(ROOT, "assets", "img", name + ".svg")).read())[1]
        for shape in re.findall(r"M[^z]*z", path):
            x = y = 0.0
            points = []
            for cmd, nums in re.findall(r"([MLHVhv])([^MLHVhvz]*)", shape):
                n = [float(v) for v in nums.split()]
                x, y = {"M": lambda: (n[0], n[1]), "L": lambda: (n[0], n[1]), "H": lambda: (n[0], y),
                        "V": lambda: (x, n[0]), "h": lambda: (x + n[0], y), "v": lambda: (x, y + n[0])}[cmd]()
                points.append((x, y))
            for shift in (0, 780):
                d.polygon([(px + shift, (230 - py) * 0.9) for px, py in points], fill=color)


def world():
    """Printed dots, the hanging city, and the houseboat along the bottom."""
    img = Image.new("RGB", (1200, 630), SKY)
    d = ImageDraw.Draw(img)
    for x in range(10, 1200, 20):
        for y in range(10, 630, 20):
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=DOT)
    city(img)
    folder = os.path.join(ROOT, "assets", "img", "retro")

    def put(name, x):
        art = Image.open(os.path.join(folder, name + "-night.png")).convert("RGBA")
        art = art.resize((art.width * 3, art.height * 3), Image.NEAREST)
        img.paste(art, (x, 630 - art.height), art)

    for x in range(0, 1200, 195):
        put("ground", x)
    put("palms", 60)
    put("land", 700)
    put("boat", 430)
    return img


def wordmark(d, xy, size):
    f = pil_font("knewave", size)
    off = size * 0.055
    for dx, dy, plate in ((-off, off * 0.7, PINK), (off, -off * 0.5, CYAN), (0, 0, None)):
        x = xy[0] + dx
        for part, color in (("uk", PAPER), ("_", GOLD), ("speaks.ai", PAPER)):
            x = draw_tracked(d, (x, xy[1] + dy), part, f, plate or color)


def panel(d, box, title):
    """A slanted panel with pink and blue ink out of line, and a caption box on its corner."""
    x0, y0, x1, y1 = box
    shape = [(x0, y0 + 14), (x1, y0), (x1 - 12, y1), (x0 + 8, y1 - 12)]
    for dx, dy, color in ((-10, 10, PINK), (12, -6, CYAN), (0, 0, PLUM)):
        d.polygon([(x + dx, y + dy) for x, y in shape], fill=color)
    d.polygon([(x0 + 8, y0 + 22), (x1 - 8, y0 + 8), (x1 - 19, y1 - 8), (x0 + 15, y1 - 20)], fill=PAPER)
    f = pil_font("knewave", 40)
    w = tracked_width(d, title, f)
    d.polygon([(x0 - 14, y0 - 26), (x0 + w + 36, y0 - 36), (x0 + w + 40, y0 + 26), (x0 - 10, y0 + 38)], fill=PLUM)
    d.polygon([(x0 - 8, y0 - 20), (x0 + w + 30, y0 - 30), (x0 + w + 34, y0 + 21), (x0 - 4, y0 + 32)], fill=GOLD)
    draw_tracked(d, (x0 + 12, y0 - 27), title, f, PLUM)


def make_og_home():
    img = world()
    d = ImageDraw.Draw(img)
    wordmark(d, (56, 20), 104)
    panel(d, (64, 208, 1130, 462), "Hello")
    photo = Image.open(os.path.join(ROOT, "assets", "img", "photo.jpg")).convert("RGB")
    c = photo.width // 6
    photo = photo.crop((c, c - 8, photo.width - c, photo.height - c - 8)).resize((174, 174), Image.LANCZOS)
    d.rectangle([92, 254, 278, 440], fill=PINK)
    d.rectangle([108, 242, 294, 428], fill=CYAN)
    d.rectangle([100, 248, 286, 434], fill=PLUM)
    img.paste(photo, (106, 254))
    f = pil_font("knewave", 70)
    draw_tracked(d, (330, 246), "Practical AI for", f, PLUM)
    w = tracked_width(d, "daily life", f)
    d.polygon([(320, 348), (350 + w, 340), (354 + w, 420), (324, 428)], fill=GOLD)
    draw_tracked(d, (334, 334), "daily life", f, PLUM)
    save_og(img, "og-home.png", full_color=True)  # a palette would posterize the photo


def make_og_guide(keyword, title, filename):
    img = world()
    d = ImageDraw.Draw(img)
    wordmark(d, (60, 14), 66)
    panel(d, (64, 156, 1130, 462), keyword)
    size = 92
    while True:
        f = pil_font("knewave", size)
        lines = wrap(d, title, f, 980)
        if len(lines) * size * 1.12 <= 232 or size <= 44:
            break
        size -= 4
    ty = 196 + (246 - len(lines) * size * 1.12) / 2 - size * 0.22
    for line in lines:
        draw_tracked(d, (100, ty), line, f, PLUM)
        ty += size * 1.12
    save_og(img, filename)


def make_all_guides():
    text = lambda t: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))).replace(" .", ".").replace(" ,", ",").strip()
    pages = glob.glob(os.path.join(ROOT, "g", "*", "index.html"))
    pages += [os.path.join(ROOT, p, "index.html") for p in ("which-ai", "claude-master")]
    for page in sorted(pages):
        s = open(page, encoding="utf-8").read()
        name = re.search(r'og:image" content="[^"]*/assets/og/([^"?]+)', s)[1]
        if name == "og-guide-default.png":
            continue
        keyword = text(re.search(r'<span class="label keyword">(.*?)</span>', s, re.S)[1])
        make_og_guide(keyword, text(re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)[1]), name)


def save_og(img, filename, full_color=False):
    path = os.path.join(ROOT, "assets", "og", filename)
    if not full_color:
        img = img.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    img.save(path, optimize=True)
    print(f"{os.path.relpath(path, ROOT)}  {os.path.getsize(path) // 1024}KB")


# --- favicons ---------------------------------------------------------------


def make_favicon_svg():
    font = ttfont("plus-jakarta-sans-800")
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in "UK"]
    tracking = -0.02 * upm
    advance = sum(gs[n].width for n in names) + tracking * (len(names) - 1)
    cap = font["OS/2"].sCapHeight or int(upm * 0.7)
    scale = 30 / cap  # 30px cap height on a 64px tile
    width = advance * scale
    x = (64 - width) / 2
    baseline = 32 + 30 / 2
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for n in names:
        # Flip the y axis: font units point up, SVG points down.
        gs[n].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
        x += (gs[n].width + tracking) * scale
    path = pen.getCommands()
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="14" fill="#0a0a0a"/>'
        f'<path fill="#fff" d="{path}"/></svg>\n'
    )
    with open(os.path.join(ROOT, "favicon.svg"), "w") as fh:
        fh.write(svg)


def make_favicon_png(size, filename, radius_ratio):
    scale = 4  # supersample for smooth edges
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * radius_ratio), fill=INK)
    f = pil_font("plus-jakarta-sans-800", int(s * 0.5))
    w = tracked_width(d, "UK", f, -0.02)
    l, t, r, b = d.textbbox((0, 0), "UK", font=f)
    draw_tracked(d, ((s - w) / 2, (s - (b - t)) / 2 - t), "UK", f, PAPER, -0.02)
    img = img.resize((size, size), Image.LANCZOS)
    if radius_ratio == 0:
        img = img.convert("RGB")
    img.save(os.path.join(ROOT, filename), optimize=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--guide", nargs=3, metavar=("SLUG", "KEYWORD", "TITLE"))
    p.add_argument("--all-guides", action="store_true", help="redraw every guide's preview from its page")
    args = p.parse_args()
    if args.all_guides:
        make_all_guides()
        return
    if args.guide:
        slug, keyword, title = args.guide
        make_og_guide(keyword, title, f"og-{slug}.png")
        return
    make_photo()
    make_og_home()
    make_og_guide("Free guide", "Practical AI, one real task at a time.", "og-guide-default.png")
    make_favicon_svg()
    make_favicon_png(32, "favicon-32.png", 14 / 64)
    # iOS masks its own rounded corners, so the touch icon is full-bleed.
    make_favicon_png(180, "apple-touch-icon.png", 0)


if __name__ == "__main__":
    sys.exit(main())
