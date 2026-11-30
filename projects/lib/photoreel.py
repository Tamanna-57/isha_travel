"""Shared visual renderer for the text-led reels (no talking head): Isha's photos + her own video clips -> one 1080x1920 mp4.

Shot dict keys:
  img: photo path            | video: (path, in_s) SDR-converted on the fly (HLG/PQ tone-mapped like pipeline/isha.py)
  split: {"top": shot, "bottom": shot}  stacked 1080x960 halves with a thin marigold seam
  black: True                 plain black frame
  dur (s), fx/fy (focus 0-1), z0/z1 (push/pull), lift (gamma, sat), sat (multiplier)
  bw: t  -> black & white until t seconds, then colour returns over 0.5 s
  snap: True -> fast ease-out zoom z0->z1 over 0.28 s (one special move per reel)
  fit: True  -> whole photo on black (for photos whose edges are black)
Transitions: "cut" (house default) or "zoom" (zoom-through, used in W1-L2). Handheld drift on every photo.
"""
import json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance
W, H, FPS = 1080, 1920, 30
MARIGOLD = (246, 196, 69)
HDR = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")

def is_hdr(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    return o in ("arib-std-b67", "smpte2084")

def video_frames(path, t_in, dur, w, h, sat=0.9):
    vf = (HDR + "," if is_hdr(path) else "") + f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS},eq=saturation={sat}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t_in}", "-t", f"{dur + 0.2}", "-i", str(path), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return [np.frombuffer(raw, np.uint8, w * h * 3, i * w * h * 3).reshape(h, w, 3).astype(np.float32) for i in range(n)]

def load(path, lift=None, sat=1.0):
    im = Image.open(path).convert("RGB")
    if lift:
        g, s = lift; im = im.point(lambda v: int(255 * (v / 255) ** (1 / g))); im = ImageEnhance.Color(im).enhance(s)
    if sat != 1.0: im = ImageEnhance.Color(im).enhance(sat)
    if im.height < 1300 and im.width < 1300:
        k = 1400 / max(im.height, im.width); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im

def view(im, fx, fy, z, jx, jy, w=W, h=H):
    base = max(w / im.width, h / im.height) * 1.06
    s = base * z; cw, ch = w / s, h / s
    cx = min(max(im.width * fx + jx / s, cw / 2), im.width - cw / 2)
    cy = min(max(im.height * fy + jy / s, ch / 2), im.height - ch / 2)
    return np.asarray(im.resize((w, h), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))).astype(np.float32)

def fit_view(im, z, w=W, h=H):
    s = w / im.width * z; iw, ih = int(im.width * s), int(im.height * s)
    r = im.resize((iw, ih), Image.LANCZOS); can = Image.new("RGB", (w, h))
    can.paste(r, ((w - iw) // 2, (h - ih) // 2 - int(h * 0.08))); return np.asarray(can).astype(np.float32)

def radial_blur(arr, strength):
    if strength < 0.01: return arr
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); acc = arr.copy(); n = 6
    for k in range(1, n):
        z = 1 + strength * k / n; cw, ch = W / z, H / z
        acc += np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))).astype(np.float32)
    return acc / n

def shot_frames(sh, k, w=W, h=H):
    """generator of float32 frames for one shot (no transition)"""
    n = int(round(sh["dur"] * FPS))
    if sh.get("black"):
        for _ in range(n): yield np.zeros((h, w, 3), np.float32)
        return
    if "video" in sh:
        fr = video_frames(sh["video"][0], sh["video"][1], sh["dur"], w, h, sh.get("sat", 0.9))
        for i in range(n): yield fr[min(i, len(fr) - 1)]
        return
    if "split" in sh:
        top = shot_frames(dict(sh["split"]["top"], dur=sh["dur"]), k, w, h // 2)
        bot = shot_frames(dict(sh["split"]["bottom"], dur=sh["dur"]), k + 3, w, h // 2)
        for a, b in zip(top, bot):
            f = np.concatenate([a, b], 0); f[h // 2 - 3:h // 2 + 3] = MARIGOLD; yield f
        return
    im = load(sh["img"], sh.get("lift"), sh.get("sat", 1.0))
    z0, z1 = sh.get("z0", 1.0), sh.get("z1", 1.06)
    for i in range(n):
        t = (i + 0.5) / FPS
        if sh.get("snap"):
            u = min(1.0, t / 0.28); z = z0 + (z1 - z0) * (1 - (1 - u) ** 3)
        else:
            z = z0 + (z1 - z0) * i / max(1, n - 1)
        a = 0.6 * math.sin(2 * math.pi * 0.8 * t + k) + 0.4 * math.sin(2 * math.pi * 1.7 * t + 2 * k)
        b = 0.6 * math.sin(2 * math.pi * 0.6 * t + 1 + k) + 0.4 * math.sin(2 * math.pi * 1.3 * t + k)
        amp = sh.get("shake", 5.0) * (w / W)
        arr = fit_view(im, z, w, h) if sh.get("fit") else view(im, sh.get("fx", 0.5), sh.get("fy", 0.5), z, amp * a, amp * b, w, h)
        if "bw" in sh:
            c = min(1.0, max(0.0, (t - sh["bw"]) / 0.5))
            g = arr.mean(2, keepdims=True) * 0.95; arr = g + (arr - g) * c if c < 1 else arr
        yield arr

def render(shots, out, transition="cut", tr=5):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                           "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out)],
                          stdin=subprocess.PIPE)
    cuts, t0 = [], 0.0
    for k, sh in enumerate(shots):
        frames = list(shot_frames(sh, k)); n = len(frames); cuts.append(round(t0, 3)); t0 += n / FPS
        for i, arr in enumerate(frames):
            if transition == "zoom" and not sh.get("black"):
                blur = 0.0; z = 1.0
                if k > 0 and i < tr: u = (i + 1) / (tr + 1); z += 0.25 * (1 - u) ** 2; blur = 0.22 * (1 - u) ** 2
                if k < len(shots) - 1 and i >= n - tr: u = (i - (n - tr) + 1) / tr; z += 0.35 * u ** 2; blur = max(blur, 0.28 * u ** 2)
                if z > 1.001:
                    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); cw, ch = W / z, H / z
                    arr = np.asarray(im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))).astype(np.float32)
                arr = radial_blur(arr, blur)
            ff.stdin.write(arr.clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
    meta = {"cuts": cuts, "end": round(t0, 3)}
    Path(str(out) + ".json").write_text(json.dumps(meta)); print(Path(out).name, round(t0, 2), "s")
    return meta
