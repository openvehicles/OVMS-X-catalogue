"""Makes the wheel finishes of the main pictures. Needs: pip install numpy pillow scipy

  python3 tools/wheels.py                    all vehicles in tools/wheels.json
  python3 tools/wheels.py nissan-leaf ...    only these

tools/wheels.json holds, for each vehicle, the view and the outline of each rim in pixels of its picture:
centre x, centre y, half width, half height and tilt in radians. "cover": "aero" chooses the dark covers. Each finish is drawn over the picture.
Silver and black change the tone of the pictured rim. Covers are drawn: a plain disc in the style of a
factory cover, not an exact copy. They are made for cars whose vehicle.json lists "covers" in "wheels".
"""
import json, pathlib, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parent.parent
WHEELS = json.loads((ROOT / "tools/wheels.json").read_text())


def step(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def polar(shape, rim):
    """Distance from the hub (1 at the edge of the rim) and angle, as seen from the side of the car."""
    x, y, a, b, tilt = rim
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    c, s = np.cos(tilt), np.sin(tilt)
    u, v = ((xx - x) * c + (yy - y) * s) / a, (-(xx - x) * s + (yy - y) * c) / b
    return np.hypot(u, v), np.arctan2(v, u), v


def alloy(grey, radius, high, black):
    """The pictured rim in another tone. Dark gaps between the spokes stay dark."""
    inside = radius < .97
    low, top = np.percentile(grey[inside], [12, 93])
    tone = np.clip((grey - low) / max(top - low, .06), 0, 1.25)
    metal = step(.12, .5, tone)
    if black:
        surface = .045 + .10 * tone + .22 * np.clip(tone - .85, 0, 1)
    else:
        surface = .40 + .40 * tone - .10 * high
    return metal * np.clip(surface, 0, .97) + (1 - metal) * (.02 + .05 * tone)


def aero(radius, angle, high):
    """A dark grey disc with swept blades, in the style of Tesla's covers."""
    blades = 7
    turn = (angle * blades / (2 * np.pi) + .55 * radius) % 1
    slot = step(.0, .05, turn - .40) * (1 - step(.0, .05, turn - .56)) * step(.42, .5, radius) * (1 - step(.86, .91, radius))
    surface = .27 - .07 * high + .09 * (1 - turn) * step(.2, .5, radius)
    surface += .10 * np.exp(-((radius - .95) / .025) ** 2) - .10 * np.exp(-((radius - .17) / .02) ** 2)
    return surface * (1 - slot) + .035 * slot


def cover(radius, angle, high):
    """A closed disc with narrow slots near the edge and a small cap."""
    slots = 10
    turn = (angle * slots / (2 * np.pi) + .35 * radius) % 1
    slot = step(.0, .06, turn - .36) * (1 - step(.0, .06, turn - .58)) * step(.50, .56, radius) * (1 - step(.84, .89, radius))
    surface = .60 - .13 * high + .06 * np.cos(2 * np.pi * turn) * step(.3, .6, radius)
    surface += .13 * np.exp(-((radius - .94) / .03) ** 2) - .16 * np.exp(-((radius - .20) / .02) ** 2)
    return surface * (1 - slot) + .05 * slot


def main():
    for name, spec in WHEELS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        folder, view = ROOT / "vehicles" / name, spec["view"]
        picture = next(folder.glob(f"{view}-image.*"))
        image = np.asarray(Image.open(picture).convert("RGBA")).astype(float) / 255
        grey = image[..., :3] @ np.array([.3, .59, .11])
        finishes = json.loads((folder / "vehicle.json").read_text())["wheels"]
        for finish in finishes:
            tone, alpha = np.zeros(grey.shape), np.zeros(grey.shape)
            for rim in spec["rims"]:
                radius, angle, high = polar(grey.shape, rim)
                draw = aero if spec.get("cover") == "aero" else cover
                values = draw(radius, angle, high) if finish == "covers" else alloy(grey, radius, high, finish == "black")
                edge = 1.2 / min(rim[2], rim[3])  # about one pixel, against steps
                own = 1 - step(1 - edge, 1 + edge, radius)
                tone, alpha = np.where(own > alpha, values, tone), np.maximum(alpha, own)
            alpha = alpha * image[..., 3]
            data = np.dstack([tone, tone, tone * 1.02, alpha])
            data[alpha < .004] = 0
            Image.fromarray((np.clip(data, 0, 1) * 255 + .5).astype("uint8"), "RGBA").save(
                folder / f"{view}-wheels-{finish}.webp", lossless=True, quality=100, method=6)
        print(name, *finishes)


main()
