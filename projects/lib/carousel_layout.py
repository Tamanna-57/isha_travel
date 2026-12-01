"""Full-bleed carousel layout (Isha, 1 Dec: real photo only, no blurred backgrounds; text must never cover an animal,
and no animal may be cut off). Each photo has a hand-measured animal box (fractions of the original image).
place(): crops the photo to 1080x1350 so the animal is whole and pushed away from the text side.
check(): asserts the animal is fully inside the frame and no text box intersects it. A slide that fails does not build."""
from PIL import Image, ImageEnhance
import numpy as np
W, H = 1080, 1350
# animal boxes (x0, y0, x1, y1) as fractions of the source image; None = no animal in the photo
ANIMAL = {
    "tiger_road.jpg": (0.18, 0.29, 0.70, 0.90), "misty_tiger.jpg": (0.38, 0.66, 0.62, 0.93),
    "kingfisher_moss.jpg": (0.54, 0.55, 0.78, 0.88), "dawn_src.jpg": None, "dholes.jpg": (0.22, 0.33, 0.80, 0.88),
    "littlebird.jpg": (0.33, 0.28, 0.62, 0.57), "mongoose.jpg": (0.08, 0.28, 0.52, 0.78),
    "tiger_lookup.jpg": (0.08, 0.32, 0.64, 1.0), "duck.jpg": (0.30, 0.12, 0.50, 0.52),
}

def place(path, text_side, lift=None):
    """returns (image 1080x1350, animal box in slide pixels or None)"""
    im = Image.open(path).convert("RGB")
    if lift:
        g, s = lift; im = im.point(lambda v: int(255 * (v / 255) ** (1 / g))); im = ImageEnhance.Color(im).enhance(s)
    box = ANIMAL[path.name]
    s = max(W / im.width, H / im.height); sw, sh = round(im.width * s), round(im.height * s)
    im = im.resize((sw, sh), Image.LANCZOS)
    cx = (box[0] + box[2]) / 2 if box else 0.5
    x = int(min(max(cx * sw - W / 2, 0), sw - W))
    y = (sh - H) if text_side == "top" else 0              # top text -> show the bottom of the photo, and vice versa
    im = im.crop((x, y, x + W, y + H))
    if not box: return im, None
    return im, (box[0] * sw - x, box[1] * sh - y, box[2] * sw - x, box[3] * sh - y)

def shade(im, side, height):
    """light gradient only under the text so it reads; the photo itself is untouched elsewhere"""
    a = np.zeros((H, 1), np.float32); n = min(H, int(height * 1.35)); ramp = np.linspace(0.62, 0, n) ** 1.2
    if side == "top": a[:n, 0] = ramp
    else: a[H - n:, 0] = ramp
    return Image.fromarray((np.asarray(im).astype(np.float32) * (1 - a[..., None])).clip(0, 255).astype(np.uint8))

def check(name, animal, text_boxes, margin=12):
    if animal is None: return
    x0, y0, x1, y1 = animal
    assert x0 >= -2 and y0 >= -2 and x1 <= W + 2 and y1 <= H + 2, f"{name}: animal cut off {animal}"
    for (a, b, c, d) in text_boxes:
        assert c < x0 - margin or a > x1 + margin or d < y0 - margin or b > y1 + margin, f"{name}: text {(a,b,c,d)} covers animal {animal}"
