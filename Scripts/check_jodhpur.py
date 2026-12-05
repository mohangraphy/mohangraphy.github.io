import json, os

ROOT = "/Users/ncm/Pictures/Mohangraphy"
f    = os.path.join(ROOT, "Scripts/photo_metadata.json")
data = json.load(open(f))

rows = [v for v in data.values() if "jodhpur" in v.get("path", "").lower()]
print(len(rows), "Jodhpur entries in photo_metadata.json\n")
for v in sorted(rows, key=lambda x: x["path"]):
    print(os.path.basename(v["path"]),
          "| cats:", v.get("categories", []),
          "| city:", v.get("city", ""), "| state:", v.get("state", ""))

folder = os.path.join(ROOT, "Photos/Jodhpur")
on_disk = os.listdir(folder) if os.path.isdir(folder) else []
tagged  = {os.path.basename(v["path"]) for v in rows}
missing = [x for x in on_disk if x.lower().endswith(('.jpg', '.jpeg')) and x not in tagged]
print("\nOn disk but NOT in metadata (%d):" % len(missing))
for x in sorted(missing):
    print("  ", x)
