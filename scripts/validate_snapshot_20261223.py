#!/usr/bin/env python3
"""Offline integrity checks for the reviewed 2026-12-23 dual-store release."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def asset_map(path):
    manifest = load(path)
    values = {}
    for filename in manifest["files"]:
        values.update(load("assets/" + filename))
    return manifest, values


brief = load("data/market-brief-20261223.json")
assert brief["date"] == "2026-12-23"
assert len(brief["marketNews"]) == 10
assert [x["rank"] for x in brief["marketNews"]] == list(range(1, 11))
assert all(x["url"].startswith("https://") for x in brief["marketNews"])
assert sum(x["type"] == "判断" for x in brief["closing"]) == 3
assert sum(x["type"] == "关注" for x in brief["closing"]) == 3

settings = (
    ("googlePlay", "", "packageName", "assets/manifest.json", {"new":0,"surge":12,"normal":48,"pending":0}, ("Kingshot","Tiles Survive!","Game of Thrones: Conquest ™")),
    ("ios", "ios-", "appId", "assets/ios-manifest.json", {"new":1,"surge":12,"normal":47,"pending":0}, ("Kingshot","The Tower - Idle Tower Defense","Fire Emblem Heroes")),
)
for store, prefix, key, manifest_path, expected, anchors in settings:
    games = load(f"data/{prefix}games-20261223.json")
    prior = load(f"data/{prefix}games-20261222.json")
    enrichment = load(f"data/{prefix}enrichment-20261223.json")
    trends = load(f"data/{prefix}trends-20261223.json")
    history_store = "google-play" if store == "googlePlay" else "ios"
    history = load(f"data/history/{history_store}/2026-12-23.json")
    manifest, assets = asset_map(manifest_path)
    assert len(games) == len(history["rankings"]) == 60
    assert len({str(x[key]) for x in games}) == 60
    assert [x["rank"] for x in games] == list(range(1, 61))
    assert tuple(games[i-1]["gameName"] for i in (1,25,60)) == anchors
    assert enrichment["comparisonPolicy"]["baselineDate"] == "2026-09-24"
    assert enrichment["comparisonPolicy"]["baselineAvailable"] is True
    counts = {status:sum(x["comparison90d"]["status"] == status for x in games) for status in expected}
    assert counts == expected, (store, counts)
    assert all(x["comparison90d"]["baselineDate"] == "2026-09-24" for x in games)
    assert all(x["comparison90d"].get("evidence") for x in games)
    assert manifest["date"] == "2026-12-23"
    assert all(str(assets.get(f"{int(x['assetRank']):02d}_icon", "")).startswith("data:image/") for x in games)
    assert all(str(assets.get(f"{int(x['assetRank']):02d}_store", "")).startswith("data:image/") for x in games)
    for game in games:
        trend = trends[str(game["rank"])]
        assert trend["summary"].count("趋势：") == trend["summary"].count("关键转折：") == trend["summary"].count("主力素材：") == 1
        assert trend["summary"].count("\n") == 2
        assert trend["sourceAudit"]["reviewedAt"] == "2026-12-23"
        assert trend["lifecycleAudit"]["reviewedAt"] == "2026-12-23"
        assert trend["sourceAudit"].get("sources")
    products = brief["rankingDynamics"][store]["products"]
    current_ids, prior_ids = {str(x[key]) for x in games}, {str(x[key]) for x in prior}
    assert {x["productId"] for x in products if x["changeType"] == "entry"} == current_ids - prior_ids
    assert {x["productId"] for x in products if x["changeType"] == "exit"} == prior_ids - current_ids
    print(store, counts, "cards", len(products), "anchors", anchors)

bundles = [brief["iconBundle"], *brief["iconOverrideBundles"]]
icons = {}
for bundle in bundles:
    icons.update(load(bundle))
cards = brief["rankingDynamics"]["googlePlay"]["products"] + brief["rankingDynamics"]["ios"]["products"]
assert len(cards) == 19
assert all(str(icons.get(x["iconKey"], "")).startswith("data:image/") for x in cards)
manifest = load("reports/manifest.json")
dates = [x["date"] for x in manifest["reports"]]
assert dates == sorted(dates, reverse=True) and len(dates) == len(set(dates))
assert dates[:2] == ["2026-12-23", "2026-12-22"]
assert (ROOT / brief["downloads"]["markdown"]).exists()
assert brief["globalStrategyRevenue"] == load("data/sensortower-global-strategy-revenue-latest.json")
assert brief["globalStrategyRevenue"]["period"] == "2026-11"

google_history = load("data/history/google-play/2026-12-23.json")
ios_history = load("data/history/ios/2026-12-23.json")
assert google_history["sourceMethod"].startswith("Google Play PlayStoreUi / vyAe2")
assert google_history["sourceEndpoint"].startswith("https://play.google.com/_/PlayStoreUi/data/batchexecute")
assert google_history["sourceCapturedAt"] == "2026-12-23T09:50:44+08:00"
assert google_history["crossCheck"]["sourceRole"] == "audit-only"
assert (google_history["crossCheck"]["overlapCount"], google_history["crossCheck"]["sameRankCount"], google_history["crossCheck"]["maxAbsRankDifference"]) == (59,32,11)
assert ios_history["sourceUpdated"] == "2026-12-22T17:50:47-07:00"
assert ios_history["dataDate"] == "2026-12-23"

app = (ROOT / "app-20260819d.js").read_text(encoding="utf-8")
index = (ROOT / "index.html").read_text(encoding="utf-8")
assert 'CACHE_VERSION = "20261223"' in app and 'market-brief-20261223.json' in app
assert 'data/games-20261223.json' in app and 'data/ios-games-20261223.json' in app
assert app.count('date: "2026-12-23"') == 2 and app.count('baselineDate: "2026-09-24"') == 2
assert "2026-12-23 09:50:44" in app and "59款、同位32款、最大位差11位" in app
assert "2026-12-22 17:50:47" in app and "识别1款近90天新品、12款近三个月飙升" in app
assert "styles-20260819d.css?v=20261223a" in index and "app-20260819d.js?v=20261223a" in index
combined = json.dumps(load("data/trends-20261223.json"), ensure_ascii=False) + json.dumps(load("data/ios-trends-20261223.json"), ensure_ascii=False)
for phrase in ("类Thronefall移动塔防", "昼建夜守", "自由行军", "竖屏射击"):
    assert phrase in combined, phrase
print("market brief", len(cards), "cards", len(brief["marketNews"]), "news", len(bundles), "icon bundles; reports and Sensor consistent")
