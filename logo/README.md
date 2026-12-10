# Teleios Interactive logo

The mark is a τ followed by a full stop. In Greek the full stop is called *τελεία* (teleia), from the same word as the studio's name: it is the mark that completes a sentence. The τ is the GFS Didot letter used in the site's display type. The point is brass.

## Files

| File | Use |
| --- | --- |
| `svg/mark-*.svg` | The τ. on its own: avatars, stamps, small spaces |
| `svg/lockup-*.svg` | Mark and name on one line: site headers, documents, most uses |
| `svg/lockup-stacked-*.svg` | Mark above the name on two lines: square or tall spaces |
| `svg/wordmark-*.svg` | The name alone, where the mark already appears nearby |
| `png/` | The same files as transparent PNGs, for tools that won't take SVG. `avatar-1024.png` is the square profile image for GitHub, Steam and social accounts. `google-workspace-logo.png` is the 320×132 organisation logo for Google Workspace, on lapis so it shows in light and dark themes |

Each design comes in three colourways:

- `on-dark`: stone τ and brass point. Use on lapis or any dark background.
- `on-light`: lapis τ and brass point. Use on white, stone or paper.
- `mono`: one colour, taken from the surrounding text (`currentColor`). Use it for single-colour printing, embossing and laser cutting, or wherever brass would clash.

The site's icons live at the project root: `favicon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` and `og-image.png`, the 1200×630 link preview.

## Colours

| Name | Hex | Role |
| --- | --- | --- |
| Lapis | `#22306B` | Ground |
| Stone | `#E4E7EF` | τ and name on dark |
| Brass | `#C9A44C` | The point, and only the point |

## Rules

- **Clear space:** keep a margin of at least twice the point's diameter on every side. That is about 40% of the mark's height.
- **Minimum size:** keep the mark at least 20px tall and the one-line lockup at least 140px wide. Below that, use `favicon.svg`. It has a slightly larger point drawn for 16–32px.
- **The point is always brass**, or the same colour as the τ in `mono`. Don't make the τ brass.
- Don't redraw the name in a live font. The SVGs are outlined GFS Didot with tightened word spacing, and live text won't match.
- Don't rotate, stretch, outline or add effects to the logo. Don't put it on a busy image without a solid panel behind it.

## Rebuilding

`source/build_svgs.py` generates every SVG from the GFS Didot font file (SIL Open Font License, from Google Fonts). `source/render_pngs.py` rasterises them with headless Edge and Pillow. Both need `fonttools`, `uharfbuzz` and `pillow`:

```
python source/build_svgs.py GFSDidot-Regular.ttf out
python source/render_pngs.py out
```

Then copy `out/logo/*` into this folder, and `out/site/*` (without `src/`) to the project root.

Earlier rounds of exploration are in `explorations/`.
