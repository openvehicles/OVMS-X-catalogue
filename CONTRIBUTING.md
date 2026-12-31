# Contributing

Send a pull request. Only add artwork that you made or have the right to share. Code and panels are accepted under the MIT licence.

## Add a vehicle

1. Make `vehicles/<maker-model>/`, in lower case with hyphens.
2. Add six PNG files: `side`, `top` and `map`, each as `<view>-image.png` and `<view>-mask.png`. Cut out the background. The picture and its mask must have the same size. Then run `python3 tools/shade.py <your-car>`, which adds the `shade` and `light` files. Commit those too. For the wheels, add the outlines of both rims to `tools/wheels.json`, list the finishes as `wheels` in `vehicle.json`, and run `python3 tools/wheels.py <your-car>`.
3. Add `vehicle.json`:

   ```json
   {
     "name": "Nissan Leaf",
     "types": ["NL"]
   }
   ```

   | Field | Meaning |
   |:--|:--|
   | `name` | Shown in the app |
   | `types` | Codes from the metric `v.type` |
   | `alternative` | `true` if another car already uses the code |
   | `credit` | Credit line, if the artwork needs one |

4. Optional: `model.glb`, a 3D model whose paint is a separate material named `paint`.

Larger pictures are welcome: 1200 x 600 for `side` looks sharp on a phone.

## Add a panel

Copy a file in `panels/` and change it. Leave `types` out if the panel suits any car.

| Widget | Needs |
|:--|:--|
| `speedometer`, `gauge`, `bar` | One metric, `min` and `max`; optional `warn` |
| `battery`, `value`, `status` | One metric |
| `list` | Up to 6 metrics |
| `history` | One metric and a `span`: `10m`, `1h`, `24h` or `7d` |
| `barchart` | One metric with many values, or a daily total with a `span` in days |
| `tyres`, `map` | Nothing |
| `button` | `label` and `command`; `confirm` asks first |

Every widget also needs a `size`: `half` or `full`.

## Check and build

```
python3 -m venv .venv
.venv/bin/pip install jsonschema
.venv/bin/python tools/build.py
```

Commit `catalogue.json` with your change. To see the result, run `python3 -m http.server` and open <http://localhost:8000>.
