"""Checks the catalogue and writes catalogue.json. Needs: pip install jsonschema

  python3 tools/build.py           check, then write catalogue.json
  python3 tools/build.py --check   check only; fail if catalogue.json is out of date
"""
import hashlib, json, pathlib, struct, sys
from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent
problems = []


def webp_size(data):
    if data[12:16] == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if data[12:16] == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return 1 + (bits & 0x3FFF), 1 + (bits >> 14 & 0x3FFF)
    sys.exit("a hero picture needs transparency")


def entry(path):
    data = path.read_bytes()
    out = {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if path.suffix == ".png":
        out["width"], out["height"] = struct.unpack(">II", data[16:24])
    if path.suffix == ".webp":
        out["width"], out["height"] = webp_size(data)
    return out


vehicles, owner = [], {}
for folder in sorted(p for p in (ROOT / "vehicles").iterdir() if p.is_dir()):
    car = {"id": folder.name, **json.loads((folder / "vehicle.json").read_text(encoding="utf-8")), "views": {}}
    for view in ("side", "top", "map", "hero"):
        files = {part: folder / f"{view}-{part}.{'webp' if view == 'hero' else 'png'}" for part in ("image", "mask", "shade", "light")}
        if view == "hero" and not any(f.exists() for f in files.values()):
            continue
        missing = [f.name for f in files.values() if not f.exists()]
        if missing:
            problems.append(f"{folder.name}: missing {', '.join(missing)}")
            continue
        pair = {part: entry(f) for part, f in files.items()}
        if pair["image"]["sha256"] == pair["mask"]["sha256"]:
            problems.append(f"{folder.name}: the {view} mask is a copy of the image, so paint would cover everything")
        if len({(part["width"], part["height"]) for part in pair.values()}) > 1:
            problems.append(f"{folder.name}: the {view} files differ in size")
        for finish in car.get("wheels", []):
            path = folder / f"{view}-wheels-{finish}.webp"
            if path.exists():
                pair.setdefault("wheels", {})[finish] = entry(path)
                if entry(path)["width"] != pair["image"]["width"]:
                    problems.append(f"{folder.name}: {path.name} differs in size from the picture")
        car["views"][view] = pair
    main = car["views"].get("hero") or car["views"].get("side", {})
    if set(car.get("wheels", [])) != set(main.get("wheels", {})):
        problems.append(f"{folder.name}: run tools/wheels.py, the wheel finishes do not match vehicle.json")
    if (folder / "model.glb").exists():
        car["model"] = entry(folder / "model.glb")
    if not car.get("alternative"):
        for code in car["types"]:
            if code in owner:
                problems.append(f"{code} is claimed by {owner[code]} and {folder.name}; mark one as alternative")
            owner[code] = folder.name
    vehicles.append(car)

panels = [{"id": p.stem, **json.loads(p.read_text(encoding="utf-8"))} for p in sorted((ROOT / "panels").glob("*.json"))]
types = json.loads((ROOT / "types.json").read_text(encoding="utf-8"))
codes = [t["code"] for t in types]
if codes != sorted(set(codes)):
    problems.append("types.json: the codes must be sorted, each only once")
# Codes of older firmware may be missing in types.json, but not all codes of a car.
for car in vehicles:
    if car["types"] and not any(code.startswith(known) for code in car["types"] for known in codes):
        problems.append(f"{car['id']}: none of its codes is in types.json")
catalogue = {"version": 1, "default": "generic", "vehicles": vehicles, "panels": panels, "types": types}
for error in Draft202012Validator(json.loads((ROOT / "catalogue.schema.json").read_text(encoding="utf-8"))).iter_errors(catalogue):
    problems.append(f"{error.json_path}: {error.message}")
if not any(car["id"] == catalogue["default"] for car in vehicles):
    problems.append("the default vehicle is missing")
if problems:
    sys.exit("\n".join(problems))
text = json.dumps(catalogue, indent=1, ensure_ascii=False) + "\n"
target = ROOT / "catalogue.json"
if "--check" in sys.argv:
    if not target.exists() or target.read_text(encoding="utf-8") != text:
        sys.exit("catalogue.json is out of date: run python3 tools/build.py and commit it")
else:
    target.write_text(text, encoding="utf-8")
print(f"catalogue.json: {len(vehicles)} vehicles, {len(panels)} panels, {len(types)} types")
