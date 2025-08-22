from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
import time

EventType = Literal["write", "rename", "extension_flip", "touch"]

@dataclass(frozen=True)
class Event:
    ts: float
    etype: EventType
    path: Path
    meta: dict

class EventBus:
    def __init__(self):
        self._subs = []
    def subscribe(self, f):
        self._subs.append(f)
    def publish(self, evt: Event):
        for f in list(self._subs):
            f(evt)

# Helper
now = lambda: time.time()
