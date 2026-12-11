#!/usr/bin/env python3
"""Build the Beijing 2026-12-11 dual-store snapshots from official sources."""

import daily_update_20261210 as prior
from daily_update_20260820 import comparison


updater = prior.updater
editorial = prior.editorial
DATE, STAMP, PREV, BASELINE = "2026-12-11", "20261211", "20261210", "2026-09-12"
editorial.DATE, editorial.STAMP, editorial.PREV, editorial.BASELINE = DATE, STAMP, PREV, BASELINE
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = DATE
updater.STAMP, updater.PREVIOUS_STAMP = STAMP, PREV
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = BASELINE
updater.GOOGLE_DATES = (PREV, "20261209") + updater.GOOGLE_DATES
updater.IOS_DATES = (PREV, "20261209") + updater.IOS_DATES

_load = updater.load


def load_with_missing_weekend_baseline(path):
    if path in (
        "data/history/google-play/2026-09-12.json",
        "data/history/ios/2026-09-12.json",
    ):
        return {"rankings": []}
    return _load(path)


updater.load = load_with_missing_weekend_baseline


def comparison_for(_baseline_rank, rank, release_date, _store_label):
    return comparison(None, rank, DATE, BASELINE, True, release_date)


def status_text(game, store_label, basis):
    comp = game["comparison90d"]
    if comp["status"] == "new":
        text = f"按{basis}{game.get('releaseDateIso','')}计算，归类为近三个月新上榜。"
        if comp.get("releaseDateConflict"):
            text += "当前官方上架字段与更早历史在榜记录冲突；标签仅反映当前字段，不代表首次全球上线。"
        return text
    return (
        f"上架早于90天窗口；缺少{BASELINE}{store_label}同口径完整TOP60基准，"
        "内部保留pending并按常规在榜展示。"
    )


editorial.comparison_for = comparison_for
editorial.status_text = status_text


def finalize_audits():
    for prefix in ("", "ios-"):
        trends_path = f"data/{prefix}trends-{STAMP}.json"
        trends = updater.load(trends_path)
        for item in trends.values():
            for key in ("sourceAudit", "lifecycleAudit"):
                audit = item.get(key, {})
                audit["reviewedAt"] = DATE
                if key == "sourceAudit":
                    audit["changeReason"] = "按12月11日官方榜单、商店元数据与缺失的周末90天基准复核；单日位移仅作待验证信号。"
        updater.save(trends_path, trends)
        enrichment_path = f"data/{prefix}enrichment-{STAMP}.json"
        enrichment = updater.load(enrichment_path)
        enrichment["comparisonPolicy"].update(
            baselineDate=BASELINE,
            currentDate=DATE,
            baselineAvailable=False,
            normal="不满足新品条件；缺少精确基准的较老产品内部保留pending，页面按常规展示。",
            pending=f"缺少{BASELINE}精确同口径完整TOP60基准；上架更早的产品内部保留pending，页面按常规展示。",
        )
        updater.save(enrichment_path, enrichment)
    for path in ("assets/manifest.json", "assets/ios-manifest.json"):
        manifest = updater.load(path)
        manifest["date"] = DATE
        updater.save(path, manifest)


if __name__ == "__main__":
    updater.main()
    prior.ensure_assets(f"data/games-{STAMP}.json", "assets/manifest.json", f"google-assets-refresh-{STAMP}.json")
    prior.ensure_assets(f"data/ios-games-{STAMP}.json", "assets/ios-manifest.json", f"ios-assets-refresh-{STAMP}.json")
    prior.refresh_entry_assets(f"data/games-{STAMP}.json", f"data/games-{PREV}.json", "packageName", "assets/manifest.json", f"google-entry-assets-{STAMP}.json")
    prior.refresh_entry_assets(f"data/ios-games-{STAMP}.json", f"data/ios-games-{PREV}.json", "appId", "assets/ios-manifest.json", f"ios-entry-assets-{STAMP}.json")
    finalize_audits()
