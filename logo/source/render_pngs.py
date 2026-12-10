"""Rasterise the suite's SVGs with headless Edge, then build favicon.ico with Pillow.

usage: python render_pngs.py OUTDIR  (Windows, needs Edge and Pillow)
"""
import os, subprocess, sys, pathlib
from PIL import Image

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SUITE = pathlib.Path(sys.argv[1]).resolve()
TMP = SUITE / "_render"; TMP.mkdir(exist_ok=True)


def shoot(html, out, w, h, transparent):
    page = TMP / (out.stem + ".html")
    page.write_text(html, encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    args = [EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
            "--virtual-time-budget=4000", f"--window-size={w},{h}", f"--screenshot={out}", page.as_uri()]
    if transparent:
        args.insert(2, "--default-background-color=00000000")
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(out)
    assert im.size == (w, h), (out, im.size)


def svg_png(src, out, w=None, h=None, transparent=True):
    """Render src at width w (height from aspect) or height h."""
    import re
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src.read_text(encoding="utf-8"))
    vw, vh = float(vb.group(1)), float(vb.group(2))
    if w: h = round(w * vh / vw)
    else: w = round(h * vw / vh)
    html = (f'<!DOCTYPE html><html><body style="margin:0;background:transparent;overflow:hidden">'
            f'<img src="{src.as_uri()}" style="display:block;width:{w}px;height:{h}px"></body></html>')
    shoot(html, out, w, h, transparent)


site, svgs, png = SUITE / "site", SUITE / "logo" / "svg", SUITE / "logo" / "png"

# site icons
svg_png(site / "src" / "apple-touch-icon.svg", site / "apple-touch-icon.png", w=180, transparent=False)
svg_png(site / "src" / "icon-192.svg", site / "icon-192.png", w=192, transparent=False)
svg_png(site / "src" / "icon-512.svg", site / "icon-512.png", w=512, transparent=False)

# favicon.ico: each size rendered from the vector, not downsampled
frames = []
for s in (16, 32, 48):
    out = TMP / f"ico-{s}.png"
    svg_png(site / "src" / "favicon-square.svg", out, w=s, transparent=False)
    frames.append(Image.open(out).convert("RGBA"))
frames[-1].save(site / "favicon.ico", format="ICO", sizes=[f.size for f in frames], append_images=frames[:-1])

# logo PNGs (transparent), for places that won't take SVG
for scheme in ("on-dark", "on-light"):
    svg_png(svgs / f"mark-{scheme}.svg", png / f"mark-{scheme}.png", h=1024)
    svg_png(svgs / f"lockup-{scheme}.svg", png / f"lockup-{scheme}.png", w=2400)
    svg_png(svgs / f"lockup-stacked-{scheme}.svg", png / f"lockup-stacked-{scheme}.png", w=1200)
    svg_png(svgs / f"wordmark-{scheme}.svg", png / f"wordmark-{scheme}.png", w=2400)
svg_png(site / "src" / "icon-512.svg", png / "avatar-1024.png", w=1024, transparent=False)

# social preview, 1200x630
lockup = (svgs / "lockup-on-dark.svg").as_uri()
og = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Commissioner:wght@300&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
body{{background:#22306b;display:flex;flex-direction:column;justify-content:center;padding:0 110px;box-sizing:border-box}}
img{{width:820px;display:block}}
p{{margin:46px 0 0 0;font:300 34px/1.3 Commissioner,sans-serif;color:#a3aed9;letter-spacing:.01em}}
</style></head><body><img src="{lockup}"><p>An independent game studio.</p></body></html>"""
shoot(og, site / "og-image.png", 1200, 630, transparent=False)
print("ok")
