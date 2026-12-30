#!/usr/bin/env python3
"""Capture the December 30 official US charts."""
import daily_update_20261228 as pipeline

DATE, STAMP, PREV, BASELINE = "2026-12-30", "20261230", "20261229", "2026-10-01"

if __name__ == "__main__":
    for module in (pipeline, pipeline.ed):
        module.DATE, module.STAMP, module.PREV, module.BASELINE = DATE, STAMP, PREV, BASELINE
    pipeline.main()
