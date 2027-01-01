#!/usr/bin/env python3
"""Collect the January 1 charts without substituting for a missing 90-day baseline."""
import daily_update_20261225 as missing
import daily_update_20261228 as history

DATE, STAMP, PREV, BASELINE = "2027-01-01", "20270101", "20261231", "2026-10-03"
original_finalize = missing.finalize_store


def finalize(prefix, key, name, games, source, verified=None):
    original_finalize(prefix, key, name, games, source, verified)
    path = f"data/{prefix}enrichment-{STAMP}.json"
    enrichment = missing.u.load(path)
    enrichment["comparisonPolicy"]["pending"] = f"缺少{BASELINE}精确同口径快照；上架早于窗口的产品内部待判定，页面按常规展示。"
    missing.u.save(path, enrichment)


if __name__ == "__main__":
    for module in (missing, history, missing.ed):
        module.DATE, module.STAMP, module.PREV, module.BASELINE = DATE, STAMP, PREV, BASELINE
    missing.records = history.records
    missing.finalize_store = finalize
    missing.main()
