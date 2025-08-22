from pathlib import Path
from time import time
from core.rules import BurstWritesRule, ExtensionWaveRule, EntropySpikeRule, CanaryTouchRule
from core.events import Event

TS = lambda: time()

def test_burst_writes_rule():
    r = BurstWritesRule(window_seconds=5, threshold=3)
    e = Event(TS(), "write", Path("/tmp/x"), {"sample": b"abc"})
    out = [r.feed(e) for _ in range(3)]
    assert any(o and o.triggered for o in out)

def test_extension_wave_rule():
    r = ExtensionWaveRule((".locked",))
    trig = None
    for _ in range(12):
        trig = r.feed(Event(TS(), "extension_flip", Path("/tmp/x"), {"new_ext": ".locked"}))
    assert trig and trig.triggered

def test_entropy_spike_rule():
    r = EntropySpikeRule(7.0)
    high = Event(TS(), "write", Path("/tmp/x"), {"sample": bytes(range(256))})
    out = r.feed(high)
    assert out and out.confidence > 0

def test_canary_touch_rule():
    r = CanaryTouchRule()
    out = r.feed(Event(TS(), "touch", Path("/tmp/.canary"), {"canary": True}))
    assert out and out.triggered
