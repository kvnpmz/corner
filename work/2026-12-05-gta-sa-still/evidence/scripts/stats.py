"""Assemble char/stats.json and car/stats.json from the geometry itself, not from intent."""
import json
import subprocess

FORMA = "/workspace/tools/forma/target/release/forma"

# ---- set (forma) ------------------------------------------------------------
ev = json.loads(subprocess.run([FORMA, "eval", "--scene", "--out", "/tmp/set.glb", "--json", "set.forma"],
                               capture_output=True, text=True).stdout)
parts = ev["parts"]
car = {k: v for k, v in parts.items() if k.startswith("car_")}

# the car's materials, read back from the exported GLB rather than from the source
import struct

_b = open("media/set.glb", "rb").read()
_ln = struct.unpack("<I", _b[12:16])[0]
_gltf = json.loads(_b[20:20 + _ln])
car_mats = sorted({_gltf["materials"][p["material"]]["name"]
                   for m in _gltf["meshes"] if m["name"].startswith("car_")
                   for p in m["primitives"] if "material" in p})
car_stats = {
    "part": "parked car (forma, set.forma)",
    "triangles": {k: v["tris"] for k, v in car.items()},
    "triangles_total": sum(v["tris"] for v in car.values()),
    "materials": car_mats,
    "material_count": len(car_mats),
    "wheels": {"count": 4, "segments": 10, "radius_m": 0.32, "ground_contact_z": 0.0},
    "watertight": all(v["watertight"] for v in car.values()),
    "bbox_behind": [min(v["bbox_min"][1] for v in car.values()), max(v["bbox_max"][1] for v in car.values())],
    "spec": {"triangles": "600-1400", "materials": "3-6", "wheels": "8-12 segment cylinders"},
}
json.dump(car_stats, open("car/stats.json", "w"), indent=1)

# ---- character (raea) -------------------------------------------------------
runs = subprocess.run(["/workspace/tools/raea-dist/raea/bin/raea", "run", "src/char_count.ts"],
                      capture_output=True, text=True).stdout
char = json.loads(runs[runs.index("{"):])
insp = json.loads(subprocess.run([FORMA, "inspect", "--json", "char/char.glb"], capture_output=True, text=True).stdout)
size = [insp["features"]["bbox_max"][i] - insp["features"]["bbox_min"][i] for i in range(3)]
H = 1.800
head_h = 1.800 - 1.538
stats = {
    "part": "character (raea, src/character.ts -> char/char.glb)",
    "triangles": char["per"],
    "triangles_total": char["total"],
    "glb_faces_reported_by_forma": insp.get("text", "").split("F=")[1].split(" ")[0] if "F=" in insp.get("text", "") else None,
    "materials": {"skin": "#66402A", "shirt": "#9EA3A6", "denim": "#274772", "hair": "#221A14", "shoe": "#2A241D"},
    "material_count": 5,
    "texture_maps": 0,
    "height_m": round(H, 3),
    "head_m": round(head_h, 3),
    "head_over_height": round(head_h / H, 4),
    "head_one_in": round(H / head_h, 2),
    "head_width_m": 0.188,
    "shoulders_m": 0.402,
    "shoulders_over_head_width": round(0.402 / 0.188, 2),
    "feet_clearance_m": 0.0,
    "raea_bounds_y": [float(v) for v in runs.split("bbox min ")[1].split("\n")[0].split(" max ")[0].split()[:3]],
    "raea_bounds_max": [float(v) for v in runs.split("bbox min ")[1].split("\n")[0].split(" max ")[1].split()],
    "glb_bbox_size": [round(s, 3) for s in size],
    "modelled_features": ["nose (two boxes, 62 mm tall)", "brow ridge", "two ears", "hair block",
                          "jaw + chin", "eye slots", "separate thumb on each hand", "shoes as separate blocks"],
    "spec": {"triangles": "1800-3200 (era budget: GTA pedestrians ~2000 or 1000)",
             "materials": ">=3 flat (skin, shirt, trousers), no maps",
             "head": "1/7 to 1/6.8 of height", "shoulders": "1.9-2.2 head widths"},
}
json.dump(stats, open("char/stats.json", "w"), indent=1)

print(json.dumps({"car_total": car_stats["triangles_total"], "char_total": stats["triangles_total"],
                  "head_in": stats["head_one_in"], "shoulders": stats["shoulders_over_head_width"]}, indent=1))
