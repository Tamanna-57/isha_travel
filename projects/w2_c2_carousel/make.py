"""W2-C2 · Wed 2 Dec · @lostandfree x @travelwithisha · Carousel 8 slides 1080x1350 · "Corbett, unfiltered" 2/3.
Design: Lost & Free editorial (gold serif headlines, white body); Anton only on the cover (ties the series together).
v3 (Isha's voice notes, 1 Dec): real full-bleed photos, no blurred backgrounds; text sits on empty parts of each photo;
every animal is whole and never under text. Enforced at build time by projects/lib/carousel_layout.check().
Slide 8 keeps the nightjar whole on its own black edges (Isha's earlier note). Only Isha's own photos.
Usage: python make.py  -> out/W2-C2_slide_1..8.png + out/W2-C2_carousel.pdf"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parent; ROOT = P.parent.parent; F = ROOT / "fonts"
sys.path.insert(0, str(ROOT / "projects/lib")); import carousel_layout as CL
L1, T1, L3 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_t1_7years/broll/isha", ROOT / "projects/w1_l3_pov/broll"
W, H, M = 1080, 1350, 72
GOLD, MARI, WHITE = (222, 184, 98), (246, 196, 69), (255, 255, 255)
f = lambda n, s: ImageFont.truetype(str(F / n), s)
SERIF, BODY, BODYB, ANTON, ARROW = "PlayfairDisplay-Bold.ttf", "Poppins-Medium.ttf", "Poppins-SemiBold.ttf", "Anton-Regular.ttf", "InterDisplay-SemiBold.ttf"

# (photo, text side, lift, kicker, headline, body lines, note)
SLIDES = [
    (L1 / "tiger_lookup.jpg", "top", None, "cover", None, None, None),
    (L1 / "misty_tiger.jpg", "top", None, "THE GOOD NEWS", "3,682 tigers.",
     ["India counted 3,682 wild tigers in 2022,", "about three-quarters of the world's.", "That's real progress."], "Source: NTCA, Status of Tigers 2022"),
    (L1 / "tiger_road.jpg", "top", None, "BUT", "A tiger count is one number.", ["A forest is thousands of them."], None),
    (T1 / "duck.jpg", "bottom", (1.1, 1.05), "WHAT A HEALTHY FOREST NEEDS", "More than tigers.",
     ["•  Prey: deer, gaur, langur", "•  Grasslands and water", "•  Birds and small predators", "•  Corridors to other forests"], None),
    (L3 / "dawn_src.jpg", "top", (1.1, 1.1), "THE PRESSURES YOU DON'T SEE", "It's not just poaching.",
     ["•  Shrinking corridors", "•  Invasive weeds like lantana", "•  Roads through the forest", "•  Jeeps crowding one sighting"], None),
    (T1 / "mongoose.jpg", "top", None, "THE UNCOMFORTABLE PART", "More tigers, same forest",
     ["can mean more conflict with the", "villages at its edge."], None),
    (L1 / "kingfisher_moss.jpg", "top", (1.45, 1.6), "WHAT WE DO", "We watch the whole forest.",
     ["•  Small groups only", "•  We never chase or crowd a sighting.", "    We wait.", "•  Every sighting counts,", "    from kingfisher to dhole"], None),
    (T1 / "nightjar.jpg", "fit", None, None, None, None, None),
]

def footer(d, k, n, show_handle=True):
    fs = f(BODYB, 26); out = []
    if show_handle:
        t = "@lostandfree  ×  @travelwithisha"; d.text((M, H - 62), t, font=fs, fill=WHITE); out.append(d.textbbox((M, H - 62), t, font=fs))
    x = W - M
    if k < n:
        d.text((x, H - 66), "→", font=f(ARROW, 30), fill=WHITE, anchor="ra"); out.append(d.textbbox((x, H - 66), "→", font=f(ARROW, 30), anchor="ra")); x -= 52
    d.text((x, H - 62), f"{k}/{n}", font=fs, fill=WHITE, anchor="ra"); out.append(d.textbbox((x, H - 62), f"{k}/{n}", font=fs, anchor="ra"))
    return out

def nightjar_slide():
    im = Image.open(T1 / "nightjar.jpg").convert("RGB")
    canvas = Image.new("RGB", (W, H), (0, 0, 0)); s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS); canvas.paste(im, (0, 150))
    d = ImageDraw.Draw(canvas); y = 150 + im.height + 40
    d.text((M, y), "AND THE ONES YOU'D DRIVE RIGHT PAST", font=f(BODYB, 28), fill=GOLD); y += 70
    for line in ("Come for the tiger.", "Fall for the whole forest."): d.text((M, y), line, font=f(SERIF, 72), fill=GOLD); y += 86
    d.text((M, y + 24), "Save this  ·  Comment SAFARI for the link", font=f(BODY, 38), fill=WHITE)
    return canvas, None, []

def slide(k, spec):
    path, side, lift, kick, head, body, note = spec
    if side == "fit": return nightjar_slide()
    im, animal = CL.place(path, side, lift)
    if kick == "cover":
        lines = [("CORBETT, UNFILTERED  ·  2/3", f(BODYB, 26), MARI, 8), ("WE CELEBRATE TIGER NUMBERS.", f(ANTON, 54), WHITE, 0),
                 ("BUT IS THE FOREST OK?", f(ANTON, 68), MARI, 0)]
    else:
        hf = f(SERIF, 66 if len(head) < 26 else 58)
        lines = [(kick, f(BODYB, 26), GOLD, 6), (head, hf, GOLD, 14)] + [(b, f(BODY, 36), WHITE, 6) for b in body]
        if note: lines.append((note, f(BODY, 24), (235, 235, 235), 0))
    probe = ImageDraw.Draw(im)
    heights = [probe.textbbox((0, 0), t, font=fo)[3] + g for t, fo, c, g in lines]
    total = sum(heights); y = 40 if side == "top" else H - 110 - total
    im = CL.shade(im, side, total + 80); d = ImageDraw.Draw(im); boxes = []
    for (t, fo, c, g), hgt in zip(lines, heights):
        d.text((M, y), t, font=fo, fill=c); boxes.append(d.textbbox((M, y), t, font=fo)); y += hgt
    if kick == "cover":
        fo = f(BODYB, 30); t = "swipe"; x = W - M - d.textlength(t + "  ", font=fo) - 34
        d.text((x, H - 70), t, font=fo, fill=WHITE); boxes.append(d.textbbox((x, H - 70), t, font=fo))
        d.text((W - M, H - 74), "→", font=f(ARROW, 32), fill=WHITE, anchor="ra"); boxes.append(d.textbbox((W - M, H - 74), "→", font=f(ARROW, 32), anchor="ra"))
    return im, animal, boxes

if __name__ == "__main__":
    imgs = []
    for k, spec in enumerate(SLIDES, 1):
        im, animal, boxes = slide(k, spec)
        if k > 1:
            handle_ok = not (animal is not None and animal[0] < 640 and animal[3] > H - 90)
            boxes += footer(ImageDraw.Draw(im), k, len(SLIDES), handle_ok)
        CL.check(f"slide {k} ({spec[0].name})", animal, boxes)
        im.save(P / f"out/W2-C2_slide_{k}.png"); imgs.append(im)
    imgs[0].save(P / "out/W2-C2_carousel.pdf", save_all=True, append_images=imgs[1:], resolution=150)
    sheet = Image.new("RGB", (270 * 8, 338)); [sheet.paste(i.resize((270, 338)), (270 * j, 0)) for j, i in enumerate(imgs)]
    sheet.save(P / "out/contact_sheet.png"); print("8 slides + pdf (layout check passed)")
