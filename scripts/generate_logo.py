"""Generate the zd-support "Cadre" logo files, with the wordmark outlined.

FONT_DIR must hold JetBrainsMono-Bold.ttf and JetBrainsMono-Regular.ttf from
https://github.com/JetBrains/JetBrainsMono (v2.304, SIL OFL 1.1).

    uv run --no-project --with fonttools==4.55.3 python scripts/generate_logo.py FONT_DIR assets/logo
    resvg assets/logo/icon.svg assets/logo/icon.png
    resvg assets/logo/social-preview.svg assets/logo/social-preview.png
"""

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# Catppuccin Latte / Mocha.
LIGHT = {"ink": "#4c4f69", "muted": "#6c6f85", "accent": "#179299", "bg": "#eff1f5"}
DARK = {"ink": "#cdd6f4", "muted": "#a6adc8", "accent": "#94e2d5", "bg": "#1e1e2e"}


def mark(ink, accent, x=0.0, y=0.0, scale=1.0):
    """The Cadre mark on a 64x64 grid: a terminal-frame speech bubble holding `>_`."""
    return (
        f'<g transform="translate({x:g} {y:g}) scale({scale:g})" fill="none" '
        f'stroke-linejoin="miter" stroke-width="5">'
        f'<path d="M9 9H55V43H25L15 54V43H9Z" stroke="{ink}"/>'
        f'<path d="M19 19L27 26L19 33M32 33H44" stroke="{accent}" stroke-linecap="square"/>'
        "</g>"
    )


def text_path(font, text, size, x, baseline):
    """Outline `text` as one SVG path; returns (path_d, advance_width)."""
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    cursor = x
    for char in text:
        name = cmap[ord(char)]
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, baseline)))
        cursor += glyphs[name].width * scale
    return pen.getCommands(), cursor - x


bold = TTFont(FONT_DIR / "JetBrainsMono-Bold.ttf")
regular = TTFont(FONT_DIR / "JetBrainsMono-Regular.ttf")


def wordmark(colors, x, baseline, size):
    zd, width_zd = text_path(bold, "zd", size, x, baseline)
    rest, width_rest = text_path(bold, "-support", size, x + width_zd, baseline)
    svg = f'<path d="{zd}" fill="{colors["ink"]}"/><path d="{rest}" fill="{colors["muted"]}"/>'
    return svg, width_zd + width_rest


def write(name, width, height, body, title="zd-support"):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
        f'width="{width:g}" height="{height:g}" role="img" aria-label="{title}">'
        f"<title>{title}</title>{body}</svg>\n"
    )


# 1. Mark alone, following the viewer's light/dark preference.
write(
    "mark.svg",
    64,
    64,
    "<style>.i{stroke:%s}.a{stroke:%s}"
    "@media (prefers-color-scheme: dark){.i{stroke:%s}.a{stroke:%s}}</style>"
    '<g fill="none" stroke-linejoin="miter" stroke-width="5">'
    '<path class="i" d="M9 9H55V43H25L15 54V43H9Z"/>'
    '<path class="a" d="M19 19L27 26L19 33M32 33H44" stroke-linecap="square"/></g>'
    % (LIGHT["ink"], LIGHT["accent"], DARK["ink"], DARK["accent"]),
)

# 2. Horizontal lockups for light and dark backgrounds (README header).
for variant, colors in (("light", LIGHT), ("dark", DARK)):
    words, width = wordmark(colors, 78, 38, 40)
    write(
        f"logo-{variant}.svg",
        round(78 + width + 2),
        64,
        mark(colors["ink"], colors["accent"]) + words,
    )

# 3. App icon / avatar: mark on a rounded Mocha tile.
write(
    "icon.svg",
    512,
    512,
    f'<rect width="512" height="512" rx="112" fill="{DARK["bg"]}"/>'
    + mark(DARK["ink"], DARK["accent"], x=64, y=72, scale=6),
)

# 4. GitHub social preview (1280x640): the lockup scaled x3, tagline below.
S = 3
_, word_width = wordmark(DARK, 0, 0, 40 * S)
left = (1280 - (78 * S + word_width)) / 2
top = 150
words, _ = wordmark(DARK, left + 78 * S, top + 38 * S, 40 * S)
TAGLINE = "Les tickets du support OUTSCALE, depuis le terminal."
_, tag_width = text_path(regular, TAGLINE, 34, 0, 0)
tagline, _ = text_path(regular, TAGLINE, 34, (1280 - tag_width) / 2, 440)
write(
    "social-preview.svg",
    1280,
    640,
    f'<rect width="1280" height="640" fill="{DARK["bg"]}"/>'
    + mark(DARK["ink"], DARK["accent"], x=left, y=top, scale=S)
    + words
    + f'<path d="{tagline}" fill="{DARK["muted"]}"/>',
)
print("\n".join(sorted(p.name for p in OUT.iterdir())))
