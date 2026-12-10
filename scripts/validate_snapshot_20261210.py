#!/usr/bin/env python3
"""Offline integrity checks for the reviewed 2026-12-10 dual-store release."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def asset_map(manifest_path):
    values = {}
    manifest = load(manifest_path)
    for filename in manifest["files"]:
        values.update(load("assets/" + filename))
    return manifest, values


brief = load("data/market-brief-20261210.json")
assert brief["date"] == "2026-12-10"
assert len(brief["marketNews"]) == 10
assert [item["rank"] for item in brief["marketNews"]] == list(range(1, 11))
assert all(str(item["url"]).startswith("https://") for item in brief["marketNews"])
assert sum(item["type"] == "判断" for item in brief["closing"]) == 3
assert sum(item["type"] == "关注" for item in brief["closing"]) == 3

settings = (
    ("googlePlay", "", "packageName", "assets/manifest.json", {"new": 2, "surge": 9, "normal": 49, "pending": 0}, ("Kingshot", "The Grand Mafia", "Last Shelter: Survival")),
    ("ios", "ios-", "appId", "assets/ios-manifest.json", {"new": 2, "surge": 11, "normal": 47, "pending": 0}, ("Kingshot", "Tiles Survive!", "Draft Showdown")),
)

for store, prefix, key, manifest_path, expected, anchors in settings:
    games = load(f"data/{prefix}games-20261210.json")
    prior = load(f"data/{prefix}games-20261209.json")
    enrichment = load(f"data/{prefix}enrichment-20261210.json")
    trends = load(f"data/{prefix}trends-20261210.json")
    history_store = "google-play" if store == "googlePlay" else "ios"
    history = load(f"data/history/{history_store}/2026-12-10.json")
    manifest, assets = asset_map(manifest_path)
    assert len(games) == len(history["rankings"]) == 60
    assert len({str(game[key]) for game in games}) == 60
    assert [game["rank"] for game in games] == list(range(1, 61))
    assert tuple(games[index - 1]["gameName"] for index in (1, 25, 60)) == anchors
    assert enrichment["comparisonPolicy"]["baselineDate"] == "2026-09-11"
    assert enrichment["comparisonPolicy"]["baselineAvailable"] is True
    counts = {status: sum(game["comparison90d"]["status"] == status for game in games) for status in expected}
    assert counts == expected, (store, counts)
    assert all(game["comparison90d"]["baselineDate"] == "2026-09-11" for game in games)
    assert all(str(game["comparison90d"].get("evidence", "")).strip() for game in games)
    assert manifest["date"] == "2026-12-10"
    assert all(str(assets.get(f"{int(game['assetRank']):02d}_icon", "")).startswith("data:image/") for game in games)
    assert all(str(assets.get(f"{int(game['assetRank']):02d}_store", "")).startswith("data:image/") for game in games)
    for game in games:
        trend = trends[str(game["rank"])]
        assert all(label in trend["summary"] for label in ("趋势：", "关键转折：", "主力素材："))
        assert trend["sourceAudit"]["reviewedAt"] == "2026-12-10"
        assert trend["lifecycleAudit"]["reviewedAt"] == "2026-12-10"
        assert trend["sourceAudit"].get("sources")
    audit = load(f"data/icon-audit-{'google' if store == 'googlePlay' else 'ios'}-2026-12-10.json")
    assert audit["rowCount"] == audit["matched"] == 60
    assert audit["review"] == audit["networkErrors"] == audit["missingLocal"] == 0
    products = brief["rankingDynamics"][store]["products"]
    current_ids, prior_ids = {str(x[key]) for x in games}, {str(x[key]) for x in prior}
    assert {x["productId"] for x in products if x["changeType"] == "entry"} == current_ids - prior_ids
    assert {x["productId"] for x in products if x["changeType"] == "exit"} == prior_ids - current_ids
    print(store, "rows=60", counts, "cards", len(products), "anchors", anchors)

assert brief["status"]["googlePlay"]["baselineAvailable"] is True
assert brief["status"]["ios"]["baselineAvailable"] is True
bundles = [brief["iconBundle"], *brief["iconOverrideBundles"]]
icons = {}
for bundle in bundles:
    icons.update(load(bundle))
cards = brief["rankingDynamics"]["googlePlay"]["products"] + brief["rankingDynamics"]["ios"]["products"]
assert len(cards) == 14
assert all(str(icons.get(item["iconKey"], "")).startswith("data:image/") for item in cards)

reports = load("reports/manifest.json")
dates = [item["date"] for item in reports["reports"]]
assert dates == sorted(dates, reverse=True) and len(dates) == len(set(dates))
assert dates[:2] == ["2026-12-10", "2026-12-09"]
assert (ROOT / brief["downloads"]["markdown"]).exists()
assert brief["globalStrategyRevenue"] == load("data/sensortower-global-strategy-revenue-latest.json")
assert brief["globalStrategyRevenue"]["period"] == "2026-11"

google_history = load("data/history/google-play/2026-12-10.json")
ios_history = load("data/history/ios/2026-12-10.json")
assert google_history["sourceMethod"].startswith("Google Play PlayStoreUi / vyAe2")
assert google_history["sourceEndpoint"].startswith("https://play.google.com/_/PlayStoreUi/data/batchexecute")
assert google_history["sourceCapturedAt"] == "2026-12-10T09:12:30+08:00"
assert google_history["crossCheck"]["sourceRole"] == "audit-only"
assert google_history["crossCheck"]["overlapCount"] == 59
assert google_history["crossCheck"]["sameRankCount"] == 30
assert google_history["crossCheck"]["maxAbsRankDifference"] == 4
assert ios_history["sourceUpdated"] == "2026-12-09T17:07:39-07:00"
assert ios_history["dataDate"] == "2026-12-10"

app = (ROOT / "app-20260819d.js").read_text(encoding="utf-8")
index = (ROOT / "index.html").read_text(encoding="utf-8")
assert 'CACHE_VERSION = "20261210"' in app and 'market-brief-20261210.json' in app
assert 'data/games-20261210.json' in app and 'data/ios-games-20261210.json' in app
assert app.count('date: "2026-12-10"') == 2
assert app.count('baselineDate: "2026-09-11"') == 2
assert "2026-12-10 09:12:30" in app and "59款、同位30款、最大位差4位" in app
assert "2026-12-09 17:07:39" in app and "按Apple Lookup releaseDate识别2款" in app
assert 'styles-20260819d.css?v=20261210' in index and 'app-20260819d.js?v=20261210' in index
assert next(game for game in load("data/games-20261210.json") if game["packageName"] == "com.lavalabs.horderush")["comparison90d"]["classificationBasis"] == "releaseDate"
combined_trends = json.dumps(load("data/trends-20261210.json"), ensure_ascii=False) + json.dumps(load("data/ios-trends-20261210.json"), ensure_ascii=False)
assert "类Thronefall移动塔防" in combined_trends
assert "自由行军" in combined_trends
assert "竖屏射击" in combined_trends
print("market brief", len(cards), "cards", len(brief["marketNews"]), "news", len(bundles), "icon bundles; reports and Sensor consistent")
