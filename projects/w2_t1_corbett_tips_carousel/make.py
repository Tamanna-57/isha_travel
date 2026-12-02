"""Tue 1 Dec · @travelwithisha · Carousel 8 slides 1080x1350 · "Planning your first Jim Corbett safari? Read this first."
v4 (Isha's voice notes 1 Dec): real full-bleed photos; text flows AROUND each animal and big headlines run BEHIND it
(animal cut-out composited back on top), so no animal is ever covered or cut. Layout engine + checks: projects/lib/textmask.py.
Facts: zone names; most zones closed ~15 Jun-15 Nov, Jhirna + Dhela open all year; official booking site
corbettonline.uk.gov.in; gharials in the Ramganga; barking-deer alarm calls. Photos: Isha's own Corbett album (projects/isha_corbett_album, her iCloud link of 2 Dec).
Usage: python make.py -> out/Corbett_tips_slide_1..8.png + out/Corbett_tips_carousel.pdf + out/contact_sheet.png"""
import json, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parent; ROOT = P.parent.parent
sys.path.insert(0, str(ROOT / "projects/lib")); import textmask as TM
L1, T1 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_t1_7years/broll/isha"
MARI, WHITE = (246, 196, 69), (255, 255, 255)
A, B, BB = "Anton-Regular.ttf", "Poppins-Medium.ttf", "Poppins-SemiBold.ttf"
f = TM.font
N = 8

AL = ROOT / "projects/isha_picks"           # the 16 photos Isha picked for this carousel (WhatsApp, 2 Dec)
USED = set()

ALL = ["p_misty_forest_tiger", "p_tiger_forest", "p_tiger_path", "p_tiger_road", "p_tiger_toward", "p_tiger_in_leaves",
       "p_tiger_alert", "p_tiger_looking_up", "p_tiger_leaves_up", "p_tiger_screenshot", "p_tiger_grass", "p_tiger_grass_wm",
       "p_tiger_close_walk", "p_owlet_hollow", "p_littlebird", "p_mongoose"]           # only her picks, nothing else

def first_ok(options, fn):
    errs = []
    for name in list(options) + [a for a in ALL if a not in options]:
        if name in USED: continue
        try:
            s = fn(TM.Slide(AL / f"{name}.jpg")); s.render(); USED.add(name); s.photo = name; return s
        except AssertionError as e: errs.append(f"{name}: {e}")
    raise AssertionError("; ".join(errs))

def tip(options, num, head, body, k, hsize=118):
    def fn(s):
        words = head.split(); half = (len(words) + 1) // 2
        y = s.headline_any([[(num, f(A, 120), MARI), (head, f(A, hsize), WHITE)],
                            [(num, f(A, 110), MARI), (" ".join(words[:half]), f(A, hsize), WHITE), (" ".join(words[half:]), f(A, hsize), WHITE)]])
        s.body([body], f(B, 36), WHITE, y); s.footer("@travelwithisha", f"{k}/{N}", f(BB, 28)); return s
    return first_ok(options, fn)

def build():
    def cover(s):
        y = s.headline_any([
            [("PLANNING YOUR FIRST", f(A, 92), WHITE), ("JIM CORBETT", f(A, 170), MARI), ("SAFARI?", f(A, 170), MARI)],
            [("PLANNING", f(A, 84), WHITE), ("YOUR FIRST", f(A, 84), WHITE), ("JIM", f(A, 150), MARI), ("CORBETT", f(A, 150), MARI), ("SAFARI?", f(A, 150), MARI)]])
        s.body(["Save this for your trip.", "Read this first."], f(BB, 30), WHITE, y); return s
    def cta(s):
        y = s.headline_any([
            [("WANT TO GO", f(A, 150), WHITE), ("WITH ME?", f(A, 170), MARI)],
            [("WANT", f(A, 130), WHITE), ("TO GO", f(A, 130), WHITE), ("WITH", f(A, 150), MARI), ("ME?", f(A, 150), MARI)]])
        s.body(["I'm going with @lostandfree this season.", "Comment SAFARI for the details."], f(B, 34), WHITE, y)
        s.footer("@travelwithisha", f"{N}/{N}", f(BB, 28)); return s
    out = [first_ok(["p_tiger_road", "p_tiger_toward", "p_tiger_screenshot"], cover),
           tip(["p_misty_forest_tiger", "p_tiger_forest"], "01", "IT'S NOT ONE PARK.",
               "Corbett is split into safari zones: Dhikala, Bijrani, Jhirna, Dhela, Durga Devi and more. Each one feels like a different jungle.", 2),
           tip(["p_tiger_path", "p_tiger_alert"], "02", "BOOK EARLY.",
               "Jeep permits per zone are limited and go fast. Book only on the official site: corbettonline.uk.gov.in", 3),
           tip(["p_tiger_forest", "p_tiger_grass"], "03", "CHECK THE SEASON.",
               "Most zones close for the monsoon, mid-June to mid-November. Jhirna and Dhela stay open all year.", 4, hsize=104),
           tip(["p_tiger_grass", "p_tiger_grass_wm", "p_tiger_close_walk"], "04", "PACK FOR A COLD JEEP.",
               "Winter mornings in an open jeep are freezing. Layers, cap, gloves, a scarf for the dust.", 5, hsize=96),
           tip(["p_owlet_hollow", "p_littlebird", "p_mongoose"], "05", "LOOK BEYOND THE TIGER.",
               "Hundreds of kinds of birds, elephants, deer, even gharials in the Ramganga river.", 6, hsize=90),
           tip(["p_tiger_in_leaves", "p_tiger_alert"], "06", "LISTEN.",
               "A barking deer's alarm call often means a tiger or leopard is close. Engine off. Stay quiet. Wait.", 7),
           first_ok(["p_tiger_looking_up", "p_tiger_leaves_up", "p_tiger_toward"], cta)]
    imgs, rep = [], {}
    for k, s in enumerate(out, 1):
        im = s.render(); im.save(P / f"out/Corbett_tips_slide_{k}.png"); imgs.append(im)
        rep[k] = dict(photo=s.photo, **{a: (float(b) if not isinstance(b, str) else b) for a, b in s.report.items()})
    imgs[0].save(P / "out/Corbett_tips_carousel.pdf", save_all=True, append_images=imgs[1:], resolution=150)
    sheet = Image.new("RGB", (270 * N, 338)); [sheet.paste(i.resize((270, 338)), (270 * j, 0)) for j, i in enumerate(imgs)]
    sheet.save(P / "out/contact_sheet.png"); (P / "out/layout_report.json").write_text(json.dumps(rep, indent=1))
    for k, r in rep.items(): print(k, r)

if __name__ == "__main__":
    build()
