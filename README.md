# OVMS-X catalogue

Vehicle pictures and standard panels for the OVMS-X app. They are kept outside the app so that it stays small, and so that a car or a panel can be added without an app update.

The repository is published as a website with GitHub Pages. The app reads `catalogue.json` and downloads only the files it needs. `index.html` shows every car in any paint colour.

## Structure

| Path | Content |
|:--|:--|
| `vehicles/<maker-model>/` | One car: `vehicle.json`, its pictures and an optional 3D model |
| `panels/<name>.json` | One standard panel, for any car or for certain types |
| `catalogue.json` | The list the app reads. Built by `tools/build.py`; do not edit it |
| `catalogue.schema.json` | The format of `catalogue.json` |
| `tools/build.py` | Checks everything and builds `catalogue.json` |
| `index.html` | Preview page |

To add or change something, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Vehicles

Each car has three views, and may have a fourth, each with a picture and a mask of the same size.

| View | Usual size | Used for |
|:--|:--|:--|
| `side` | 600 x 300 | Main picture |
| `top` | 300 x 600 | Tyres, doors and other status from above |
| `map` | 100 x 100 | Map marker |
| `hero` | 1100 wide, WebP | Optional. The main screen shows it instead of `side` |

The mask holds only the painted panels, in grey, and is transparent elsewhere. In a `hero` mask, green is the light on the paint and red is the reflection.

`tools/shade.py` makes two more files from each mask: `shade`, where the paint is darker, and `light`, where it is brighter. An app draws four layers and needs only the transparency of the last three:

1. the picture;
2. the mask, filled with the owner's colour;
3. `shade`, filled with a shadow colour;
4. `light`, filled with a highlight colour.

So the flat parts have exactly the chosen colour. The other two colours are worked out from it in OKLCH, in the way real paint behaves. If a screen cannot show one, its chroma is lowered.

| Colour | Lightness | Chroma | Hue |
|:--|:--|:--|:--|
| Shadow | 0.42 L | 0.72 C | As the paint. Yellow and orange turn up to 28 degrees towards red, because they would look olive or brown otherwise |
| Highlight | L + 0.7 (1 - L) | 0.45 C, up to 0.7 C for yellow and orange | As the paint |

The code is in `index.html`.

`wheels` lists the finishes an owner can choose: `silver`, `black` and, for cars that were sold with them, `covers`. The main picture (`hero`, or `side` without one) has a transparent file for each, drawn last. Without a choice the wheels stay as pictured. `tools/wheels.py` makes the files from the rim outlines in `tools/wheels.json`. The covers are drawn in the style of a factory cover and are not exact copies.

`types` are the codes a car reports in the metric `v.type`. The app looks for an exact match, then for the longest code that the reported type starts with, and otherwise shows the `generic` car. A car marked `alternative` shares its code with another one. The owner can choose it, but the app never picks it by itself.

`paints` lists the factory colours, with approximate screen values: a picture cannot show metallic paint exactly. Most names come from the pictures of the older Android and iOS apps. Corrections are welcome.

## Panels

A panel is a list of widgets, placed in order at `half` or `full` width. Metrics have their standard OVMS names. A panel without `types` suits any car. The app copies a panel when the user adds it, so later changes here do not alter it.

## Rules for apps

- Read `catalogue.json` at most once a day, and keep downloaded files on the device.
- Paths are relative to the address of `catalogue.json`.
- Add the start of the file's hash to the address, for example `side-image.png?v=a63dc002`, so that a cache cannot return an older file. Check the SHA-256 after the download.
- Ignore widget types and fields you do not know.
- `version` rises only for a change that an existing app cannot read.
- Folder and panel names are permanent once published, because apps store them.

## Licence

The code, the panels and the catalogue format are under the [MIT licence](LICENSE). The vehicle pictures are not covered by it: they come from the OVMS-X prototype and their origin is not fully recorded. The `hero` pictures are AI-generated renders made for this project. A car's `credit` field names the source where it is known.
