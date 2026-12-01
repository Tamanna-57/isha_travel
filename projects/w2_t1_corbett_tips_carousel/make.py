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

# v2 (Isha's feedback 1 Dec: no text on the animal, no animal cut off): every photo is shown WHOLE in the lower frame,
# the text sits in its own band at the top, the edges are filled with a blurred, darkened copy of the same photo.
# (photo, lift, number, headline, body)
SLIDES = [
    (L1 / "tiger_walk.jpg", None, "cover", None, None),
    (L1 / "misty_tiger.jpg", None, "01", "IT'S NOT ONE PARK.",
     "Corbett is split into safari zones: Dhikala, Bijrani, Jhirna, Dhela, Durga Devi and more. Each one feels like a different jungle."),
    (L1 / "kingfisher_moss.jpg", (1.45, 1.6), "02", "BOOK EARLY.",
     "Jeep permits per zone are limited and go fast. Book only on the official site: corbettonline.uk.gov.in"),
    (T1 / "kite.jpg", None, "03", "CHECK THE SEASON.",
     "Most zones close for the monsoon, mid-June to mid-November. Jhirna and Dhela stay open all year."),
    (L1 / "dholes.jpg", None, "04", "PACK FOR A COLD JEEP.",
     "Winter mornings in an open jeep are freezing. Layers, cap, gloves, a scarf for the dust."),
    (T1 / "kingfisher_fish.jpg", (1.3, 1.35), "05", "LOOK BEYOND THE TIGER.",
     "Hundreds of kinds of birds, elephants, deer, even gharials in the Ramganga river."),
    (L1 / "jackal.jpg", None, "06", "LISTEN.",
     "A barking deer's alarm call often means a tiger or leopard is close. Engine off. Stay quiet. Wait."),
    (L1 / "tiger_road.jpg", None, "cta", None, None),
]
BOX_TOP, BOX_BOT = 500, 1272          # whole-photo frame; text band above it, footer below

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

def footer(d, k, n):
    fs = f(BODYB, 28); d.text((M, H - 64), "@travelwithisha", font=fs, fill=WHITE)
    x = W - M
    if k < n: d.text((x, H - 68), "→", font=f(ARROW, 30), fill=WHITE, anchor="ra"); x -= 52
    d.text((x, H - 64), f"{k}/{n}", font=fs, fill=WHITE, anchor="ra")

def stack(d, y, lines):
    for txt, col, size in lines:
        d.text((M, y), txt, font=f(ANTON, size), fill=col); y += int(size * 1.05)
    return y

def framed(im):
    """whole photo, contained in the frame; background = blurred dark cover-crop of the same photo"""
    from PIL import ImageFilter
    bg = cover_crop(im, 0.5, 0.5).filter(ImageFilter.GaussianBlur(40))
    bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.32).astype(np.uint8))
    bw, bh = W, BOX_BOT - BOX_TOP
    s = min(bw / im.width, bh / im.height); ph = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    bg.paste(ph, ((W - ph.width) // 2, BOX_TOP + (bh - ph.height) // 2))
    return bg

def slide(k, spec):
    path, lift, num, head, body = spec
    im = Image.open(path).convert("RGB")
    if lift: g, s = lift; im = im.point(lambda v: int(255 * (v / 255) ** (1 / g))); im = ImageEnhance.Color(im).enhance(s)
    im = framed(im); d = ImageDraw.Draw(im)
    if num == "cover":
        d.text((M, 70), "SAVE THIS FOR YOUR TRIP", font=f(BODYB, 30), fill=MARI)
        stack(d, 128, [("PLANNING YOUR FIRST", WHITE, 86), ("JIM CORBETT SAFARI?", MARI, 112)])
        d.text((M, 360), "read this first", font=f(BODYB, 32), fill=WHITE)
        d.text((M + d.textlength("read this first", font=f(BODYB, 32)) + 16, 356), "→", font=f(ARROW, 34), fill=WHITE)
        return im
    if num == "cta":
        y = stack(d, 70, [("WANT TO GO", WHITE, 104), ("WITH ME?", MARI, 120)]) + 30
        for line in wrap(d, "I'm going to Corbett with @lostandfree this season. Comment SAFARI and I'll send you the details.", f(BODY, 34), W - 2 * M):
            d.text((M, y), line, font=f(BODY, 34), fill=WHITE); y += 48
        return im
    hs = 92 if len(head) <= 18 else 78
    d.text((M, 70), num, font=f(ANTON, hs), fill=MARI)
    d.text((M + d.textlength(num + "  ", font=f(ANTON, hs)), 70), head, font=f(ANTON, hs), fill=WHITE)
    y = 70 + int(hs * 1.12) + 18
    for line in wrap(d, body, f(BODY, 36), W - 2 * M):
        d.text((M, y), line, font=f(BODY, 36), fill=WHITE); y += 50
    assert y < BOX_TOP - 10, (k, y)
    return im

if __name__ == "__main__":
    imgs = []
    for k, spec in enumerate(SLIDES, 1):
        im = slide(k, spec)
        if k > 1: footer(ImageDraw.Draw(im), k, len(SLIDES))
        im.save(P / f"out/Corbett_tips_slide_{k}.png"); imgs.append(im)
    imgs[0].save(P / "out/Corbett_tips_carousel.pdf", save_all=True, append_images=imgs[1:], resolution=150)
    sheet = Image.new("RGB", (270 * 8, 338)); [sheet.paste(i.resize((270, 338)), (270 * j, 0)) for j, i in enumerate(imgs)]
    sheet.save(P / "out/contact_sheet.png"); print("8 slides + pdf")
