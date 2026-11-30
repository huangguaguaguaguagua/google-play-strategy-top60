#!/usr/bin/env python3
"""Build the Beijing 2026-11-30 dual-store snapshots from official sources."""

import daily_update_20261127 as prior
from daily_update_20260820 import data_uri


updater = prior.updater
editorial = prior.editorial
editorial.DATE = "2026-11-30"
editorial.STAMP = "20261130"
editorial.PREV = "20261127"
editorial.BASELINE = "2026-09-01"
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = "2026-11-30"
updater.STAMP = "20261130"
updater.PREVIOUS_STAMP = "20261127"
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = "2026-09-01"
updater.GOOGLE_DATES = ("20261127",) + updater.GOOGLE_DATES
updater.IOS_DATES = ("20261127",) + updater.IOS_DATES

# The prior module temporarily overrode these hooks for a missing weekend
# baseline.  Restore the canonical loaders and 90-day comparison functions now
# that the exact 2026-09-01 same-scope snapshots exist.
updater.load = prior._load


def exact_comparison_for(baseline_rank, rank, release_date, store_label):
    return editorial.prior.exact_comparison(
        baseline_rank, rank, "2026-11-30", "2026-09-01", release_date, store_label
    )


def exact_status_text(game, store_label, basis):
    comp = game["comparison90d"]
    if comp["status"] == "new":
        text = f"按{basis}{game.get('releaseDateIso','')}计算，归类为近三个月新上榜。"
        if comp.get("releaseDateConflict"):
            text += "当前官方上架字段与更早历史在榜记录冲突；标签仅反映当前字段，不代表首次全球上线。"
        return text
    if comp["status"] == "surge":
        return f"精确90天基准#{comp['baselineRank']}，当前提升{comp['delta']}位，归类为近三个月飙升。"
    if comp.get("baselineRank") is not None:
        return f"精确90天基准#{comp['baselineRank']}，baselineRank-currentRank={comp['delta']}，按常规在榜展示。"
    return f"上架早于窗口且2026-09-01{store_label}同口径基准未在榜，不满足飙升条件，按常规在榜展示。"


editorial.comparison_for = exact_comparison_for
editorial.status_text = exact_status_text


def finalize_audits():
    for prefix in ("", "ios-"):
        trends_path = f"data/{prefix}trends-20261130.json"
        trends = updater.load(trends_path)
        for trend in trends.values():
            for key in ("sourceAudit", "lifecycleAudit"):
                audit = trend.get(key, {})
                audit["reviewedAt"] = "2026-11-30"
                if key == "sourceAudit":
                    audit["changeReason"] = "按11月30日官方榜单、精确90天基准与商店元数据复核；单日位移仅作待验证信号。"
        updater.save(trends_path, trends)

        enrichment_path = f"data/{prefix}enrichment-20261130.json"
        enrichment = updater.load(enrichment_path)
        enrichment["comparisonPolicy"].update(
            baselineDate="2026-09-01",
            currentDate="2026-11-30",
            baselineAvailable=True,
            pending=None,
        )
        updater.save(enrichment_path, enrichment)


def ensure_assets(games_path, manifest_path, filename):
    manifest = updater.load(manifest_path)
    assets = {}
    for bundle in manifest["files"]:
        assets.update(updater.load("assets/" + bundle))
    additions = {}
    for game in updater.load(games_path):
        for suffix, url, size in (
            ("icon", game.get("rankIconUrl") or game.get("iconUrl"), (256, 256)),
            ("store", game.get("screenshotUrl"), (720, 960)),
        ):
            key = f"{int(game['assetRank']):02d}_{suffix}"
            if key not in assets:
                additions[key] = data_uri(url, size)
    if additions:
        updater.save("assets/" + filename, additions)
        manifest["files"].append(filename)
    manifest["date"] = "2026-11-30"
    updater.save(manifest_path, manifest)


def refresh_entry_assets(games_path, previous_path, id_key, manifest_path, filename):
    previous_ids = {str(game[id_key]) for game in updater.load(previous_path)}
    additions = {}
    for game in updater.load(games_path):
        if str(game[id_key]) in previous_ids:
            continue
        rank = int(game["assetRank"])
        additions[f"{rank:02d}_icon"] = data_uri(game.get("rankIconUrl") or game.get("iconUrl"), (256, 256))
        additions[f"{rank:02d}_store"] = data_uri(game["screenshotUrl"], (720, 960))
    if additions:
        updater.save("assets/" + filename, additions)
        manifest = updater.load(manifest_path)
        if filename not in manifest["files"]:
            manifest["files"].append(filename)
        updater.save(manifest_path, manifest)


if __name__ == "__main__":
    updater.main()
    ensure_assets("data/games-20261130.json", "assets/manifest.json", "google-assets-refresh-20261130.json")
    ensure_assets("data/ios-games-20261130.json", "assets/ios-manifest.json", "ios-assets-refresh-20261130.json")
    refresh_entry_assets("data/games-20261130.json", "data/games-20261127.json", "packageName", "assets/manifest.json", "google-entry-assets-20261130.json")
    refresh_entry_assets("data/ios-games-20261130.json", "data/ios-games-20261127.json", "appId", "assets/ios-manifest.json", "ios-entry-assets-20261130.json")
    finalize_audits()
