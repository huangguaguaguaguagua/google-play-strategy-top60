#!/usr/bin/env python3
"""Capture, enrich and validate the two official US charts for 2026-12-24."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import daily_update_20261223 as prior
from daily_update_20260820 import lookup, data_uri
from daily_update_20260821 import play_metadata
from daily_update_20261118 import exact_comparison

DATE, STAMP, PREV, BASELINE = "2026-12-24", "20261224", "20261223", "2026-09-25"
u, ed = prior.updater, prior.editorial
ed.DATE, ed.STAMP, ed.PREV, ed.BASELINE = DATE, STAMP, PREV, BASELINE


def records(prefix, key):
    def read(stamp):
        return u.records(*(f"data/{prefix}{kind}-{stamp}.json" for kind in ("games", "enrichment", "trends")), key)
    current, history = read(PREV), {}
    for path in sorted(Path("data").glob(f"{prefix}games-2026*.json"), reverse=True):
        stamp = path.stem.rsplit("-", 1)[1]
        if "20261124" <= stamp < PREV and all(Path(f"data/{prefix}{kind}-{stamp}.json").exists() for kind in ("enrichment", "trends")):
            for pid, row in read(stamp).items():
                history.setdefault(pid, row)
    return current, history


def compare(rank90, rank, release, label):
    if not release:
        raise ValueError(f"{label} #{rank} has no verified release date")
    return exact_comparison(rank90, rank, DATE, BASELINE, release, label)


def today_status(game, store, basis):
    comp = game["comparison90d"]
    if comp["status"] == "new":
        return f"按{basis} {game['releaseDateIso']}归类为近三个月新上榜。" + ("当前字段与早期在榜记录冲突，不代表首次上线。" if comp.get("releaseDateConflict") else "")
    if comp["status"] == "surge":
        return f"较同店{BASELINE}精确基准上升{comp['delta']}位，属于近三个月飙升。"
    return "按该店精确90天基准归为常规在榜。"


def check_rows(rows, key):
    assert [x["rank"] for x in rows] == list(range(1, 61)) and len({str(x[key]) for x in rows}) == 60


def refresh_assets(games, previous, key, manifest_path, stem, force, pool):
    manifest = u.load(manifest_path)
    manifest["files"] = [name for name in manifest["files"] if not name.startswith(f"{stem}-{STAMP}-")]
    old = {str(g[key]): g for g in previous}
    local = {}
    for part in manifest["files"]:
        local.update(u.load("assets/" + part))
    jobs = {}
    for game in games:
        pid = str(game[key])
        for suffix, field, size in (("icon", "rankIconUrl", (256, 256)), ("store", "screenshotUrl", (720, 960))):
            k, url = f"{int(game['assetRank']):02d}_{suffix}", game[field]
            def asset_identity(value):
                # Google CDN transforms (e.g. =s0-br30, =w1052-h592) do not change the source image identity.
                return (value or "").split("=", 1)[0] if key == "packageName" else value
            if pid in force or k not in local or (pid in old and asset_identity(url) != asset_identity(old[pid].get(field))):
                jobs[k] = pool.submit(data_uri, url, size)
    values = {k: future.result() for k, future in jobs.items()}
    values = {k:v for k,v in values.items() if local.get(k) != v}
    entries = list(values.items())
    for i in range(0, len(entries), 8):
        part = f"{stem}-{STAMP}-{i//8+1:02d}.json"
        u.save("assets/" + part, dict(entries[i:i+8]))
        if part not in manifest["files"]:
            manifest["files"].append(part)
    manifest["date"] = DATE
    u.save(manifest_path, manifest)


def get_play_metadata(package):
    try:
        return play_metadata(package)
    except Exception as exc:
        return {"error": str(exc)}


def main():
    ed.source_records, ed.comparison_for, ed.status_text = records, compare, today_status
    with ThreadPoolExecutor(max_workers=10) as pool:
        google = pool.submit(u.fetch_top_grossing_strategy)
        apple = pool.submit(u.parse_ios)
        google = google.result()
        apple_url, updated, apple_rows = apple.result()
        assert google["dataDate"] == DATE, google["dataDate"]
        apple_date = datetime.fromisoformat(updated).astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat()
        if apple_date != DATE:
            raise RuntimeError(f"Apple数据源尚未更新：RSS {updated}，北京时间 {apple_date}；保留上一份有效快照。")
        check_rows(google["rows"], "packageName")
        check_rows(apple_rows, "appId")
        for name, rows in (("Google", google["rows"]), ("iOS", apple_rows)):
            print(name, [(i, rows[i-1]["gameName"]) for i in (1, 25, 60)], flush=True)
        lookup_future = pool.submit(lookup, [str(row["appId"]) for row in apple_rows])
        metadata_jobs = {r["packageName"]: pool.submit(get_play_metadata, r["packageName"]) for r in google["rows"]}
        ios_meta = lookup_future.result()
        assert all(ios_meta.get(str(r["appId"]), {}).get("releaseDate") for r in apple_rows), "Apple Lookup releaseDate missing"
        ed.lookup = lambda _ids: ios_meta
        ios_games, _ = ed.build_ios(apple_rows, apple_url, updated)
        google_current, google_history = records("", "packageName")
        source_google = {**google_history, **google_current}
        release_overrides = {}
        for r in google["rows"]:
            pid = r["packageName"]
            info = metadata_jobs[pid].result()
            if pid not in google_current:
                assert info.get("released") and info.get("icon") and info.get("screenshot") != info.get("icon"), (pid, info)
            if info.get("released"):
                release_overrides[pid] = info["released"]
            elif pid not in source_google or not source_google[pid][0].get("releaseDateIso"):
                raise RuntimeError(f"Google product-page release date unavailable: {pid}")
            if info.get("icon"):
                r["iconUrl"] = info["icon"]
            if info.get("screenshot") and info["screenshot"] != info.get("icon"):
                r["screenshotUrl"] = info["screenshot"]
        def refreshed_records(prefix, key):
            values = deepcopy((google_current, google_history))
            for records_set in values:
                for pid in records_set.keys() & release_overrides.keys():
                    game = records_set[pid][0]
                    game["releaseDateIso"] = game["releaseDate"] = release_overrides[pid]
            return values
        ed.source_records = refreshed_records
        google_games, audit = ed.build_google(google["rows"], google)
        print("Google metadata verified fresh:", len(release_overrides), "AppBrain audit:", audit, flush=True)
        for prefix, key, name, games, manifest, source in (
            ("", "packageName", "google-play", google_games, "assets/manifest.json", google["sourceEndpoint"]),
            ("ios-", "appId", "ios", ios_games, "assets/ios-manifest.json", apple_url),
        ):
            previous = u.load(f"data/{prefix}games-{PREV}.json")
            entrants = {str(g[key]) for g in games} - {str(g[key]) for g in previous}
            refresh_assets(games, previous, key, manifest, f"{name}-refresh-assets", entrants, pool)
            trends_path = f"data/{prefix}trends-{STAMP}.json"
            trends = u.load(trends_path)
            for g in games:
                item = trends[str(g["rank"])]
                sec = item["sections"]
                item["summary"] = "\n".join(f"{label}：{sec[field]}" for label, field in (("趋势","development"),("关键转折","turningPoints"),("主力素材","creative")))
                for field in ("sourceAudit", "lifecycleAudit"):
                    item[field]["reviewedAt"] = DATE
                    item[field]["changeReason"] = "用本店官方来源、相邻榜位及精确90天基准复核；没有新证据时保留既有生命周期判断。"
                    if len({s.get("url") for s in item[field].get("sources", [])}) <= 1 and item[field].get("confidence") == "高":
                        item[field]["confidence"] = "中"
                if g["comparison90d"]["status"] == "new":
                    comp = g["comparison90d"]
                    comp["evidenceUrl"] = g["storeUrl"] if not prefix else f"https://itunes.apple.com/lookup?id={g[key]}&country=us"
                    if not prefix:
                        for snapshot in sorted(Path("data/history/google-play").glob("*.json"), reverse=True):
                            if snapshot.stem >= g["releaseDateIso"]:
                                continue
                            old_game = next((x for x in u.load(str(snapshot))["rankings"] if x[key] == g[key]), None)
                            if old_game:
                                comp["releaseDateConflict"] = {"status":"source-metadata-conflict","historicalRank":old_game["rank"],"historicalDate":snapshot.stem,"historicalSnapshot":str(snapshot),"note":"当前Google商品页released字段与同包名更早在榜记录冲突；仅按本次官方字段分类，不认定为首次全球上线。"}
                                comp["evidence"] += " 当前released与同包名早期在榜快照不一致，保留冲突证据。"
                                item["sections"]["rankPath"] += " 当前美国区released与早期同包名在榜记录冲突；该标签不代表首次上线。"
                                break
            u.save(trends_path, trends)
            u.save(f"data/{prefix}games-{STAMP}.json", games)
            enrich_path = f"data/{prefix}enrichment-{STAMP}.json"
            enrich = u.load(enrich_path)
            enrich["comparisonPolicy"].update(baselineDate=BASELINE, currentDate=DATE, baselineAvailable=True)
            u.save(enrich_path, enrich)
            history_path = f"data/history/{name}/{DATE}.json"
            history = u.load(history_path)
            history.update(device="Android" if not prefix else "iPhone", sourceEndpoint=source)
            if not prefix:
                history["capturedAt"] = google["capturedAt"]
                history["releaseMetadataAudit"] = {"freshlyVerified":len(release_overrides),"reusedVerifiedFields":len(games)-len(release_overrides)}
            else:
                history["updated"] = updated
            u.save(history_path, history)


if __name__ == "__main__":
    main()
