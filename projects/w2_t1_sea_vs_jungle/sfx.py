"""W2-T1 sound: real recordings only. Sea = boat, underwater, regulator bubbles. Jungle = forest silence, barking-deer alarm, tiger."""
import json, subprocess
from pathlib import Path
P = Path(__file__).resolve().parent; L = P.parent.parent / "sfx_library"; R, S = L / "real", L / "dl_safari"
T = json.loads((P / "timeline.json").read_text()); c = T["cuts"]; END = T["end"]
HITS = [  # (file, src_start, dur, at, gain_db, fade_in, fade_out)
    (L / "underwater_ambience.mp3", 3.0, c[1], 0.0, -16, 0.1, 0.2),                 # split: sea…
    (R / "quiet_forest_mixkit1220.mp3", 20.0, c[1], 0.0, -10, 0.1, 0.2),            # …over jungle
    (L / "motorboat_sea.mp3", 2.0, c[2] - c[1], c[1], -16, 0.02, 0.2),              # Isha on the boat
    (L / "splash_jump_in.mp3", 0.0, 1.0, c[2] - 0.2, -10, 0.0, 0.3),                # roll in
    (L / "underwater_ambience.mp3", 8.0, c[4] - c[2], c[2], -14, 0.1, 0.3),         # everything slows down
    (L / "bubbles_airtank.mp3", 0.0, 1.8, c[2] + 0.5, -16, 0.05, 0.4),              # breathe
    (L / "bubbles_airtank.mp3", 0.0, 1.8, c[3] + 0.4, -14, 0.05, 0.4),
    (R / "quiet_forest_mixkit1220.mp3", 60.0, c[7] - c[4], c[4], -6, 0.05, 0.3),    # total silence (real forest room tone)
    (S / "barking_deer_alarm.wav", 2.6, 1.3, c[5] + 0.05, -6, 0.01, 0.3),           # alarm call
    (S / "barking_deer_alarm.wav", 36.6, 1.1, c[5] + 0.85, -9, 0.01, 0.3),
    (S / "big_5.mp3", 0.6, 2.2, c[6] + 0.02, -6, 0.02, 0.6),                        # THERE.
    (R / "morning_birds_mixkit2472.mp3", 30.0, c[8] - c[7], c[7], -10, 0.3, 0.3),   # verdict
    (L / "bubbles_deep.mp3", 0.0, END - c[8], c[8], -18, 0.2, 0.4),                 # sea…
    (S / "peacock_call.ogg", 0.0, 2.0, c[8] + 0.5, -12, 0.0, 0.4),                  # …or jungle?
]
inp, fc = [], []
for i, (f, ss, d, at, g, fi, fo) in enumerate(HITS):
    inp += ["-ss", f"{ss}", "-t", f"{d}", "-i", str(f)]; ms = int(max(0, at) * 1000)
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d={fi or 0.001},"
              f"afade=out:st={max(0, d - fo)}:d={fo or 0.001},volume={g}dB,adelay={ms}|{ms}[s{i}]")
fc.append("".join(f"[s{i}]" for i in range(len(HITS))) + f"amix=inputs={len(HITS)}:normalize=0,apad,atrim=0:{END + 0.3:.2f}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", str(P / "sfx_bed.wav")], check=True)
print("sfx_bed.wav", len(HITS), "layers (all real recordings)")
