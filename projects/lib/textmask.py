"""Text-around / text-behind-the-animal carousel layout (Isha, 1 Dec voice notes + follow-up):
real full-bleed photos; text is placed freely around each animal; big headlines may run BEHIND the animal
(the animal's cut-out is composited back on top), so no animal is ever covered or cut off.
Masks: projects/lib/masks/<photo>.png (rembg isnet-general-use, MIT). Every slide is checked:
  * animal mask fully inside the frame (crop loses < 1% of mask pixels)
  * body text / footer never touch the animal (24 px clearance)
  * headline behind the animal stays readable (<= 15% of any line hidden)"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
import numpy as np
W, H, M = 1080, 1350, 72
MASKS = Path(__file__).resolve().parent / "masks"
FONTS = Path(__file__).resolve().parents[2] / "fonts"
def font(n, s): return ImageFont.truetype(str(FONTS / n), s)

def place(path, lift=None, prefer="top"):
    im = Image.open(path).convert("RGB")
    if lift:
        g, s = lift; im = im.point(lambda v: int(255 * (v / 255) ** (1 / g))); im = ImageEnhance.Color(im).enhance(s)
    mk = Image.open(MASKS / (Path(path).stem + ".png")).convert("L").resize(im.size)
    sc = max(W / im.width, H / im.height); sw, sh = round(im.width * sc), round(im.height * sc)
    im, mk = im.resize((sw, sh), Image.LANCZOS), mk.resize((sw, sh), Image.BILINEAR)
    m = np.asarray(mk).astype(np.float32) / 255
    if 0.05 < m.max() < 0.95: m = np.clip(m / m.max(), 0, 1)        # faint cut-outs (e.g. crocodile in water): normalise
    total = max((m > 0.45).sum(), 1)
    best = None
    for x in range(0, sw - W + 1, 8) or [0]:
        for y in range(0, sh - H + 1, 8) or [0]:
            loss = (1 - (m[y:y + H, x:x + W] > 0.45).sum() / total) if (m > 0.45).any() else 0.0
            ys = np.where((m[y:y + H, x:x + W] > 0.45).any(1))[0]
            if ys.size == 0 and total > 1: continue
            room = (ys.min() if prefer == "top" else H - ys.max()) if ys.size else H      # free space on the preferred side
            key = (round(loss, 3) > 0.01, -room, abs(x + W / 2 - sw / 2))
            if best is None or key < best[0]: best = (key, x, y, loss)
    _, x, y, loss = best
    return im.crop((x, y, x + W, y + H)), m[y:y + H, x:x + W], loss

def ink(size, xy, text, fnt, **kw):
    """binary mask of the glyph pixels of a text draw"""
    t = Image.new("L", size); ImageDraw.Draw(t).text(xy, text, font=fnt, fill=255, **kw); return np.asarray(t) > 60

class Slide:
    def __init__(self, path, lift=None, prefer="top"):
        self.img, self.mask, self.loss = place(path, lift, prefer)
        self.animal = self.mask > 0.45
        hard = Image.fromarray((self.animal * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(49))
        self.keepout = np.asarray(hard) > 0                       # animal + 24 px clearance
        self.taken = np.zeros((H, W), bool); self.ops = []; self.report = {"crop_loss": round(self.loss, 4)}

    def _free(self, box, allow_animal=False):
        x0, y0, x1, y1 = [int(v) for v in box]
        if x0 < 40 or y0 < 30 or x1 > W - 40 or y1 > H - 30: return False
        if self.taken[y0:y1, x0:x1].any(): return False
        return allow_animal or not self.keepout[y0:y1, x0:x1].any()

    def headline(self, lines, y_range=(40, 1000), max_hidden=0.15, scales=(1.0, 0.88, 0.76, 0.66)):
        """lines: [(text, font, colour)]; one block, may sit BEHIND the animal. Tries left/right alignment and
        smaller sizes; picks the highest position (then largest size) whose ink is <= max_hidden behind the animal."""
        d = ImageDraw.Draw(self.img)
        for sc in scales:
            ls = [(t, font(Path(f.path).name, int(f.size * sc)), c) for t, f, c in lines]
            hts = [d.textbbox((0, 0), t, font=f)[3] for t, f, c in ls]
            wid = max(d.textlength(t, font=f) for t, f, c in ls); blk = sum(int(h * 1.02) for h in hts)
            if wid > W - 2 * M: continue
            best = None
            for y in range(y_range[0], min(y_range[1], H - 120 - blk), 8):
                for align in ("left", "right"):
                    x = M if align == "left" else W - M - wid
                    if not self._free((x, y, x + wid, y + blk), allow_animal=True): continue
                    worst, yy = 0.0, y
                    for (t, f, c), h in zip(ls, hts):          # every line must stay readable on its own
                        g = ink((W, H), (x, yy), t, f); hid = g & self.animal
                        worst = max(worst, hid.sum() / max(g.sum(), 1))
                        if hid.any():                           # ...and no single letter more than 40% hidden
                            cx = x
                            for ch in t:
                                cw = d.textlength(ch, font=f); col = slice(int(cx), int(cx + cw) + 1)
                                gi = g[:, col].sum()
                                if gi and hid[:, col].sum() / gi > 0.40: worst = 1.0
                                cx += cw
                        yy += int(h * 1.02)
                    r = worst
                    if r <= max_hidden: best = (x, y, r); break
                if best: break
            if best:
                x, y, r = best; yy = y
                for (t, f, c), h in zip(ls, hts):
                    self.ops.append(("behind", (x, yy), t, f, c)); yy += int(h * 1.02)
                self.taken[y:y + blk, int(x):int(x + wid)] = True
                self.report.update(headline_hidden=round(r, 3), headline_scale=sc)
                self.head_x = x
                return y + blk
        raise AssertionError("no place for headline")

    def headline_any(self, variants, **kw):
        """try several line-break variants (wide first, then narrow stacked columns)"""
        errs = []
        for v in variants:
            try: return self.headline(v, **kw)
            except AssertionError as e: errs.append(str(e))
        raise AssertionError("no place for headline (all variants)")

    def body(self, text_lines, fnt0, colour, near_y, gap=20, line_h=None, widths=(936, 660, 540, 440, 360, 300), wrap=True):
        """body text: never on the animal; tries full width, then narrower columns left/right, nearest to near_y;
        steps the font down (x0.9, x0.8) only if nothing fits"""
        d = ImageDraw.Draw(self.img)
        for scale in (1.0, 0.9, 0.8):
            fnt = font(Path(fnt0.path).name, int(fnt0.size * scale)); lh = line_h or int(fnt.size * 1.42)
            r = self._body_try(d, text_lines, fnt, colour, near_y, gap, lh, widths, wrap)
            if r is not None: return r
        raise AssertionError("no free space for body text")

    def _body_try(self, d, text_lines, fnt, colour, near_y, gap, line_h, widths, wrap):
        cands = []
        for wdt in widths:
            lines = []
            for para in text_lines:
                if not wrap: lines.append(para); continue
                cur = ""
                for w_ in para.split(" "):
                    t = (cur + " " + w_).strip()
                    if d.textlength(t, font=fnt) <= wdt: cur = t
                    else: lines.append(cur); cur = w_
                lines.append(cur)
            real_w = max(d.textlength(l, font=fnt) for l in lines); blk = len(lines) * line_h
            for x in (M, W - M - real_w):
                for y in range(30, H - 110 - blk, 6):
                    if self._free((x - 6, y - 6, x + real_w + 6, y + blk + 6)):
                        cands.append((abs(y - (near_y + gap)) + (0 if wdt == widths[0] else 40), x, y, lines, blk, real_w))
        if not cands: return None
        _, x, y, lines, blk, real_w = min(cands, key=lambda c: c[0])
        for i, l in enumerate(lines): self.ops.append(("front", (x, y + i * line_h), l, fnt, colour))
        self.taken[int(y) - 6:int(y + blk) + 6, int(x) - 6:int(x + real_w) + 6] = True
        return y + blk

    def footer(self, left, right, fnt, arrow_font=None):
        """handle bottom-left + page/arrow bottom-right; each dropped if it would touch the animal"""
        d = ImageDraw.Draw(self.img); y = H - 66
        if left:
            w_ = d.textlength(left, font=fnt)
            if self._free((M, y, M + w_, y + 34)): self.ops.append(("front", (M, y), left, fnt, (255, 255, 255)))
        if right:
            w_ = d.textlength(right, font=fnt)
            if self._free((W - M - w_, y, W - M, y + 34)): self.ops.append(("front", (W - M - w_, y), right, fnt, (255, 255, 255)))
            else: self.report["page_number"] = "dropped (animal)"

    def render(self):
        img = self.img.copy()
        # soft local shadow under every text op (photo only; the animal is restored on top afterwards)
        sh = Image.new("L", (W, H)); sd = ImageDraw.Draw(sh)
        for kind, xy, t, f, c in self.ops:
            b = sd.textbbox(xy, t, font=f); sd.rectangle((b[0] - 28, b[1] - 22, b[2] + 28, b[3] + 22), fill=255)
        sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(34))).astype(np.float32)[..., None] / 255 * 0.55
        base = np.asarray(img).astype(np.float32); img = Image.fromarray((base * (1 - sh)).clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for kind, xy, t, f, c in self.ops:
            if kind == "behind": d.text(xy, t, font=f, fill=c)
        a = np.clip((self.mask - 0.35) / 0.3, 0, 1)[..., None]       # animal back on top of the headline
        img = Image.fromarray((np.asarray(img).astype(np.float32) * (1 - a) + np.asarray(self.img).astype(np.float32) * a).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for kind, xy, t, f, c in self.ops:
            if kind == "front": d.text(xy, t, font=f, fill=c)
        # final check: no front text pixel on the animal
        front = np.zeros((H, W), bool)
        for kind, xy, t, f, c in self.ops:
            if kind == "front": front |= ink((W, H), xy, t, f)
        assert not (front & self.animal).any(), "front text touches the animal"
        assert self.loss <= 0.01, f"animal cut off ({self.loss:.1%})"
        return img
