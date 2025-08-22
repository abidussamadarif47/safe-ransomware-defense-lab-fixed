from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass
from .backup import BackupManager

@dataclass
class ResponseActions:
    block_further_events: bool = False
    restore_from_snapshot: bool = False
    message: str = ""

class Responder:
    def __init__(self, backup: BackupManager):
        self.backup = backup
        self.last_snapshot: Path | None = None
        self.blocked = False
    def preemptive_snapshot(self):
        self.last_snapshot = self.backup.snapshot()
        return self.last_snapshot
    def respond(self, severity: str) -> ResponseActions:
        actions = ResponseActions()
        if severity in ("medium", "high"):
            actions.block_further_events = True
            self.blocked = True
        if severity == "high" and self.last_snapshot:
            ok = self.backup.restore(self.last_snapshot)
            actions.restore_from_snapshot = bool(ok)
            actions.message = "High severity: events blocked; sandbox restored from latest snapshot."
        elif severity == "medium":
            actions.message = "Medium severity: events blocked; snapshot available for manual restore."
        else:
            actions.message = "Low severity: monitoring."
        return actions
