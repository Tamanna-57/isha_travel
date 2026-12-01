"""Tue 1 Dec · @travelwithisha · Carousel 8 slides 1080x1350 · "Planning your first Jim Corbett safari? Read this first."
v4 (Isha's voice notes 1 Dec): real full-bleed photos; text flows AROUND each animal and big headlines run BEHIND it
(animal cut-out composited back on top), so no animal is ever covered or cut. Layout engine + checks: projects/lib/textmask.py.
Facts: zone names; most zones closed ~15 Jun-15 Nov, Jhirna + Dhela open all year; official booking site
corbettonline.uk.gov.in; gharials in the Ramganga; barking-deer alarm calls. Only Isha's own photos.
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

def tip(path, num, head, body, k, lift=None, hsize=118):
    s = TM.Slide(path, lift)
    y = s.headline([(num, f(A, 120), MARI), (head, f(A, hsize), WHITE)])
    s.body([body], f(B, 36), WHITE, y)
    s.footer("@travelwithisha", f"{k}/{N}", f(BB, 28))
    return s

def build():
    out = []
    s = TM.Slide(L1 / "tiger_road.jpg")
    y = s.headline([("PLANNING YOUR FIRST", f(A, 92), WHITE), ("JIM CORBETT", f(A, 170), MARI), ("SAFARI?", f(A, 170), MARI)])
    s.body(["Save this for your trip.", "Read this first."], f(BB, 30), WHITE, y)
    out.append(s)
    out.append(tip(ROOT / "projects/w1_l3_pov/broll/dawn_src.jpg", "01", "IT'S NOT ONE PARK.",
                   "Corbett is split into safari zones: Dhikala, Bijrani, Jhirna, Dhela, Durga Devi and more. Each one feels like a different jungle.", 2))
    out.append(tip(L1 / "kingfisher_moss.jpg", "02", "BOOK EARLY.",
                   "Jeep permits per zone are limited and go fast. Book only on the official site: corbettonline.uk.gov.in", 3, lift=(1.45, 1.6)))
    out.append(tip(T1 / "kite.jpg", "03", "CHECK THE SEASON.",
                   "Most zones close for the monsoon, mid-June to mid-November. Jhirna and Dhela stay open all year.", 4, hsize=104))
    out.append(tip(T1 / "duck.jpg", "04", "PACK FOR A COLD JEEP.",
                   "Winter mornings in an open jeep are freezing. Layers, cap, gloves, a scarf for the dust.", 5, lift=(1.1, 1.05), hsize=96))
    out.append(tip(T1 / "littlebird.jpg", "05", "LOOK BEYOND THE TIGER.",
                   "Hundreds of kinds of birds, elephants, deer, even gharials in the Ramganga river.", 6, hsize=90))
    out.append(tip(L1 / "jackal.jpg", "06", "LISTEN.",
                   "A barking deer's alarm call often means a tiger or leopard is close. Engine off. Stay quiet. Wait.", 7))
    s = TM.Slide(L1 / "misty_tiger.jpg")
    y = s.headline([("WANT TO GO", f(A, 150), WHITE), ("WITH ME?", f(A, 170), MARI)])
    s.body(["With @lostandfree this season.", "Comment SAFARI for the details."], f(B, 34), WHITE, y)
    s.footer("@travelwithisha", f"{N}/{N}", f(BB, 28))
    out.append(s)
    imgs, rep = [], {}
    for k, s in enumerate(out, 1):
        im = s.render(); im.save(P / f"out/Corbett_tips_slide_{k}.png"); imgs.append(im); rep[k] = s.report
    imgs[0].save(P / "out/Corbett_tips_carousel.pdf", save_all=True, append_images=imgs[1:], resolution=150)
    sheet = Image.new("RGB", (270 * N, 338)); [sheet.paste(i.resize((270, 338)), (270 * j, 0)) for j, i in enumerate(imgs)]
    sheet.save(P / "out/contact_sheet.png"); (P / "out/layout_report.json").write_text(json.dumps(rep, indent=1))
    print("8 slides + pdf · checks passed ·", rep)

if __name__ == "__main__":
    build()
