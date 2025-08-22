from __future__ import annotations
from pathlib import Path
import json, time

class Reporter:
    def __init__(self, report_path: Path):
        self.report_path = report_path
    def write(self, timeline: list[dict]):
        doc = {
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "timeline": timeline,
        }
        self.report_path.parent.mkdir(parents=True, exist_ok=True)
        self.report_path.write_text(json.dumps(doc, indent=2))
