"""Final loudness correction for sparse SFX-only reels: measure integrated LUFS, apply static gain to -14 LUFS,
limit true peak to -1.5 dBFS, copy video untouched. Usage: python loudfix.py file.mp4 [file2.mp4 ...]"""
import json, re, subprocess, sys
def lufs(p):
    e = subprocess.run(["ffmpeg", "-i", p, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(e[e.rindex("{"):e.rindex("}") + 1]); return float(j["input_i"]), float(j["input_tp"])
for p in sys.argv[1:]:
    i, tp = lufs(p); g = -14.0 - i
    tmp = p + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=false",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp], check=True)
    subprocess.run(["mv", tmp, p]); i2, tp2 = lufs(p); print(p.split("/")[-1], f"{i:.1f} -> {i2:.1f} LUFS, TP {tp2:.1f}")
