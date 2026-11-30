"""W2-T1 · Tue 1 Dec 7:00 PM · @travelwithisha · "12 m underwater vs a tiger 10 m away: which scared me more?"
Text-led version (her talking-head lines haven't arrived): her own Lakshadweep dive clips + her tiger photos + real sound.
Open and close on a split screen (sea over jungle, marigold seam), hard cuts in between, one snap zoom on the tiger.
Usage: python make.py --no-render && python sfx.py && python make.py && python ../lib/loudfix.py out/w2_t1_sea_vs_jungle.mp4
"""
import json, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent; ROOT = P.parent.parent
sys.path.insert(0, str(ROOT / "projects/lib")); import photoreel as pr
L1, L3 = ROOT / "projects/w1_l1_details_out/broll/isha", ROOT / "projects/w1_l3_pov/broll"
DV = ROOT / "inbox/lakshadweep_part2"
SHOTS = [
    dict(dur=2.6, split={"top": dict(video=(DV / "IMG_3815.MP4", 0.5)), "bottom": dict(img=L1 / "tiger_road.jpg", fy=0.30, z0=1.0, z1=1.05)}),
    dict(video=(DV / "IMG_3971.MOV", 0.6), dur=1.8),             # Isha in her mask on the boat
    dict(video=(DV / "IMG_3815.MP4", 3.2), dur=2.0),             # divers over the coral
    dict(video=(DV / "IMG_3976.MP4", 9.0), dur=2.2),             # striped fish, blue water
    dict(img=L3 / "dawn_src.jpg", dur=2.0, z0=1.0, z1=1.05, lift=(1.1, 1.1), shake=2.0),
    dict(img=L1 / "jackal.jpg", dur=2.0, fx=0.56, fy=0.5, z0=1.0, z1=1.06),
    dict(img=L1 / "tiger_leaves.jpg", dur=2.4, fy=0.33, z0=1.0, z1=1.3, snap=True, shake=7.0),
    dict(img=L1 / "jeeps_tiger.jpg", dur=3.2, fy=0.62, z0=1.0, z1=1.07),
    dict(dur=2.6, split={"top": dict(video=(DV / "IMG_3976.MP4", 11.5)), "bottom": dict(img=L1 / "tiger_road.jpg", fy=0.30, z0=1.05, z1=1.0)}),
]

def H(text, a, b, y, size, color="chalk", font="condensed"):
    return {"type": "hook", "text": text, "font": font, "color": color, "size": size, "y": y, "start": round(a, 2), "end": round(b, 2)}

def build():
    mp = P / "broll/visual.mp4.json"
    if not mp.exists() or "--photos" in sys.argv:
        (P / "broll").mkdir(exist_ok=True); pr.render(SHOTS, P / "broll/visual.mp4")
    m = json.loads(mp.read_text()); c = m["cuts"]; END = m["end"]
    titles = [
        H("12 M UNDERWATER", 0, c[1], 150, 140), H("VS", 0.3, c[1], 880, 150, "marigold"),
        H("A TIGER 10 M AWAY", 0.6, c[1], 1010, 120),
        H("SEA:", c[1], c[4], 120, 150, "marigold"), H("EVERYTHING SLOWS DOWN", c[1] + 0.1, c[3], 310, 98),
        H("YOU JUST BREATHE.", c[3], c[4], 310, 110),
        H("JUNGLE:", c[4], c[7], 120, 150, "marigold"), H("TOTAL SILENCE…", c[4] + 0.1, c[5], 310, 110),
        H("…THEN AN ALARM CALL.", c[5], c[6], 310, 100), H("THERE.", c[6] + 0.05, c[7], 300, 200),
        H("VERDICT:", c[7], c[8], 120, 120), H("THE TIGER.", c[7] + 0.3, c[8], 270, 190, "marigold"),
        H("SEA", c[8], END, 150, 170, "marigold"), H("OR", c[8] + 0.2, END, 880, 120),
        H("JUNGLE?", c[8] + 0.4, END, 1000, 170, "marigold"), H("TELL ME IN THE COMMENTS", c[8] + 0.8, END, 1190, 56, font="sans_semi"),
    ]
    edit = {"name": "w2_t1_sea_vs_jungle", "format": "C", "grade": "none",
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
