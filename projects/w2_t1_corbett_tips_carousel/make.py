"""Tue 1 Dec (replaces W2-T1 today: Isha's week-2 takes haven't arrived) · @travelwithisha · Carousel 8 slides 1080x1350 ·
"Planning your first Jim Corbett safari? Read this first." Practical, save-worthy, in Isha's voice; CTA to the LAF safari.
Isha's style: Anton two-tone headlines (white + marigold), Poppins body, her own photos only, text in the 4:5 safe area.
Facts kept to what sources agree on: zone names; most zones closed ~15 Jun-15 Nov, Jhirna + Dhela open all year;
book on the official Corbett Tiger Reserve site (corbettonline.uk.gov.in); gharials in the Ramganga; alarm calls.
Usage: python make.py -> out/slide_1..8.png + out/carousel.pdf + out/contact_sheet.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
import numpy as np
P = Path(__file__).resolve().parent; ROOT = P.parent.parent; F = ROOT / "fonts"
L1, T1 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_t1_7years/broll/isha"
W, H, M = 1080, 1350, 72
MARI, WHITE = (246, 196, 69), (255, 255, 255)
f = lambda n, s: ImageFont.truetype(str(F / n), s)
ANTON, BODY, BODYB, ARROW = "Anton-Regular.ttf", "Poppins-Medium.ttf", "Poppins-SemiBold.ttf", "InterDisplay-SemiBold.ttf"

# v3 (Isha's voice notes 1 Dec): real full-bleed photos (no blurred background); text placed on empty parts of the
# photo; every animal whole and never under text. Enforced by lib/carousel_layout.check() at build time.
import sys; sys.path.insert(0, str(ROOT / "projects/lib")); import carousel_layout as CL
L3 = ROOT / "projects/w1_l3_pov/broll"
# (photo, text side, lift, number, headline, body)
SLIDES = [
    (L1 / "tiger_road.jpg", "top", None, "cover", None, None),
    (L1 / "misty_tiger.jpg", "top", None, "01", "IT'S NOT ONE PARK.",
     "Corbett is split into safari zones: Dhikala, Bijrani, Jhirna, Dhela, Durga Devi and more. Each one feels like a different jungle."),
    (L1 / "kingfisher_moss.jpg", "top", (1.45, 1.6), "02", "BOOK EARLY.",
     "Jeep permits per zone are limited and go fast. Book only on the official site: corbettonline.uk.gov.in"),
    (L3 / "dawn_src.jpg", "top", (1.1, 1.1), "03", "CHECK THE SEASON.",
     "Most zones close for the monsoon, mid-June to mid-November. Jhirna and Dhela stay open all year."),
    (T1 / "duck.jpg", "bottom", (1.1, 1.05), "04", "PACK FOR A COLD JEEP.",
     "Winter mornings in an open jeep are freezing. Layers, cap, gloves, a scarf for the dust."),
    (T1 / "littlebird.jpg", "bottom", None, "05", "LOOK BEYOND THE TIGER.",
     "Hundreds of kinds of birds, elephants, deer, even gharials in the Ramganga river."),
    (T1 / "mongoose.jpg", "top", None, "06", "LISTEN.",
     "A barking deer's alarm call often means a tiger or leopard is close. Engine off. Stay quiet. Wait."),
    (L1 / "tiger_lookup.jpg", "top", None, "cta", None, None),
]

def cover_crop(im, fx, fy):
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(int(im.width * fx - W / 2), 0), im.width - W); y = min(max(int(im.height * fy - H / 2), 0), im.height - H)
    return im.crop((x, y, x + W, y + H))

def gradient(img, where, strength, span):
    a = np.zeros((H, 1), np.float32); n = int(H * span); ramp = np.linspace(0, 1, n) ** 1.6 * strength
    if where == "bottom": a[H - n:, 0] = ramp
    else: a[:n, 0] = ramp[::-1]
    return Image.fromarray((np.asarray(img).astype(np.float32) * (1 - a[..., None])).clip(0, 255).astype(np.uint8))

def wrap(d, text, font, maxw):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: line = t
        else: out.append(line); line = w
    return out + [line]

def footer(d, k, n, right=False):
    fs = f(BODYB, 28); out = []
    x = W - M
    if right:   # animal reaches the bottom-left corner: keep only the page number (bottom-right, clear of it)
        pass
    else:
        d.text((M, H - 64), "@travelwithisha", font=fs, fill=WHITE); out.append(d.textbbox((M, H - 64), "@travelwithisha", font=fs))
    if k < n: d.text((x, H - 68), "→", font=f(ARROW, 30), fill=WHITE, anchor="ra"); out.append(d.textbbox((x, H - 68), "→", font=f(ARROW, 30), anchor="ra")); x -= 52
    d.text((x, H - 64), f"{k}/{n}", font=fs, fill=WHITE, anchor="ra"); out.append(d.textbbox((x, H - 64), f"{k}/{n}", font=fs, anchor="ra"))
    return out

def stack(d, y, lines):
    for txt, col, size in lines:
        d.text((M, y), txt, font=f(ANTON, size), fill=col); y += int(size * 1.05)
    return y

def slide(k, spec):
    path, side, lift, num, head, body = spec
    im, animal = CL.place(path, side, lift)
    boxes = []
    def T(xy, txt, font, fill, **kw):
        d.text(xy, txt, font=font, fill=fill, **kw); boxes.append(d.textbbox(xy, txt, font=font, **kw))
    lines = []                                   # (text, font, colour, gap after)
    if num == "cover":
        lines = [("SAVE THIS FOR YOUR TRIP", f(BODYB, 26), MARI, 6), ("PLANNING YOUR FIRST", f(ANTON, 62), WHITE, 0),
                 ("JIM CORBETT SAFARI?", f(ANTON, 84), MARI, 0)]
    elif num == "cta":
        lines = [("WANT TO GO WITH ME?", f(ANTON, 80), MARI, 10), ("Comment SAFARI for the details.", f(BODY, 32), WHITE, 0)]
    else:
        hs = 92 if len(head) <= 18 else 78
        lines = [(num + "  " + head, f(ANTON, hs), WHITE, 14)]
        dd = ImageDraw.Draw(im)
        lines += [(l, f(BODY, 36), WHITE, 8) for l in wrap(dd, body, f(BODY, 36), W - 2 * M)]
    heights = [ImageDraw.Draw(im).textbbox((0, 0), t, font=fo)[3] + g for t, fo, c, g in lines]
    total = sum(heights)
    y = 50 if side == "top" else H - 110 - total
    im = CL.shade(im, side, total + 80); d = ImageDraw.Draw(im)
    for (t, fo, c, g), hgt in zip(lines, heights):
        if num not in ("cover", "cta") and t.startswith(num + "  "):       # two-tone: number marigold, headline white
            T((M, y), num, fo, MARI); T((M + d.textlength(num + "  ", font=fo), y), t[len(num) + 2:], fo, WHITE)
        elif t.endswith("→"):
            T((M, y), t[:-1].rstrip(), fo, c); T((M + d.textlength(t[:-1].rstrip() + "  ", font=fo), y - 4), "→", f(ARROW, 34), c)
        else:
            T((M, y), t, fo, c)
        y += hgt
    return im, animal, boxes

if __name__ == "__main__":
    imgs = []
    for k, spec in enumerate(SLIDES, 1):
        im, animal, boxes = slide(k, spec)
        if k > 1:
            right = animal is not None and animal[0] < 340 and animal[3] > H - 90
            boxes += footer(ImageDraw.Draw(im), k, len(SLIDES), right)
        else:
            d = ImageDraw.Draw(im); fo = f(BODYB, 32); t = "read this first"
            x = W - M - d.textlength(t + "  ", font=fo) - 34
            d.text((x, H - 70), t, font=fo, fill=WHITE); boxes.append(d.textbbox((x, H - 70), t, font=fo))
            d.text((W - M, H - 74), "→", font=f(ARROW, 34), fill=WHITE, anchor="ra"); boxes.append(d.textbbox((W - M, H - 74), "→", font=f(ARROW, 34), anchor="ra"))
        CL.check(f"slide {k} ({spec[0].name})", animal, boxes)
        im.save(P / f"out/Corbett_tips_slide_{k}.png"); imgs.append(im)
    imgs[0].save(P / "out/Corbett_tips_carousel.pdf", save_all=True, append_images=imgs[1:], resolution=150)
    sheet = Image.new("RGB", (270 * 8, 338)); [sheet.paste(i.resize((270, 338)), (270 * j, 0)) for j, i in enumerate(imgs)]
    sheet.save(P / "out/contact_sheet.png"); print("8 slides + pdf")
