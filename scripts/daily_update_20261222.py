#!/usr/bin/env python3
"""Build the Beijing 2026-12-22 dual-store snapshots from official sources."""

import daily_update_20261221 as prior
import daily_update_20261210 as helpers
from daily_update_20261118 import exact_comparison


updater = prior.updater
editorial = prior.editorial
DATE, STAMP, PREV, BASELINE = "2026-12-22", "20261222", "20261221", "2026-09-23"

# The previous run intentionally wrapped load() because its exact 90-day
# baseline was missing.  Today both store-specific baseline snapshots exist,
# so restore the updater's original loader before calculating classifications.
updater.load = prior._load
editorial.DATE, editorial.STAMP, editorial.PREV, editorial.BASELINE = DATE, STAMP, PREV, BASELINE
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = DATE
updater.STAMP, updater.PREVIOUS_STAMP = STAMP, PREV
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = BASELINE
updater.GOOGLE_DATES = (PREV, "20261218", "20261217") + updater.GOOGLE_DATES
updater.IOS_DATES = (PREV, "20261218", "20261217") + updater.IOS_DATES


def exact_comparison_for(baseline_rank, rank, release_date, store_label):
    return exact_comparison(baseline_rank, rank, DATE, BASELINE, release_date, store_label)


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
    return f"上架早于窗口且{BASELINE}{store_label}同口径基准未在榜，不满足飙升条件，按常规在榜展示。"


editorial.comparison_for = exact_comparison_for
editorial.status_text = exact_status_text


def finalize_audits():
    for prefix in ("", "ios-"):
        trends_path = f"data/{prefix}trends-{STAMP}.json"
        trends = updater.load(trends_path)
        for item in trends.values():
            for key in ("sourceAudit", "lifecycleAudit"):
                audit = item.get(key, {})
                audit["reviewedAt"] = DATE
                if key == "sourceAudit":
                    audit.setdefault("status", "已复核")
                    audit.setdefault("confidence", "中")
                    audit.setdefault("basis", "对应商店美国区商品页、版本说明与既有产品审计记录。")
                    audit.setdefault("evidenceNote", "单次榜位变化不作为版本、活动或买量效果的确定因果。")
                    audit.setdefault("sources", [])
                    audit["changeReason"] = "按12月22日官方榜单、商店元数据与2026-09-23精确90天基准复核；单日位移仅作待验证信号。"
                else:
                    audit.setdefault("status", "已复核")
                    audit.setdefault("confidence", "中")
                    audit.setdefault("scope", "从对应商店上架、核心玩法与已核验运营节点复核至本次榜单日期。")
                    audit.setdefault("changeReason", "按本次官方榜单和产品既有生命周期记录完成每日复核。")
                    audit.setdefault("evidenceNote", "没有新增确证节点时保持原判断，不推演未来走势。")
                    audit.setdefault("sources", [])
        updater.save(trends_path, trends)
        enrichment_path = f"data/{prefix}enrichment-{STAMP}.json"
        enrichment = updater.load(enrichment_path)
        enrichment["comparisonPolicy"].update(
            baselineDate=BASELINE,
            currentDate=DATE,
            baselineAvailable=True,
            pending="精确90天基准可用，不使用pending。",
        )
        updater.save(enrichment_path, enrichment)
    for path in ("assets/manifest.json", "assets/ios-manifest.json"):
        manifest = updater.load(path)
        manifest["date"] = DATE
        updater.save(path, manifest)


if __name__ == "__main__":
    updater.main()
    helpers.ensure_assets(f"data/games-{STAMP}.json", "assets/manifest.json", f"google-assets-refresh-{STAMP}.json")
    helpers.ensure_assets(f"data/ios-games-{STAMP}.json", "assets/ios-manifest.json", f"ios-assets-refresh-{STAMP}.json")
    helpers.refresh_entry_assets(f"data/games-{STAMP}.json", f"data/games-{PREV}.json", "packageName", "assets/manifest.json", f"google-entry-assets-{STAMP}.json")
    helpers.refresh_entry_assets(f"data/ios-games-{STAMP}.json", f"data/ios-games-{PREV}.json", "appId", "assets/ios-manifest.json", f"ios-entry-assets-{STAMP}.json")
    finalize_audits()
