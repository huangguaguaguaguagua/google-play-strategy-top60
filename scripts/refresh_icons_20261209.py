#!/usr/bin/env python3
"""Refresh official icons flagged by the 2026-12-09 visual audit."""

import base64, io, json, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def refresh(store, manifest_name, audit_name, bundle_name):
    audit = json.loads((ROOT / audit_name).read_text())
    bundle = {}
    for row in audit["results"]:
        if row["status"] != "review":
            continue
        url = row["officialUrl"]
        if "googleusercontent.com" in url:
            url += "=s256-rw"
        req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=30).read()
        image = Image.open(io.BytesIO(raw)).convert("RGB")
        image.thumbnail((192, 192), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        image.save(output, format="WEBP", quality=82, method=6)
        bundle[row["assetKey"]] = "data:image/webp;base64," + base64.b64encode(output.getvalue()).decode()
    path = ROOT / "assets" / bundle_name
    path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + "\n")
    manifest_path = ROOT / "assets" / manifest_name
    manifest = json.loads(manifest_path.read_text())
    if bundle and bundle_name not in manifest["files"]:
        manifest["files"].append(bundle_name)
    manifest["date"] = "2026-12-09"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(store, sorted(bundle))


refresh("googlePlay", "manifest.json", "data/icon-audit-google-2026-12-09.json", "google-icons-refresh-20261209.json")
refresh("ios", "ios-manifest.json", "data/icon-audit-ios-2026-12-09.json", "ios-icons-refresh-20261209.json")
