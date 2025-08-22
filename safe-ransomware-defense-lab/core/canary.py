from __future__ import annotations
from pathlib import Path
import os, secrets
from .events import Event, EventBus, now

CANARY_PREFIX = ".canary_"

class CanaryManager:
    def __init__(self, sandbox: Path, bus: EventBus, count: int = 5):
        self.sandbox = sandbox
        self.bus = bus
        self.canaries = [sandbox / f"{CANARY_PREFIX}{i}_{secrets.token_hex(4)}.txt" for i in range(count)]

    def create(self):
        self.sandbox.mkdir(parents=True, exist_ok=True)
        for p in self.canaries:
            p.write_text("CANARY\n")
            try:
                os.system(f"attrib +h {p}")  # Windows hide; harmless no-op on other OS
            except Exception:
                pass

    def is_canary(self, path: Path) -> bool:
        return path.name.startswith(CANARY_PREFIX)

    def on_fs_touch(self, path: Path):
        if self.is_canary(path):
            self.bus.publish(Event(now(), "touch", path, {"canary": True}))
