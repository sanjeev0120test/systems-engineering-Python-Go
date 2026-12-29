"""Smoke test for python.common imports — used by verify_setup.ps1."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from python.common.logging_setup import new_trace_id  # noqa: E402
from python.common.paths import sample_data_path  # noqa: E402

assert len(new_trace_id()) == 16
assert sample_data_path("logs", "access.log").exists()
print("imports ok")
