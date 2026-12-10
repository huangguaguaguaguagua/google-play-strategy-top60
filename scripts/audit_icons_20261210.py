#!/usr/bin/env python3
"""Audit the 2026-12-10 official icons against local static assets."""

from pathlib import Path

source_path = Path(__file__).with_name("audit_icons_20261125.py")
source = source_path.read_text(encoding="utf-8")
source = source.replace('2026-11-25", "20261125', '2026-12-10", "20261210')
source = source.replace("ThreadPoolExecutor(max_workers=16)", "ThreadPoolExecutor(max_workers=4)").replace("timeout=8", "timeout=30")
source = source.rsplit('\nrun("googlePlay"', 1)[0]
namespace = {"__file__": __file__, "__name__": "audit_helpers"}
exec(compile(source, __file__, "exec"), namespace)
namespace["run"]("googlePlay", "data/games-20261210.json", "assets/manifest.json", "data/icon-audit-google-2026-12-10.json")
namespace["run"]("ios", "data/ios-games-20261210.json", "assets/ios-manifest.json", "data/icon-audit-ios-2026-12-10.json")
