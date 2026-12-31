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

The mask holds only the painted panels, in grey, and is transparent elsewhere. The app tints the mask with the owner's colour and draws it over the picture.

The `hero` mask carries more: green is the light on the paint, red is the reflection. With a paint `p` (each channel 0 to 1), `lum = 0.3r + 0.59g + 0.11b` and `lift = 0.1 + 0.25 (1 - lum)`, a channel is `(1.4p + 0.143 lift) green + (1 + lift)(0.55 + 0.45 lum) red`. This keeps reflections white on any colour.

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
