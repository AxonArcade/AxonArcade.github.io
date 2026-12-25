"""Draws the Google Play developer page header image for Axon Arcade.

Play only takes a still image (4096 x 2304, JPEG or 24-bit PNG, no
transparency), so the motion is drawn in: Cat Nap leads, in its cozy room,
with its logo and sleepy cats, its phone in front of a fan of three; Swipe
Mania's phone sits behind on the left with cards flying off it in colour
trails, Wordzi's on the right with letter tiles tumbling out of it.

Play crops the edges differently on each screen, so the logo and phones stay
inside SAFE (the box Cat Nap's own header keeps its key art in); cats, cards,
tiles and sparkles that spill past it are decoration and can be cut.

    python tools/make_play_header.py

Reads the Cat Nap and Wordzi projects next to this repo (../catnap, ../wordzi).
Writes store/play-developer-header.png and .jpg. Needs Pillow and numpy.
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CATNAP = ROOT.parent / "catnap"
ROOM = CATNAP / "store/developer/header_4096x2304.png"
CATS = CATNAP / "assets/icons/big_cats"
FREDOKA = CATNAP / "assets/fonts/Fredoka.ttf"
NUNITO = CATNAP / "assets/fonts/Nunito.ttf"
SCREENS = {
    "catnap": CATNAP / "store/raw/screen_4.png",
    "swipe": ROOT / "assets/img/swipe-mania/menu.webp",
    "wordzi": ROOT / "assets/img/wordzi/game.webp",
}
OUT = ROOT / "store"

W, H = 4096, 2304
SAFE = (800, 610, 3296, 1694)
SS = 2

# The room: a vertical gradient (sampled from an empty column) with its
# furniture at the edges. The middle is wiped to the gradient and rebuilt.
BG_COLUMN = 3370
CLEAR = (260, 450, 3450, 1900)
LOGO_SRC = (680, 700, 2062, 1445)       # Cat Nap logo and tagline in the room art

BROWN = (122, 68, 38)
LILAC = (150, 120, 220)
SM = {"red": "#f0434a", "blue": "#3d8bff", "green": "#34c759", "yellow": "#ffd60a",
      "orange": "#ff8a1f", "purple": "#a35cff", "pink": "#ff6ec7", "cyan": "#3dd5ff"}
WZ = {"green": "#2fb36a", "yellow": "#f2a93b", "grey": "#5b6178", "tile": "#2a2f4a"}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fredoka(size, weight=700):
    f = ImageFont.truetype(str(FREDOKA), size)
    f.set_variation_by_axes([weight, 100])
    return f


def nunito(size, weight=800):
    f = ImageFont.truetype(str(NUNITO), size)
    f.set_variation_by_axes([weight])
    return f


def paste_centered(canvas, layer, centre):
    canvas.alpha_composite(layer, (int(centre[0] - layer.width / 2), int(centre[1] - layer.height / 2)))


def drop_shadow(canvas, layer, centre, offset, blur, opacity, colour=(80, 50, 140)):
    sh = Image.new("RGBA", layer.size, colour + (0,))
    sh.putalpha(layer.getchannel("A").point(lambda a: a * opacity))
    pad = int(blur * 3)
    big = Image.new("RGBA", (layer.width + pad * 2, layer.height + pad * 2), colour + (0,))
    big.alpha_composite(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    paste_centered(canvas, big, (centre[0] + offset[0], centre[1] + offset[1]))


# ---------- Room ----------

def room():
    a = np.asarray(Image.open(ROOM).convert("RGB")).astype(np.float32)
    assert a.shape[:2] == (H, W), a.shape
    bg = a[:, BG_COLUMN].copy()
    x0, y0, x1, y1 = CLEAR
    out = a.copy()
    out[y0:y1, x0:x1] = bg[y0:y1, None, :]
    return out, bg


def place_logo(a, bg, scale, centre):
    """Scale the logo and tagline from the room art and put them back on the
    gradient: what differs from the old row's gradient is carried over onto
    the new row's, so there is no box around them."""
    x0, y0, x1, y1 = LOGO_SRC
    crop = a_src[y0:y1, x0:x1] - bg[y0:y1, None, :]
    w, h = int((x1 - x0) * scale), int((y1 - y0) * scale)
    chans = [np.asarray(Image.fromarray(crop[..., c]).resize((w, h), Image.LANCZOS)) for c in range(3)]
    delta = np.stack(chans, -1)
    left, top = int(centre[0] - w / 2), int(centre[1] - h / 2)
    a[top:top + h, left:left + w] = bg[top:top + h, None, :] + delta
    return (left, top, left + w, top + h)


# ---------- Phones ----------

def phone(screen_path, screen_w, angle):
    """A dark phone with rounded corners showing a screenshot, rotated."""
    shot = Image.open(screen_path).convert("RGB")
    sw = screen_w * SS
    sh = int(sw * 16 / 9)
    shot = shot.resize((sw, sh), Image.LANCZOS)
    bez = int(sw * 0.045)
    pw, ph = sw + bez * 2, sh + bez * 2
    layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), int(pw * 0.12), fill=(34, 26, 52, 255))
    d.rounded_rectangle((bez // 3, bez // 3, pw - 1 - bez // 3, ph - 1 - bez // 3), int(pw * 0.11),
                        outline=(70, 58, 100, 255), width=max(2, bez // 5))
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), int(sw * 0.09), fill=255)
    layer.paste(shot, (bez, bez), mask)
    # A soft diagonal sheen across the glass.
    sheen = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(sheen).polygon([(pw * 0.55, 0), (pw * 0.85, 0), (pw * 0.25, ph), (-pw * 0.05, ph)], fill=26)
    sheen = Image.composite(sheen, Image.new("L", (pw, ph), 0), layer.getchannel("A"))
    white = Image.new("RGBA", (pw, ph), (255, 255, 255, 0))
    white.putalpha(sheen)
    layer.alpha_composite(white)
    layer = layer.resize((pw // SS, ph // SS), Image.LANCZOS)
    return layer.rotate(angle, resample=Image.BICUBIC, expand=True)


# ---------- Characters ----------

def cat(name, width, angle=0, flip=False):
    im = Image.open(CATS / f"{name}.png").convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else im


def put_cat(canvas, name, width, centre, angle=0, flip=False):
    c = cat(name, width, angle, flip)
    drop_shadow(canvas, c, centre, (0, 18), 16, 0.28)
    paste_centered(canvas, c, centre)


def zzz(canvas, start, size, angle=-18):
    """Three z's rising up and to the right, each bigger and paler."""
    x, y = start
    for k in range(3):
        s = int(size * (1 + 0.35 * k))
        f = fredoka(s)
        layer = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((s, s), "z", font=f, fill=LILAC + (int(255 * (1 - 0.18 * k)),),
                                   anchor="mm", stroke_width=max(3, s // 12), stroke_fill=(255, 255, 255, 230))
        paste_centered(canvas, layer.rotate(angle, resample=Image.BICUBIC), (x, y))
        x += s * 0.75
        y -= s * 0.8


# ---------- Motion ----------

def trail(canvas, points, colours, width, spacing, fade_to_start=True):
    """Parallel colour trails along a quadratic curve, fading towards its start."""
    (x0, y0), (cx, cy), (x1, y1) = points
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    for i, c in enumerate(colours):
        off = (i - (len(colours) - 1) / 2) * spacing
        steps = 220
        for s in range(steps + 1):
            u = s / steps
            px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u ** 2 * x1 + nx * off
            py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u ** 2 * y1 + ny * off
            a = int(235 * (u if fade_to_start else 1 - u) ** 1.7)
            r = width / 2
            d.ellipse((px - r, py - r, px + r, py + r), fill=rgb(c) + (a,))
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1.2)))


def swipe_card(text, size, fill, ink="#ffffff", outline=None):
    s = size * SS
    pad = int(s * 0.2)
    layer = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = int(s * 0.17)
    for k, shade in ((2, (40, 34, 96)), (1, (58, 48, 128))):
        inset, drop = int(s * 0.04 * k), int(s * 0.045 * k)
        d.rounded_rectangle((pad + inset, pad + drop, pad + s - inset, pad + s + drop - inset // 2), r, fill=shade + (255,))
    d.rounded_rectangle((pad, pad, pad + s, pad + s), r, fill=rgb(fill) + (255,))
    longest = max(text.split("\n"), key=len)
    fs = int(s * min(0.30, 1.45 / max(len(longest), 1)))
    stroke = int(fs * 0.08) if outline else 0
    d.multiline_text((pad + s / 2, pad + s / 2), text, font=fredoka(fs), fill=rgb(ink) + (255,), anchor="mm",
                     align="center", spacing=int(fs * 0.05), stroke_width=stroke,
                     stroke_fill=rgb(outline) + (255,) if outline else None)
    return layer.resize((layer.width // SS, layer.height // SS), Image.LANCZOS)


def word_tile(letter, size, fill):
    s = size * SS
    layer = Image.new("RGBA", (int(s * 1.2), int(s * 1.25)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = int(s * 0.16)
    ox = int(s * 0.1)
    d.rounded_rectangle((ox, int(s * 0.09), ox + s, s + int(s * 0.09)), r, fill=tuple(int(v * 0.72) for v in rgb(fill)) + (255,))
    d.rounded_rectangle((ox, 0, ox + s, s), r, fill=rgb(fill) + (255,))
    d.text((ox + s / 2, s / 2), letter, font=fredoka(int(s * 0.62)), fill=(255, 255, 255, 255), anchor="mm")
    return layer.resize((layer.width // SS, layer.height // SS), Image.LANCZOS)


def flying(canvas, layer, centre, angle, direction, ghosts=3, step=0.3):
    """A flying object with fading after-images behind it (direction: unit
    vector it travels along), and a soft shadow."""
    obj = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    dx, dy = direction
    dist = max(obj.width, obj.height) * step
    blurred = obj.filter(ImageFilter.GaussianBlur(max(obj.width, obj.height) * 0.035))
    for g in range(ghosts, 0, -1):
        ghost = blurred.copy()
        ghost.putalpha(ghost.getchannel("A").point(lambda a, g=g: a * 0.32 / (g + 0.6)))
        paste_centered(canvas, ghost, (centre[0] - dx * dist * g, centre[1] - dy * dist * g))
    drop_shadow(canvas, obj, centre, (0, int(obj.height * 0.07)), obj.height * 0.06, 0.4)
    paste_centered(canvas, obj, centre)


def speed_lines(canvas, start, direction, count, length, gap, colour, width=10):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    dx, dy = direction
    nx, ny = -dy, dx
    for i in range(count):
        off = (i - (count - 1) / 2) * gap
        ln = length * (0.6 + 0.4 * ((i * 7) % 3) / 2)
        sx, sy = start[0] + nx * off, start[1] + ny * off
        d.line((sx, sy, sx - dx * ln, sy - dy * ln), fill=colour + (170,), width=width)
        for p in ((sx, sy), (sx - dx * ln, sy - dy * ln)):
            d.ellipse((p[0] - width / 2, p[1] - width / 2, p[0] + width / 2, p[1] + width / 2), fill=colour + (170,))
    canvas.alpha_composite(layer)


def sparkle(canvas, centre, radius, colour, opacity=1.0):
    R = radius * SS
    layer = Image.new("RGBA", (R * 2 + 4, R * 2 + 4), (0, 0, 0, 0))
    pts = []
    for i in range(240):
        t = 2 * math.pi * i / 240
        c, s = math.cos(t), math.sin(t)
        pts.append((R + 2 + R * math.copysign(abs(c) ** 3.2, c), R + 2 + R * math.copysign(abs(s) ** 3.2, s)))
    ImageDraw.Draw(layer).polygon(pts, fill=rgb(colour) + (int(255 * opacity),))
    layer = layer.resize((layer.width // SS, layer.height // SS), Image.LANCZOS)
    paste_centered(canvas, layer.filter(ImageFilter.GaussianBlur(radius * 0.3)), centre)
    paste_centered(canvas, layer, centre)


def yarn(size):
    s = size * SS
    layer = Image.new("RGBA", (s + 8, s + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = (s + 8) / 2
    base, line = (172, 150, 232), (120, 96, 200)
    d.ellipse((4, 4, s + 4, s + 4), fill=base + (255,), outline=(92, 60, 40, 255), width=int(s * 0.04))
    for k, (a0, a1) in enumerate(((200, 340), (150, 290), (20, 160), (230, 20))):
        r = s * (0.36 - 0.05 * k)
        off = (k - 1.5) * s * 0.08
        d.arc((c - r + off, c - r - off, c + r + off, c + r - off), a0, a1, fill=line + (255,), width=int(s * 0.035))
    return layer.resize((layer.width // SS, layer.height // SS), Image.LANCZOS)


def main():
    global a_src
    a_src, _ = None, None
    a_src = np.asarray(Image.open(ROOM).convert("RGB")).astype(np.float32)
    a, bg = room()
    logo_box = place_logo(a, bg, 0.70, (1232, 905))
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

    # Phones: Swipe Mania and Wordzi tilted behind, Cat Nap in front.
    left = phone(SCREENS["swipe"], 470, 11)
    right = phone(SCREENS["wordzi"], 470, -11)
    front = phone(SCREENS["catnap"], 560, -2)
    pos_l, pos_r, pos_f = (2045, 1190), (3035, 1190), (2540, 1150)

    drop_shadow(img, left, pos_l, (0, 30), 30, 0.45)
    paste_centered(img, left, pos_l)
    drop_shadow(img, right, pos_r, (0, 30), 30, 0.45)
    paste_centered(img, right, pos_r)

    # Swipe Mania: cards flung up off its phone, trailing colour.
    trail(img, ((1990, 860), (1930, 660), (1830, 560)), [SM["yellow"], SM["orange"], SM["green"], SM["cyan"]], 26, 40)
    trail(img, ((2160, 820), (2220, 560), (2310, 430)), [SM["pink"], SM["purple"], SM["blue"]], 24, 36)

    flying(img, swipe_card("NOT\nRED", 250, SM["purple"]), (1790, 520), 16, (-0.5, -0.86))
    flying(img, swipe_card("PINK", 210, SM["blue"], ink=SM["yellow"], outline="#111111"), (2330, 390), -14, (0.4, -0.92))

    for letter, fill, centre, angle, size in (("W", WZ["green"], (3330, 560), -16, 200),
                                              ("O", WZ["yellow"], (3530, 820), 12, 170),
                                              ("R", WZ["grey"], (2840, 420), 10, 150),
                                              ("D", WZ["green"], (3690, 470), -24, 140)):
        d = (centre[0] - 3035, centre[1] - 1100)
        n = math.hypot(*d)
        flying(img, word_tile(letter, size, fill), centre, angle, (d[0] / n, d[1] / n))

    drop_shadow(img, front, pos_f, (0, 40), 38, 0.5)
    paste_centered(img, front, pos_f)

    # Cats: one stretched out on the front phone, others napping around.
    put_cat(img, "gray_tabby-stretch", 560, (2560, 1690), angle=0)
    put_cat(img, "white-loaf", 380, (3330, 1640), flip=True)
    put_cat(img, "siamese-curl", 420, (1720, 1650))

    # Under the logo: the orange tabby chasing a rolling ball of yarn.
    put_cat(img, "orange_tabby-curl", 460, (1010, 1460))
    put_cat(img, "black-loaf", 330, (1440, 1440), flip=True)
    zzz(img, (1150, 1290), 44)
    ball = yarn(150).rotate(-35, resample=Image.BICUBIC, expand=True)
    speed_lines(img, (1270, 1650), (1, 0), 3, 210, 38, (176, 150, 232), width=12)
    drop_shadow(img, ball, (1345, 1640), (0, 14), 10, 0.3)
    paste_centered(img, ball, (1345, 1640))

    for centre, r, c, o in [((1680, 760), 46, "#ffd60a", 1), ((2250, 640), 34, "#ffffff", 1),
                            ((2930, 700), 40, "#ffd60a", 1), 
                            ((850, 1240), 36, "#ffd60a", 0.9),
                            ((2700, 560), 26, "#ffffff", 0.85), ((3600, 1100), 34, "#ffd60a", 0.9),
                            ((1560, 470), 30, "#ffffff", 0.8), ((3900, 700), 40, "#ffffff", 0.8),
                            ((620, 820), 34, "#ffffff", 0.8)]:
        sparkle(img, centre, r, c, o)

    print("logo box", logo_box, "safe", SAFE)
    OUT.mkdir(exist_ok=True)
    final = img.convert("RGB")
    final.save(OUT / "play-developer-header.png", optimize=True)
    final.save(OUT / "play-developer-header.jpg", quality=90, optimize=True, progressive=True)
    print("wrote", OUT / "play-developer-header.png", "and .jpg")


if __name__ == "__main__":
    main()
