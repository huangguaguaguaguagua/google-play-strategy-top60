#!/usr/bin/env python3
"""Build the Beijing 2026-12-18 dual-store snapshots from official sources."""

import daily_update_20261217 as prior
import daily_update_20261210 as helpers
from daily_update_20260820 import comparison


updater = prior.updater
editorial = prior.editorial
DATE, STAMP, PREV, BASELINE = "2026-12-18", "20261218", "20261217", "2026-09-19"

editorial.DATE, editorial.STAMP, editorial.PREV, editorial.BASELINE = DATE, STAMP, PREV, BASELINE
updater.CAPTURE = updater.GOOGLE_DATE = updater.IOS_DATE = DATE
updater.STAMP, updater.PREVIOUS_STAMP = STAMP, PREV
updater.GOOGLE_BASELINE = updater.IOS_BASELINE = BASELINE
updater.GOOGLE_DATES = (PREV, "20261216", "20261215") + updater.GOOGLE_DATES
updater.IOS_DATES = (PREV, "20261216", "20261215") + updater.IOS_DATES

_load = updater.load


def load_with_missing_weekend_baseline(path):
    if path in (
        "data/history/google-play/2026-09-19.json",
        "data/history/ios/2026-09-19.json",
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
                    audit.setdefault("status", "已复核")
                    audit.setdefault("confidence", "中")
                    audit.setdefault("basis", "对应商店美国区商品页、版本说明与既有产品审计记录。")
                    audit.setdefault("evidenceNote", "单次榜位变化不作为版本、活动或买量效果的确定因果。")
                    audit.setdefault("sources", [])
                    audit["changeReason"] = "按12月18日官方榜单、商店元数据与缺失的周末90天基准复核；单日位移仅作待验证信号。"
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
    helpers.ensure_assets(f"data/games-{STAMP}.json", "assets/manifest.json", f"google-assets-refresh-{STAMP}.json")
    helpers.ensure_assets(f"data/ios-games-{STAMP}.json", "assets/ios-manifest.json", f"ios-assets-refresh-{STAMP}.json")
    helpers.refresh_entry_assets(f"data/games-{STAMP}.json", f"data/games-{PREV}.json", "packageName", "assets/manifest.json", f"google-entry-assets-{STAMP}.json")
    helpers.refresh_entry_assets(f"data/ios-games-{STAMP}.json", f"data/ios-games-{PREV}.json", "appId", "assets/ios-manifest.json", f"ios-entry-assets-{STAMP}.json")
    finalize_audits()
