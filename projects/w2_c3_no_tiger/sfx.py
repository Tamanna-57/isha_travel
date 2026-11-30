"""W2-C3 sound: real recordings only. Jeep idling crowd -> forest -> dawn birds -> barking-deer alarm -> birds ->
room tone only (REAL SILENCE) -> nothing on black -> tiger growl + shutter burst -> birds."""
import json, subprocess
from pathlib import Path
P = Path(__file__).resolve().parent; L = P.parent.parent / "sfx_library"; R, S, D = L / "real", L / "dl_safari", L / "dl_2026_11"
T = json.loads((P / "timeline.json").read_text()); c = T["cuts"]; END = T["end"]; SH = D / "camera_shutter.mp3"
HITS = [  # (file, src_start, dur, at, gain_db, fade_in, fade_out)
    (R / "quiet_forest_mixkit1220.mp3", 5.0, c[3], 0.0, -8, 0.1, 0.3),                 # waiting
    (R / "morning_birds_mixkit2472.mp3", 10.0, 2.6, 0.2, -14, 0.3, 0.4),               # a lone bird, nothing else
    (R / "leaves_rustle_mixkit2430.mp3", 0.0, 1.0, c[1] + 0.3, -10, 0.1, 0.3),
    (R / "morning_birds_mixkit2472.mp3", 30.0, c[4] - c[3], c[3], -5, 0.2, 0.2),       # 01 first light
    (S / "barking_deer_alarm.wav", 2.6, 1.3, c[4] + 0.05, -6, 0.01, 0.3),             # 02 alarm calls
    (S / "barking_deer_alarm.wav", 36.6, 1.1, c[4] + 0.85, -9, 0.01, 0.3),
    (R / "morning_birds_mixkit2472.mp3", 60.0, c[6] - c[5], c[5], -3, 0.05, 0.2),      # 03 birds
    (R / "quiet_forest_mixkit1220.mp3", 60.0, c[7] - c[6], c[6], -14, 0.2, 0.4),       # 04 real silence (room tone only)
    (S / "big_5.mp3", 0.6, 2.4, c[8] + 0.02, -6, 0.02, 0.6),                          # tiger
    (SH, 0.0, 0.4, c[8] + 1.0, 0, 0.0, 0.08), (SH, 0.0, 0.4, c[8] + 1.17, 0, 0.0, 0.08), (SH, 0.0, 0.4, c[8] + 1.34, 0, 0.0, 0.08),
    (R / "morning_birds_mixkit2472.mp3", 90.0, END - c[9], c[9], -8, 0.3, 0.5),
    (S / "peacock_call.ogg", 0.0, 2.0, c[9] + 0.6, -12, 0.0, 0.4),
]
inp, fc = [], []
for i, (f, ss, d, at, g, fi, fo) in enumerate(HITS):
    inp += ["-ss", f"{ss}", "-t", f"{d}", "-i", str(f)]; ms = int(max(0, at) * 1000)
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d={fi or 0.001},"
              f"afade=out:st={max(0, d - fo)}:d={fo or 0.001},volume={g}dB,adelay={ms}|{ms}[s{i}]")
fc.append("".join(f"[s{i}]" for i in range(len(HITS))) + f"amix=inputs={len(HITS)}:normalize=0,apad,atrim=0:{END + 0.3:.2f}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", str(P / "sfx_bed.wav")], check=True)
print("sfx_bed.wav", len(HITS), "layers (all real recordings)")
