from __future__ import annotations
from dataclasses import dataclass
from .rules import BurstWritesRule, ExtensionWaveRule, EntropySpikeRule, CanaryTouchRule

@dataclass
class Decision:
    alert: bool
    severity: str
    reasons: list

class Detector:
    def __init__(self, tuning):
        self.rules = [
            CanaryTouchRule(),
            BurstWritesRule(tuning.burst_window_seconds, tuning.burst_write_threshold),
            ExtensionWaveRule(tuning.suspicious_extensions),
            EntropySpikeRule(tuning.entropy_threshold),
        ]
    def feed(self, evt):
        results = []
        for r in self.rules:
            out = r.feed(evt)
            if out:
                results.append(out)
        if not results:
            return None
        # If any critical rule triggered, alert
        if any(rr.triggered and rr.name in {"CanaryTouch", "ExtensionWave", "BurstWrites", "EntropySpike"} for rr in results):
            sev = "high" if any(rr.triggered and rr.confidence >= 0.8 for rr in results) else "medium"
            return Decision(True, sev, results)
        return Decision(False, "low", results)
