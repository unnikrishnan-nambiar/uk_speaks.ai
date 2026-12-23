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


# --- OG images: the retro theme in its Sunset colours -----------------------

SKY, DOT, PLUM = (255, 224, 207), (242, 174, 144), (36, 16, 54)
ORANGE, GOLD, PINK = (255, 138, 92), (255, 201, 60), (229, 67, 123)


def backwater():
    """Dotted sky with the houseboat scene from assets/img/retro along the bottom."""
    img = Image.new("RGB", (1200, 630), SKY)
    d = ImageDraw.Draw(img)
    for x in range(12, 1200, 24):
        for y in range(12, 630, 24):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=DOT)
    folder = os.path.join(ROOT, "assets", "img", "retro")

    def put(name, x):
        art = Image.open(os.path.join(folder, name + "-sunset.png")).convert("RGBA")
        art = art.resize((art.width * 3, art.height * 3), Image.NEAREST)
        img.paste(art, (x, 630 - art.height), art)

    for x in range(0, 1200, 195):
        put("ground", x)
    put("palms", 60)
    put("land", 700)
    put("boat", 430)
    return img


def wordmark(d, xy, size):
    f = pil_font("pixelify-sans", size, 700)
    x, y = xy
    for part, color in (("uk", PLUM), ("_", PINK), ("speaks.ai", PLUM)):
        x = draw_tracked(d, (x, y), part, f, color, -0.02) - 0.02 * size


def window(d, box, bar, title, color=ORANGE):
    x0, y0, x1, y1 = box
    d.rectangle([x0 + 12, y0 + 12, x1 + 12, y1 + 12], fill=PLUM)
    d.rectangle(box, fill=PAPER, outline=PLUM, width=6)
    d.rectangle([x0, y0, x1, y0 + bar], fill=color, outline=PLUM, width=6)
    f = pil_font("pixelify-sans", 38, 700)
    end = draw_tracked(d, (x0 + 28, y0 + 11), title, f, PLUM)
    for i in range(3):
        d.rectangle([end + 26, y0 + 20 + i * 12, x1 - 28, y0 + 24 + i * 12], fill=PLUM)


def make_og_home():
    img = backwater()
    d = ImageDraw.Draw(img)
    wordmark(d, (56, 34), 92)
    window(d, [56, 158, 1132, 432], 62, "Hello")
    photo = Image.open(os.path.join(ROOT, "assets", "img", "photo.jpg")).convert("RGB")
    c = photo.width // 6
    photo = photo.crop((c, c - 8, photo.width - c, photo.height - c - 8)).resize((168, 168), Image.LANCZOS)
    img.paste(photo, (92, 242))
    d.rectangle([90, 240, 260, 410], outline=PLUM, width=5)
    f = pil_font("inter-tight", 66, 800)
    draw_tracked(d, (300, 240), "Practical AI for", f, PLUM, -0.03)
    w = tracked_width(d, "daily life", f, -0.03)
    d.rectangle([292, 326, 316 + w, 406], fill=GOLD)
    draw_tracked(d, (300, 324), "daily life", f, PLUM, -0.03)
    save_og(img, "og-home.png", full_color=True)  # a palette would posterize the photo


def make_og_guide(keyword, title, filename):
    img = backwater()
    d = ImageDraw.Draw(img)
    wordmark(d, (56, 30), 54)
    window(d, [56, 112, 1132, 438], 62, keyword)
    size = 92
    while True:
        f = pil_font("inter-tight", size, 800)
        lines = wrap(d, title, f, 1000, -0.035)
        if len(lines) * size * 1.08 <= 226 or size <= 44:
            break
        size -= 4
    ty = 174 + (264 - len(lines) * size * 1.08) / 2 - size * 0.06
    for line in lines:
        draw_tracked(d, (92, ty), line, f, PLUM, -0.035)
        ty += size * 1.08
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
