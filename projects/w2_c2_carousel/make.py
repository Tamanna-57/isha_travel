"""W2-C2 · Wed 2 Dec · @lostandfree x @travelwithisha · Carousel 8 slides 1080x1350 · "Corbett, unfiltered" 2/3.
Design: Lost & Free editorial (gold serif headlines, white body); Anton only on the cover (ties the series together).
v4 (Isha's voice notes, 1 Dec): real full-bleed photos; text flows AROUND each animal and headlines may run BEHIND it
(animal cut-out back on top), so no animal is covered or cut. Each slide lists photo options in order of preference;
the first that passes every check in projects/lib/textmask.py is used. Slide 8 keeps the nightjar whole on its own
black edges (Isha's earlier note). Only Isha's own photos.
Usage: python make.py  -> out/W2-C2_slide_1..8.png + out/W2-C2_carousel.pdf + out/contact_sheet.png"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parent; ROOT = P.parent.parent
sys.path.insert(0, str(ROOT / "projects/lib")); import textmask as TM
L1, T1, L3 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_t1_7years/broll/isha", ROOT / "projects/w1_l3_pov/broll"
GOLD, MARI, WHITE = (222, 184, 98), (246, 196, 69), (255, 255, 255)
SERIF, B, BB, A = "PlayfairDisplay-Bold.ttf", "Poppins-Medium.ttf", "Poppins-SemiBold.ttf", "Anton-Regular.ttf"
f = TM.font; N = 8; HANDLE = "@lostandfree  ×  @travelwithisha"

USED = set()
AL = ROOT / "projects/isha_corbett_album"       # Isha's iCloud album (2 Dec: "Use these")
ALL = ["misty_forest_tiger", "tiger_forest", "tiger_road_walk", "tiger_path", "tiger_toward", "tiger_in_leaves", "tiger_alert",
       "tiger_looking_up", "tiger_leaves_up", "owlet_hollow", "crocodile_river", "monitor_lizard", "forest_track",
       "tiger_grass", "tiger_grass_2", "tiger_close_walk", "tiger_closeup"]

def first_ok(options, build_fn):
    """first photo (Isha's album) that passes every check and isn't already used in this carousel"""
    errs = []
    tips = set(json.loads((ROOT / "projects/w2_t1_corbett_tips_carousel/out/layout_report.json").read_text()).values().__iter__().__class__ and
               [v["photo"] for v in json.loads((ROOT / "projects/w2_t1_corbett_tips_carousel/out/layout_report.json").read_text()).values()])
    fresh = [o for o in options if o not in tips] + [a for a in ALL if a not in options and a not in tips]
    names = fresh + [o for o in options + ALL if o in tips]     # photos already in today's carousel only as a last resort
    for name in names:
        path, lift = AL / f"{name}.jpg", None
        if path.name in USED: continue
        try:
            r = build_fn(TM.Slide(path, lift)); USED.add(path.name); return r, path.name
        except AssertionError as e:
            errs.append(f"{path.name}: {e}")
    raise AssertionError("; ".join(errs))

def editorial(options, kick, head, body, k, note=None):
    def fn(s):
        words = head.split(); half = (len(words) + 1) // 2
        y = s.headline_any([[(kick, f(BB, 28), GOLD), (head, f(SERIF, 68), GOLD)],
                            [(kick, f(BB, 26), GOLD), (" ".join(words[:half]), f(SERIF, 64), GOLD), (" ".join(words[half:]), f(SERIF, 64), GOLD)]])
        y = s.body(body, f(B, 36), WHITE, y, wrap=True)
        if note: s.body([note], f(B, 24), (235, 235, 235), y, gap=8)
        s.footer(HANDLE, f"{k}/{N}", f(BB, 26))
        s.render()                                     # run the final checks now so a failing photo falls through
        return s
    return first_ok(options, fn)

def cover():
    def fn(s):
        y = s.headline_any([[("CORBETT, UNFILTERED  ·  2/3", f(BB, 28), MARI), ("WE CELEBRATE", f(A, 120), WHITE),
                        ("TIGER NUMBERS.", f(A, 120), WHITE), ("BUT IS THE", f(A, 120), MARI), ("FOREST OK?", f(A, 120), MARI)],
                            [("CORBETT, UNFILTERED · 2/3", f(BB, 24), MARI), ("WE", f(A, 96), WHITE), ("CELEBRATE", f(A, 96), WHITE), ("TIGER", f(A, 96), WHITE),
                        ("NUMBERS.", f(A, 96), WHITE), ("BUT IS THE", f(A, 96), MARI), ("FOREST OK?", f(A, 96), MARI)]])
        s.body(["the uncomfortable truth"], f(BB, 30), WHITE, y)
        s.render(); return s
    return first_ok(["tiger_path", "tiger_alert", "tiger_toward"], fn)

def nightjar():
    W, H, M = TM.W, TM.H, TM.M
    im = Image.open(T1 / "nightjar.jpg").convert("RGB"); canvas = Image.new("RGB", (W, H)); s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS); canvas.paste(im, (0, 150))
    d = ImageDraw.Draw(canvas); y = 150 + im.height + 40
    d.text((M, y), "AND THE ONES YOU'D DRIVE RIGHT PAST", font=f(BB, 28), fill=GOLD); y += 70
    for line in ("Come for the tiger.", "Fall for the whole forest."): d.text((M, y), line, font=f(SERIF, 72), fill=GOLD); y += 86
    d.text((M, y + 24), "Save this  ·  Comment SAFARI for the link", font=f(B, 38), fill=WHITE)
    d.text((M, H - 62), HANDLE, font=f(BB, 26), fill=WHITE); d.text((W - M, H - 62), f"{N}/{N}", font=f(BB, 26), fill=WHITE, anchor="ra")
    return canvas

def closing():
    def fn(s):
        y = s.headline_any([[("AND THE ONES YOU'D DRIVE RIGHT PAST", f(BB, 28), GOLD), ("Come for the tiger.", f(SERIF, 72), GOLD), ("Fall for the whole forest.", f(SERIF, 72), GOLD)],
                            [("AND THE ONES YOU'D", f(BB, 26), GOLD), ("DRIVE RIGHT PAST", f(BB, 26), GOLD), ("Come for", f(SERIF, 70), GOLD), ("the tiger.", f(SERIF, 70), GOLD),
                             ("Fall for the", f(SERIF, 70), GOLD), ("whole forest.", f(SERIF, 70), GOLD)]])
        s.body(["Save this  ·  Comment SAFARI for the link"], f(B, 34), WHITE, y)
        s.footer(HANDLE, f"{N}/{N}", f(BB, 26)); s.render(); return s
    return first_ok(["monitor_lizard", "owlet_hollow"], fn)

def build():
    slides = [
        cover(),
        editorial(["tiger_looking_up", "tiger_alert", "tiger_close_walk"], "THE GOOD NEWS", "3,682 tigers.",
                  ["India counted 3,682 wild tigers in 2022, about three-quarters of the world's. That's real progress."], 2,
                  note="Source: NTCA, Status of Tigers 2022"),
        editorial(["misty_forest_tiger", "tiger_forest"], "BUT", "A tiger count is one number.", ["A forest is thousands of them."], 3),
        editorial(["crocodile_river", "owlet_hollow"],
                  "WHAT A HEALTHY FOREST NEEDS", "More than tigers.",
                  ["•  Prey: deer, gaur, langur", "•  Grasslands and water", "•  Birds and small predators", "•  Corridors to other forests"], 4),
        editorial(["forest_track", "tiger_road_walk"], "THE PRESSURES YOU DON'T SEE", "It's not just poaching.",
                  ["•  Shrinking corridors", "•  Invasive weeds like lantana", "•  Roads through the forest", "•  Jeeps crowding one sighting"], 5),
        editorial(["tiger_close_walk", "tiger_grass_2", "tiger_road_walk"], "THE UNCOMFORTABLE PART", "More tigers, same forest",
                  ["can mean more conflict with the villages at its edge."], 6),
        editorial(["tiger_in_leaves", "tiger_grass", "tiger_forest"], "WHAT WE DO", "We watch the whole forest.",
                  ["•  Small groups only", "•  We never chase or crowd a sighting. We wait.", "•  Every sighting counts, from kingfisher to dhole"], 7),
    ]
    imgs, rep = [], {}
    for k, (s, name) in enumerate(slides, 1):
        im = s.render(); im.save(P / f"out/W2-C2_slide_{k}.png"); imgs.append(im); rep[k] = dict(photo=name, **{a: float(b) if not isinstance(b, str) else b for a, b in s.report.items()})
    s, name = closing(); im = s.render(); im.save(P / "out/W2-C2_slide_8.png"); imgs.append(im)
    rep[8] = dict(photo=name, **{a: float(b) if not isinstance(b, str) else b for a, b in s.report.items()})
    imgs[0].save(P / "out/W2-C2_carousel.pdf", save_all=True, append_images=imgs[1:], resolution=150)
    sheet = Image.new("RGB", (270 * N, 338)); [sheet.paste(i.resize((270, 338)), (270 * j, 0)) for j, i in enumerate(imgs)]
    sheet.save(P / "out/contact_sheet.png"); (P / "out/layout_report.json").write_text(json.dumps(rep, indent=1))
    for k, r in rep.items(): print(k, r)

if __name__ == "__main__":
    build()
