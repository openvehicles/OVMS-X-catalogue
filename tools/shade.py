"""Makes the shade and light maps of the vehicle pictures from their masks. Needs: pip install numpy pillow scipy

  python3 tools/shade.py                    all vehicles
  python3 tools/shade.py nissan-leaf ...    only these

A mask is grey paint. Its middle tone is the paint as chosen, darker parts go to the shade map and
brighter parts to the light map. Both maps are white; only their transparency counts.
"""
import pathlib, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parent.parent / "vehicles"
SOLID = 0.9  # mask pixels less solid than this are edges and are not measured


def smooth(grey, alpha, size):
    weight = gaussian_filter(alpha, size)
    return np.where(weight > .01, gaussian_filter(grey * alpha, size) / np.maximum(weight, .01), grey)


def smooth_steps(grey, alpha):
    """Hides the few grey steps of the old pictures, but keeps edges (a guided filter)."""
    mean, square = smooth(grey, alpha, 1.6), smooth(grey * grey, alpha, 1.6)
    spread = np.maximum(square - mean * mean, 0)
    keep = spread / (spread + .00012)
    return smooth(keep, alpha, 1.6) * grey + smooth((1 - keep) * mean, alpha, 1.6)


def from_grey(mask):
    alpha = mask[..., 3]
    grey = smooth_steps(mask[..., :3].mean(-1), alpha)
    low, middle, top = np.percentile(grey[alpha > SOLID], [8, 58, 97])
    ratio = np.log(np.maximum(grey, .01) / middle)
    # Flat pictures get more contrast, until their dark parts are half as bright as the middle.
    contrast = np.clip(np.log(.5) / min(-.05, np.log(low / middle)), 1, 3.2)
    crease = np.clip((grey - smooth(grey, alpha, 7)) / max(.03, (top - low) * .35), -1, 1)
    shade = 1 - np.exp(np.minimum(ratio * contrast, 0)) + .25 * np.maximum(-crease, 0)
    light = .45 * np.clip((grey - middle) / max(.02, top - middle), 0, 1.4) ** 1.3 + .25 * np.maximum(crease, 0)
    return shade, light


def from_hero(mask):
    """A hero mask keeps the light on the paint in green and the reflection in red."""
    paint, gloss = mask[..., 1], mask[..., 0]
    middle = np.percentile(paint[mask[..., 3] > SOLID], 72)
    # A reflection hides the paint below it, but it is not a shadow. Smoothed, so that glints get no dark rim.
    lit = smooth(np.minimum(paint + .7 * gloss, 1), mask[..., 3], 1)
    shade = 1 - (lit / middle) ** 1.6
    return shade, 1 - (1 - .35 * np.clip((paint - middle) / .35, 0, 1)) * (1 - .8 * gloss)


def save(values, alpha, path):
    data = np.round(np.clip(values, 0, .96) * alpha * 255).astype("uint8")
    image = Image.merge("LA", (Image.new("L", data.shape[::-1], 255), Image.fromarray(data)))
    if path.suffix == ".webp":
        image.convert("RGBA").save(path, lossless=True, quality=100, method=6)
    else:
        image.save(path, optimize=True)


for folder in sorted(p for p in ROOT.iterdir() if p.is_dir() and (len(sys.argv) < 2 or p.name in sys.argv[1:])):
    for path in sorted(folder.glob("*-mask.*")):
        mask = np.asarray(Image.open(path).convert("RGBA")).astype(float) / 255
        if mask[..., 3].max() <= SOLID:  # nothing to paint
            shade = light = np.zeros(mask.shape[:2])
        else:
            shade, light = (from_hero if path.name.startswith("hero") else from_grey)(mask)
        save(shade, mask[..., 3], path.with_name(path.name.replace("mask", "shade")))
        save(light, mask[..., 3], path.with_name(path.name.replace("mask", "light")))
    print(folder.name)
