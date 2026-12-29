#!/usr/bin/env python3
"""Capture the December 29 official US charts using the validated daily pipeline."""

import daily_update_20261228 as pipeline


DATE, STAMP, PREV, BASELINE = "2026-12-29", "20261229", "20261228", "2026-09-30"


if __name__ == "__main__":
    for module in (pipeline, pipeline.ed):
        module.DATE, module.STAMP, module.PREV, module.BASELINE = DATE, STAMP, PREV, BASELINE
    pipeline.main()
