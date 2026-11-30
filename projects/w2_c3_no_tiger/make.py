"""W2-C3 · Fri 4 Dec 7:30 PM · @lostandfree (collab @travelwithisha) · "Corbett, unfiltered" 3/3 ·
"Your first safari might not include a tiger. Go anyway."
Text-led version (Isha's talking-head takes haven't arrived): her photos + numbered reasons + real sound.
Hard cuts; one special move (snap zoom on the tiger after a black beat). "04 REAL SILENCE": the sound drops to room tone.
Usage: python make.py --no-render && python sfx.py && python make.py && python ../lib/loudfix.py out/w2_c3_no_tiger.mp4
"""
import json, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent; ROOT = P.parent.parent
sys.path.insert(0, str(ROOT / "projects/lib")); import photoreel as pr
L1, T1, L3 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_t1_7years/broll/isha", ROOT / "projects/w1_l3_pov/broll"
SHOTS = [
    dict(img=L3 / "dawn_src.jpg", dur=2.8, z0=1.0, z1=1.08, lift=(1.1, 1.1)),     # empty forest at dawn
    dict(img=T1 / "kite.jpg", dur=2.4, fy=0.55, z0=1.0, z1=1.06),
    dict(img=T1 / "duck.jpg", dur=2.0, fx=0.42, fy=0.5, z0=1.0, z1=1.06, lift=(1.15, 1.1)),
    dict(img=L1 / "dholes.jpg", dur=2.2, fx=0.4, fy=0.55, z0=1.0, z1=1.06),     # first light on the dholes
    dict(img=T1 / "mongoose.jpg", dur=2.0, fx=0.3, fy=0.55, z0=1.0, z1=1.06),
    dict(img=T1 / "kingfisher_fish.jpg", dur=2.2, fx=0.57, fy=0.5, z0=1.0, z1=1.06, lift=(1.35, 1.4)),
    dict(img=L1 / "kingfisher_moss.jpg", dur=2.6, fx=0.69, fy=0.62, z0=1.0, z1=1.05, lift=(1.45, 1.6), shake=1.5),
    dict(black=True, dur=1.4),
    dict(img=L1 / "tiger_walk.jpg", dur=2.8, fx=0.6, fy=0.42, z0=1.0, z1=1.15, snap=True, shake=7.0),
    dict(img=L1 / "tiger_lookup.jpg", dur=3.0, fy=0.4, z0=1.0, z1=1.07),
]

def H(text, a, b, y, size, color="chalk", font="condensed"):
    return {"type": "hook", "text": text, "font": font, "color": color, "size": size, "y": y, "start": round(a, 2), "end": round(b, 2)}

def build():
    mp = P / "broll/visual.mp4.json"
    if not mp.exists() or "--photos" in sys.argv:
        (P / "broll").mkdir(exist_ok=True); pr.render(SHOTS, P / "broll/visual.mp4")
    m = json.loads(mp.read_text()); c = m["cuts"]; END = m["end"]
    titles = [
        H("YOU MIGHT NOT", 0, c[1], 120, 140), H("SEE A TIGER.", 0.1, c[1], 300, 175, "marigold"),
        H("CORBETT, UNFILTERED · 3/3", 0.5, c[1], 510, 46, font="sans_semi"),
        H("NOBODY CAN", c[1], c[2], 120, 140), H("GUARANTEE ONE.", c[1] + 0.1, c[2], 290, 150, "marigold"),
        H("If someone does, they're lying.", c[1] + 0.7, c[2], 480, 52, font="sans_semi"),
        H("GO ANYWAY.", c[2], c[3], 120, 170, "marigold"), H("HERE'S WHY:", c[2] + 0.4, c[3], 320, 120),
        H("01", c[3], c[4], 100, 220, "marigold"), H("FIRST LIGHT", c[3] + 0.1, c[4], 360, 110),
        H("02", c[4], c[5], 100, 220, "marigold"), H("ALARM CALLS", c[4] + 0.1, c[5], 360, 110),
        H("03", c[5], c[6], 100, 220, "marigold"), H("BIRDS YOU'VE NEVER SEEN", c[5] + 0.1, c[6], 360, 90),
        H("04", c[6], c[7], 100, 220, "marigold"), H("REAL SILENCE", c[6] + 0.1, c[7], 360, 110),
        H("AND WHEN THE TIGER", c[7] + 0.1, c[8], 760, 110), H("DOES SHOW UP…", c[7] + 0.5, c[8], 900, 110, "marigold"),
        H("IT MEANS MORE.", c[8] + 0.35, c[9], 120, 150, "marigold"), H("BECAUSE IT WASN'T GUARANTEED.", c[8] + 0.9, c[9], 300, 80),
        H("COMMENT \"SAFARI\"", c[9], END, 120, 150, "marigold"), H("COME SEE THE WHOLE FOREST", c[9] + 0.2, END, 300, 86),
    ]
    edit = {"name": "w2_c3_no_tiger", "format": "C", "grade": "none",
            "clips": [{"src": "broll/visual.mp4", "in": 0.0, "out": END, "audio": False, "grade": "none"}],
            "captions": {"style": "karaoke", "words": "words.json", "enabled": False}, "titles": titles}
    (P / "words.json").write_text("[]")
    if (P / "sfx_bed.wav").exists(): edit["music"] = {"src": "sfx_bed.wav", "start": 0, "gain_db": 0, "duck": False}
    (P / "edit.json").write_text(json.dumps(edit, indent=1)); (P / "timeline.json").write_text(json.dumps({"cuts": c, "end": END}))
    print("length", END, "cuts", c)

if __name__ == "__main__":
    build()
    if "--no-render" not in sys.argv:
        subprocess.run([sys.executable, str(ROOT / "pipeline/isha.py"), "render", str(P / "edit.json")], check=True)
