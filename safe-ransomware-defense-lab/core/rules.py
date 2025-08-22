from __future__ import annotations
from collections import deque, Counter
from dataclasses import dataclass
from pathlib import Path
import math
from .events import Event

# === Utility: entropy ===
def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    total = len(data)
    ent = 0.0
    for c in counts.values():
        p = c / total
        ent -= p * math.log2(p)
    return ent

@dataclass
class RuleResult:
    name: str
    triggered: bool
    confidence: float
    context: dict

class BurstWritesRule:
    def __init__(self, window_seconds: int, threshold: int):
        self.window = window_seconds
        self.thr = threshold
        self.q = deque()
    def feed(self, evt: Event):
        if evt.etype != "write":
            return None
        now = evt.ts
        self.q.append(now)
        while self.q and now - self.q[0] > self.window:
            self.q.popleft()
        n = len(self.q)
        trig = n >= self.thr
        conf = min(1.0, n / max(1, self.thr))
        return RuleResult("BurstWrites", trig, conf, {"count": n, "window": self.window})

class ExtensionWaveRule:
    def __init__(self, suspicious_ext: tuple[str, ...]):
        self.suspicious = suspicious_ext
        self.count_recent = 0
    def feed(self, evt: Event):
        if evt.etype == "extension_flip":
            new_ext = evt.meta.get("new_ext")
            suspicious = new_ext in self.suspicious
            if suspicious:
                self.count_recent += 1
                conf = min(1.0, self.count_recent / 50)
                return RuleResult("ExtensionWave", self.count_recent >= 10, conf, {"seen": self.count_recent, "ext": new_ext})
        return None

class EntropySpikeRule:
    def __init__(self, threshold: float):
        self.thr = threshold
    def feed(self, evt: Event):
        if evt.etype != "write":
            return None
        sample = evt.meta.get("sample")
        if not sample:
            return None
        ent = shannon_entropy(sample)
        trig = ent >= self.thr
        conf = min(1.0, ent / max(0.01, self.thr))
        return RuleResult("EntropySpike", trig, conf, {"entropy": round(ent, 3)})

class CanaryTouchRule:
    def feed(self, evt: Event):
        if evt.etype == "touch" and evt.meta.get("canary"):
            return RuleResult("CanaryTouch", True, 1.0, {})
        return None
