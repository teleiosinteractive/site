"""Teleios Interactive logo suite: the full-stop mark (GFS Didot tau + brass point).

usage: python build_svgs.py GFSDidot-Regular.ttf OUTDIR
Writes SVGs into OUTDIR/logo/svg and site icons' SVG sources into OUTDIR/site.
PNG/ICO rasterising is done separately (render_pngs.py) from these SVGs.
"""
import os, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONT_PATH, OUT = sys.argv[1], sys.argv[2]
FONT = TTFont(FONT_PATH)
GS = FONT.getGlyphSet()
ORDER = FONT.getGlyphOrder()
CMAP = FONT.getBestCmap()
UPM = FONT["head"].unitsPerEm
CAP = 689  # cap height, font units

LAPIS, STONE, BRASS = "#22306b", "#e4e7ef", "#c9a44c"
SCHEMES = {
    "on-dark": dict(ink=STONE, dot=BRASS),
    "on-light": dict(ink=LAPIS, dot=BRASS),
    "mono": dict(ink="currentColor", dot="currentColor"),
}

# ---- the mark, in font units (y up). tau as drawn by GFS Didot, the point set by eye.
TAU = CMAP[ord("τ")]
DOT = dict(cx=487, cy=39, r=46)          # point sits on the baseline, same overshoot as the tau's foot
DOT_SMALL = dict(cx=495, cy=47, r=54)    # optical variant for 16-32px: a larger point, same gap
MX0, MY0, MX1, MY1 = 1, -7, 533, 462      # mark bounds
MW, MH = MX1 - MX0, MY1 - MY0


def fmt(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def glyph_d(name, a, b, c, d, e, f):
    p = SVGPathPen(GS, ntos=fmt)
    GS[name].draw(TransformPen(p, (a, b, c, d, e, f)))
    return p.getCommands()


def mark(x, y, h, ink, dot, small=False):
    """Mark with its bounding box's top-left at (x, y) and height h."""
    s = h / MH
    tx, ty = x - MX0 * s, y + MY1 * s   # font (fx, fy) -> (tx + fx*s, ty - fy*s)
    p = DOT_SMALL if small else DOT
    return (f'  <path fill="{ink}" d="{glyph_d(TAU, s, 0, 0, -s, tx, ty)}"/>\n'
            f'  <circle cx="{fmt(tx + p["cx"] * s)}" cy="{fmt(ty - p["cy"] * s)}" r="{fmt(p["r"] * s)}" fill="{dot}"/>\n')


def mark_w(h):
    return MW * h / MH


def shape(text):
    blob = hb.Blob.from_file_path(FONT_PATH)
    font = hb.Font(hb.Face(blob))
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    space = font.get_nominal_glyph(ord(" "))
    return [(i.codepoint,
             round(p.x_advance * WORD_SPACE) if i.codepoint == space else p.x_advance,
             p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def text(s, x, baseline, size, fill):
    """Outlined, kerned text. Returns (svg, advance)."""
    k = size / UPM
    p = SVGPathPen(GS, ntos=fmt)
    pen = 0
    for gid, xa, xo, yo in shape(s):
        GS[ORDER[gid]].draw(TransformPen(p, (k, 0, 0, -k, x + (pen + xo) * k, baseline - yo * k)))
        pen += xa
    return f'  <path fill="{fill}" d="{p.getCommands()}"/>\n', pen * k


def advance(s, size):
    return sum(g[1] for g in shape(s)) * size / UPM


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" width="{fmt(w)}" height="{fmt(h)}" role="img" aria-label="{title}">\n'
            f'  <title>{title}</title>\n{body}</svg>\n')


def write(rel, content):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


NAME = "Teleios Interactive"
WORD_SPACE = 0.78  # Didot's word space is loose for a logo

for scheme, c in SCHEMES.items():
    # mark: tight box, 100 tall
    H = 100
    write(f"logo/svg/mark-{scheme}.svg", svg(mark_w(H), H, mark(0, 0, H, c["ink"], c["dot"]), NAME))

    # horizontal lockup: name at size 100, mark sharing its baseline, tau's bar reaching 1.3x cap height
    S = 100
    cap = CAP * S / UPM
    mh = cap * 1.3 * MH / MY1                  # so the tau's top sits at 1.3 x cap height
    top = mh * MY1 / MH                        # baseline distance from top of mark
    gap = cap * 0.62
    mw = mark_w(mh)
    t, adv = text(NAME, mw + gap, top, S, c["ink"])
    desc = mh - top                            # mark's overshoot below the baseline
    write(f"logo/svg/lockup-{scheme}.svg", svg(mw + gap + adv, top + max(desc, 3.5), mark(0, 0, mh, c["ink"], c["dot"]) + t, NAME))

    # stacked lockup: mark centred above two lines of name
    S = 100
    cap = CAP * S / UPM
    l1, l2 = "Teleios", "Interactive"
    w1, w2 = advance(l1, S), advance(l2, S)
    W = max(w1, w2)
    mh = cap * 2.1
    mw = mark_w(mh)
    y1 = mh + cap * 0.95 + cap                 # baseline of line 1
    y2 = y1 + S * 1.12
    body = mark((W - mw) / 2, 0, mh, c["ink"], c["dot"])
    body += text(l1, (W - w1) / 2, y1, S, c["ink"])[0]
    body += text(l2, (W - w2) / 2, y2, S, c["ink"])[0]
    write(f"logo/svg/lockup-stacked-{scheme}.svg", svg(W, y2 + S * 0.04, body, NAME))

    # wordmark alone
    t, adv = text(NAME, 0, cap, S, c["ink"])
    write(f"logo/svg/wordmark-{scheme}.svg", svg(adv, cap + S * 0.04, t, NAME))


def tile(size, mark_h, radius=0, small=False, bg=LAPIS):
    mw = mark_w(mark_h)
    # centre the mark's box; nudge up a hair since the point weighs the bottom right
    x, y = (size - mw) / 2, (size - mark_h) / 2 - mark_h * 0.01
    rect = f'  <rect width="{size}" height="{size}"{f" rx={chr(34)}{radius}{chr(34)}" if radius else ""} fill="{bg}"/>\n'
    return svg(size, size, rect + mark(x, y, mark_h, STONE, BRASS, small), NAME)


# site icons (sources; rasterised later)
write("site/favicon.svg", tile(64, 40, radius=14, small=True))
write("site/src/favicon-square.svg", tile(64, 40, small=True))       # for .ico
write("site/src/apple-touch-icon.svg", tile(180, 96))                # iOS rounds the corners itself
write("site/src/icon-192.svg", tile(192, 90))                        # mark inside the maskable safe zone
write("site/src/icon-512.svg", tile(512, 240))
print("ok")
