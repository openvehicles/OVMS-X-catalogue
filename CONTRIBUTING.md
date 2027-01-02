# Contributing

Send a pull request. Everything is accepted under the MIT licence, pictures included, so only add artwork that you made or may share under it.

## Add a vehicle

1. Make `vehicles/<maker-model>/`, in lower case with hyphens.
2. Add six PNG files: `side`, `top` and `map`, each as `<view>-image.png` and `<view>-mask.png`. The car points to the right in `side`, and up in `top`. Cut out the background and the shadow on the ground. The picture and its mask must have the same size. Then run `python3 tools/shade.py <your-car>`, which adds the `shade` and `light` files. Commit those too. For the wheels, add the outlines of both rims to `tools/wheels.json`, list the finishes as `wheels` in `vehicle.json`, and run `python3 tools/wheels.py <your-car>`.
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
   | `types` | Codes from the metric `v.type`. At least one must be in `types.json` |
   | `alternative` | `true` if another car already uses the code |
   | `plugs` | The charging plugs it usually has. The README lists the words |
   | `credit` | Credit line, if the artwork needs one |

4. Optional: `model.glb`, a 3D model whose paint is a separate material named `paint`.

Larger pictures are welcome: 1200 x 600 for `side` looks sharp on a phone.

## Add or correct a type

Edit `types.json`, sorted by `code`. The README explains the words of `can`. List only what the firmware really does: look at the `Command...` functions and the metrics that its `vehicle_*` component sets.

## Add a panel

Copy a file in `panels/` and change it. The app shows every panel by itself on the cars that it suits, so make one only when it helps most owners.

| Field | Meaning |
|:--|:--|
| `types` | Only for these type codes. Leave it out for any car |
| `order` | Its usual place, lowest first. The owner can change it |
| `needs` | Only for a car that can do one of `can`, or has reported one of `reports`, and can do none of `cannot`. Also possible on a single widget |

| Widget | Needs |
|:--|:--|
| `speedometer`, `gauge`, `bar` | One metric, `min` and `max`; optional `warn` |
| `battery`, `value`, `status` | One metric |
| `list` | Up to 6 metrics |
| `history` | One metric and a `span`: `10m`, `1h`, `24h`, `7d`, `30d` or `90d` |
| `barchart` | One metric with many values, or a daily total with a `span` in days |
| `tyres`, `climate`, `map` | Nothing |
| `button` | `label` and `command`; `confirm` asks first. See below |

Every widget also needs a `size`: `half` or `full`. `history`, `barchart` and `map` can be `tall`.

Prefer a built-in button: `does` is `climate`, `charge`, `lock`, `valet`, `chargeLimit`, `chargeCurrent`, `chargeMode`, `garage1` to `garage3`, `wake` or `status`. It shows the state, a press changes it, and it is left out for a car that cannot do it. `command` is then only for versions of the app before 5.0.2, so choose a harmless one.

For another command, `metrics` shows a reading on the button, `input` asks for a value that takes the place of `{input}`, `actions` sends another command while a reading has a certain value, and `only` says when it can be pressed. The fields are described in `catalogue.schema.json`.

## Check and build

```
python3 -m venv .venv
.venv/bin/pip install jsonschema
.venv/bin/python tools/build.py
```

Commit `catalogue.json` with your change. To see the result, run `python3 -m http.server` and open <http://localhost:8000>.
