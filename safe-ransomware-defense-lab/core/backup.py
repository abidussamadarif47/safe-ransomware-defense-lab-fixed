from __future__ import annotations
from pathlib import Path
import os, shutil, time

class BackupManager:
    def __init__(self, sandbox: Path, snapshots_dir: Path):
        self.sandbox = sandbox
        self.snapshots = snapshots_dir
        self.snapshots.mkdir(parents=True, exist_ok=True)
    def snapshot(self) -> Path:
        ts = time.strftime("%Y%m%d-%H%M%S")
        dest = self.snapshots / f"snap_{ts}"
        shutil.copytree(self.sandbox, dest, dirs_exist_ok=True)
        return dest
    def restore(self, snap_path: Path):
        if not snap_path.exists():
            return False
        # clear sandbox, then copy back
        for p in list(self.sandbox.glob("**/*")):
            if p.is_file():
                try: p.unlink()
                except Exception: pass
        for root, _, files in os.walk(snap_path):
            root_p = Path(root)
            rel = root_p.relative_to(snap_path)
            target_root = self.sandbox / rel
            target_root.mkdir(parents=True, exist_ok=True)
            for f in files:
                src = root_p / f
                dst = target_root / f
                shutil.copy2(src, dst)
        return True
