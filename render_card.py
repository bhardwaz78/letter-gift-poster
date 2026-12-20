"""Render a Letter Gift card (parchment, serif + script headline, paper note, wax seal)."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import config

FD = Path("assets/fonts")
SERIF = FD / "Cormorant-Medium.ttf"
SERIF_IT = FD / "Cormorant-MediumItalic.ttf"
SERIF_SB = FD / "Cormorant-SemiBold.ttf"
SCRIPT = FD / "GreatVibes.ttf"
HAND = FD / "Caveat-Medium.ttf"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(path, size):
    return ImageFont.truetype(str(path), size)


def tracked(d, xy, text, f, fill, spacing):
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = xy[0] - total / 2
    for c, w in zip(text, widths):
        d.text((x, xy[1]), c, font=f, fill=fill, anchor="ls")
        x += w + spacing


def wrap(d, text, f, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shadow_paste(base, layer, pos, blur=22, offset=(0, 16), opacity=70):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(layer.getchannel("A").point(lambda a: int(a * opacity / 255)))
    pad = blur * 3
    big = Image.new("RGBA", (layer.width + pad * 2, layer.height + pad * 2), (0, 0, 0, 0))
    big.paste(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    tint = Image.new("RGBA", big.size, (80, 40, 40, 0))
    tint.putalpha(big.getchannel("A"))
    base.paste(tint, (int(pos[0] - pad + offset[0]), int(pos[1] - pad + offset[1])), tint)
    base.paste(layer, (int(pos[0]), int(pos[1])), layer)


def wax_seal(size=170, seed=7):
    S = 4
    n = size * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    cx = cy = n / 2
    pts = []
    for i in range(90):
        a = 2 * math.pi * i / 90
        r = n * 0.46 * (1 + 0.035 * math.sin(7 * a) + rnd.uniform(-0.012, 0.012))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=rgb(config.WAX))
    r1 = n * 0.33
    d.ellipse([cx - r1, cy - r1, cx + r1, cy + r1], outline=(255, 235, 225, 150), width=int(n * 0.012))
    f = ImageFont.truetype(str(SCRIPT), int(n * 0.36))
    d.text((cx, cy + n * 0.02), "LG", font=f, fill=(255, 238, 228, 235), anchor="mm")
    return img.resize((size, size), Image.LANCZOS)


def render(data, out_path):
    W, H = config.WIDTH, config.HEIGHT
    ink, burg = rgb(config.INK), rgb(config.BURGUNDY)

    img = Image.new("RGBA", (W, H), rgb(config.PARCHMENT) + (255,))
    d = ImageDraw.Draw(img)

    tracked(d, (W / 2, 100), config.BRAND_LABEL, font(SERIF_SB, 30), burg, 14)

    y = 215
    pre_f, post_f = font(SERIF, 78), font(SERIF, 78)
    if data.get("pre"):
        d.text((W / 2, y), data["pre"], font=pre_f, fill=ink, anchor="ms")
        y += 20
    emph_size = 140
    emph_f = font(SCRIPT, emph_size)
    while d.textlength(data["emph"], font=emph_f) > W - 160 and emph_size > 70:
        emph_size -= 6
        emph_f = font(SCRIPT, emph_size)
    y += emph_size * 0.85
    d.text((W / 2, y), data["emph"], font=emph_f, fill=burg, anchor="ms")
    if data.get("post"):
        y += 118
        for ln in wrap(d, data["post"], post_f, W - 160):
            d.text((W / 2, y), ln, font=post_f, fill=ink, anchor="ms")
            y += 88
        y -= 88
    headline_bottom = int(y)

    body_f_size = 46
    inner_w = 620
    greet_f = font(SCRIPT, 66)
    while True:
        body_f = font(HAND, body_f_size)
        lines = [wrap(d, para, body_f, inner_w) for para in data["body"]]
        n_lines = sum(len(p) for p in lines)
        lh = int(body_f_size * 1.32)
        gap = int(body_f_size * 0.45)
        body_h = n_lines * lh + gap * (len(lines) - 1)
        note_h = 70 + 80 + body_h + 40 + 60 + 70
        avail = (H - 150) - (headline_bottom + 70)
        if note_h <= avail or body_f_size <= 30:
            break
        body_f_size -= 2

    note_w = 800
    note_h = min(note_h, avail)
    pad_x = 90
    note = Image.new("RGBA", (note_w, note_h), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rounded_rectangle([0, 0, note_w - 1, note_h - 1], radius=6, fill=rgb(config.PAPER) + (255,))
    ny = 70
    nd.text((pad_x, ny + 40), data["greeting"], font=greet_f, fill=burg, anchor="ls")
    ny += 80
    for para in lines:
        for ln in para:
            ny += lh
            nd.text((pad_x, ny), ln, font=body_f, fill=ink, anchor="ls")
        ny += gap
    ny += 20
    nd.text((note_w - pad_x, ny + 40), data["signoff"], font=font(SERIF_IT, 44), fill=ink, anchor="rs")

    back = Image.new("RGBA", (note_w, note_h), rgb(config.BACK_SHEET) + (255,))
    back = back.rotate(-5, expand=True, resample=Image.BICUBIC)
    note_r = note.rotate(1.6, expand=True, resample=Image.BICUBIC)

    ny0 = headline_bottom + 70 + (avail - note_h) // 2
    cx = W // 2
    shadow_paste(img, back, (cx - back.width // 2 + 40, ny0 + (note_h - back.height) // 2 + 6), blur=14, offset=(0, 8), opacity=40)
    shadow_paste(img, note_r, (cx - note_r.width // 2, ny0 + (note_h - note_r.height) // 2))

    seal = wax_seal(170)
    shadow_paste(img, seal, (cx - note_r.width // 2 - 20, ny0 + (note_h + note_r.height) // 2 - 110), blur=10, offset=(0, 8), opacity=90)

    d = ImageDraw.Draw(img)
    foot_f = font(SERIF_IT, 36)
    d.text((100, H - 70), config.HANDLE, font=foot_f, fill=ink, anchor="ls")
    xr = W - 100
    ax1, ax0, ay = xr, xr - 52, H - 82
    d.line([(ax0, ay), (ax1, ay)], fill=burg, width=3)
    d.line([(ax1 - 14, ay - 11), (ax1, ay), (ax1 - 14, ay + 11)], fill=burg, width=3)
    d.text((ax0 - 18, H - 70), config.FOOTER_CTA, font=foot_f, fill=burg, anchor="rs")

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, "JPEG", quality=95)
    return out_path
