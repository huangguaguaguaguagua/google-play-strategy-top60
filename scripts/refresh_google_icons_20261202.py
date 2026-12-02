#!/usr/bin/env python3
import base64, io, json, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
audit = json.loads((ROOT / "data/icon-audit-google-2026-12-02.json").read_text())
bundle = {}
for row in audit["results"]:
    if row["status"] != "review":
        continue
    request = urllib.request.Request(row["officialUrl"] + "=s256-rw", headers={"User-Agent":"Mozilla/5.0"})
    raw = urllib.request.urlopen(request, timeout=30).read()
    image = Image.open(io.BytesIO(raw)).convert("RGB")
    image.thumbnail((192, 192), Image.Resampling.LANCZOS)
    output = io.BytesIO()
    image.save(output, format="WEBP", quality=82, method=6)
    bundle[row["assetKey"]] = "data:image/webp;base64," + base64.b64encode(output.getvalue()).decode()

path = ROOT / "assets/google-icons-refresh-20261202.json"
path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + "\n")
manifest_path = ROOT / "assets/manifest.json"
manifest = json.loads(manifest_path.read_text())
name = path.name
if name not in manifest["files"]:
    manifest["files"].append(name)
manifest["date"] = "2026-12-02"
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
print("refreshed", sorted(bundle))
