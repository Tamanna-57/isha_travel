"""W2-C1 sound: real recordings only (forest, birds, peacock, typewriter on the names, tiger, leaves)."""
import json, subprocess
from pathlib import Path
P = Path(__file__).resolve().parent; L = P.parent.parent / "sfx_library"; R, S, D = L / "real", L / "dl_safari", L / "dl_2026_11"
T = json.loads((P / "timeline.json").read_text()); c = T["cuts"]; END = T["end"]
HITS = [  # (file, src_start, dur, at, gain_db, fade_in, fade_out)
    (R / "quiet_forest_mixkit1220.mp3", 5.0, END, 0.0, -9, 0.3, 0.6),                   # forest room tone throughout
    (R / "morning_birds_mixkit2472.mp3", 10.0, c[2], 0.2, -10, 0.4, 0.4),               # dawn
    (S / "peacock_call.ogg", 0.0, 1.8, c[1] + 0.05, -9, 0.0, 0.4),                       # 1936
    (D / "click_typewriter_soft.mp3", 0.0, 0.25, c[2] + 0.1, -4, 0.0, 0.05),             # names tick in
    (D / "click_typewriter_soft.mp3", 0.0, 0.25, c[2] + 1.0, -4, 0.0, 0.05),
    (D / "click_typewriter_soft.mp3", 0.0, 0.25, c[2] + 1.9, -2, 0.0, 0.05),
    (R / "branch_snap_jungle_mixkit2423.mp3", 9.3, 0.5, c[3] + 0.05, -6, 0.005, 0.2),     # who was he?
    (R / "leaves_step_mixkit2429.mp3", 0.0, 0.6, c[4] + 0.1, 0, 0.005, 0.2),             # the hunter (b/w)
    (R / "leaves_step_mixkit2429.mp3", 0.0, 0.6, c[4] + 0.7, +2, 0.005, 0.2),
    (S / "big_5.mp3", 0.6, 1.6, c[4] + 1.1, -12, 0.05, 0.5),
    (R / "morning_birds_mixkit2472.mp3", 60.0, c[5] - c[4] - 2.0, c[4] + 2.0, -4, 0.15, 0.3),   # colour returns: forest wakes
    (S / "big_95.mp3", 0.35, 1.8, c[5] + 0.1, -14, 0.04, 0.5),                           # 1973: the tiger
    (R / "leaves_rustle_mixkit2430.mp3", 0.0, 1.2, c[5] + 1.2, -6, 0.1, 0.4),
    (R / "morning_birds_mixkit2472.mp3", 90.0, END - c[6], c[6], -8, 0.3, 0.6),          # end: forest of second chances
    (S / "peacock_call2.ogg", 0.0, 2.0, c[6] + 0.5, -12, 0.0, 0.5),
]
inp, fc = [], []
for i, (f, ss, d, at, g, fi, fo) in enumerate(HITS):
    inp += ["-ss", f"{ss}", "-t", f"{d}", "-i", str(f)]; ms = int(max(0, at) * 1000)
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d={fi or 0.001},"
              f"afade=out:st={max(0, d - fo)}:d={fo or 0.001},volume={g}dB,adelay={ms}|{ms}[s{i}]")
fc.append("".join(f"[s{i}]" for i in range(len(HITS))) + f"amix=inputs={len(HITS)}:normalize=0,volume=-2dB,apad,atrim=0:{END + 0.3:.2f}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", str(P / "sfx_bed.wav")], check=True)
print("sfx_bed.wav", len(HITS), "layers (all real recordings)")
