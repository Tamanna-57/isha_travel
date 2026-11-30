"""W2-C1 · Mon 30 Nov 7:30 PM · @lostandfree (collab @travelwithisha) · "Corbett, unfiltered" 1/3 · history.
Text-led version (Isha's Sat 28 talking-head takes have not arrived): her photos + on-screen story + real sound.
Facts on screen are only the ones every source agrees on: 1936 Hailey National Park (India's first), later Ramganga,
then Corbett; Project Tiger launched at Corbett in 1973. Renaming years differ between sources, so no years for those.
One special move: black & white -> colour on "who became their loudest defender". Everything else hard cuts.
Usage: python make.py --no-render && python sfx.py && python make.py
"""
import json, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent; ROOT = P.parent.parent
sys.path.insert(0, str(ROOT / "projects/lib")); import photoreel as pr
L1, T1, L3 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_t1_7years/broll/isha", ROOT / "projects/w1_l3_pov/broll"
SHOTS = [
    dict(img=L3 / "dawn_src.jpg", dur=2.6, z0=1.0, z1=1.08, lift=(1.1, 1.1)),
    dict(img=L1 / "misty_tiger.jpg", dur=2.8, fy=0.6, z0=1.0, z1=1.07),
    dict(img=T1 / "kite.jpg", dur=3.0, fx=0.5, fy=0.55, z0=1.06, z1=1.0),
    dict(img=L1 / "jackal.jpg", dur=2.2, fx=0.56, fy=0.5, z0=1.0, z1=1.08),
    dict(img=L1 / "tiger_walk.jpg", dur=4.0, fx=0.72, fy=0.4, z0=1.0, z1=1.1, bw=2.0),
    dict(img=L1 / "tiger_road.jpg", dur=3.2, fy=0.5, z0=1.0, z1=1.07),
    dict(img=L1 / "tiger_lookup.jpg", dur=3.6, fy=0.4, z0=1.0, z1=1.08),
]

def H(text, a, b, y, size, color="chalk", font="condensed"):
    return {"type": "hook", "text": text, "font": font, "color": color, "size": size, "y": y, "start": round(a, 2), "end": round(b, 2)}

def build():
    meta_p = P / "broll/photos.mp4.json"
    if not meta_p.exists() or "--photos" in sys.argv:
        (P / "broll").mkdir(exist_ok=True); pr.render(SHOTS, P / "broll/photos.mp4")
    m = json.loads(meta_p.read_text()); c = m["cuts"] + [m["end"]]; END = m["end"]
    titles = [
        H("BEFORE IT WAS", 0, c[1], 120, 120), H("JIM CORBETT…", 0, c[1], 280, 170, "marigold"),
        H("CORBETT, UNFILTERED · 1/3", 0.4, c[1], 480, 46, font="sans_semi"),
        H("1936", c[1], c[2], 110, 260, "marigold"), H("INDIA'S FIRST NATIONAL PARK", c[1] + 0.15, c[2], 400, 82),
        H("HAILEY NATIONAL PARK", c[2] + 0.1, c[3], 120, 96), H("THEN RAMGANGA", c[2] + 1.0, c[3], 270, 110),
        H("THEN CORBETT", c[2] + 1.9, c[3], 430, 130, "marigold"),
        H("WHO WAS", c[3], c[4], 130, 150), H("JIM CORBETT?", c[3] + 0.1, c[4], 320, 190, "marigold"),
        H("A HUNTER OF MAN-EATERS…", c[4], c[4] + 2.0, 130, 96),
        H("…WHO BECAME", c[4] + 2.0, c[5], 120, 120), H("THEIR LOUDEST DEFENDER", c[4] + 2.1, c[5], 290, 100, "marigold"),
        H("1973", c[5], c[6], 110, 260, "marigold"), H("PROJECT TIGER STARTS HERE", c[5] + 0.15, c[6], 400, 88),
        H("A FOREST OF", c[6], END, 120, 130), H("SECOND CHANCES.", c[6] + 0.1, END, 290, 150, "marigold"),
        H("COMMENT \"SAFARI\" · PART 2 WEDNESDAY", c[6] + 0.8, END, 1340, 64, font="sans_semi"),
    ]
    edit = {"name": "w2_c1_corbett_history", "format": "C", "grade": "none",
            "clips": [{"src": "broll/photos.mp4", "in": 0.0, "out": END, "audio": False, "grade": "none"}],
            "captions": {"style": "karaoke", "words": "words.json", "enabled": False}, "titles": titles}
    (P / "words.json").write_text("[]")
    if (P / "sfx_bed.wav").exists(): edit["music"] = {"src": "sfx_bed.wav", "start": 0, "gain_db": 0, "duck": False}
    (P / "edit.json").write_text(json.dumps(edit, indent=1)); (P / "timeline.json").write_text(json.dumps({"cuts": m["cuts"], "end": END}))
    print("length", END, "cuts", m["cuts"])

if __name__ == "__main__":
    build()
    if "--no-render" not in sys.argv:
        subprocess.run([sys.executable, str(ROOT / "pipeline/isha.py"), "render", str(P / "edit.json")], check=True)
