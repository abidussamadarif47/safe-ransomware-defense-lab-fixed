from __future__ import annotations
from pathlib import Path
import random, time, os
from core.events import Event, now

BENIGN_WORDS = [
    "report", "meeting", "notes", "budget", "draft", "todo", "summary", "outline",
]

class EventGenerator:
    def __init__(self, sandbox: Path, benign_files: int, malicious_wave_files: int,
                 ratio_renames: float, ratio_extension_flips: float, ratio_writes: float):
        self.sandbox = sandbox
        self.benign_files = benign_files
        self.malicious_wave_files = malicious_wave_files
        self.ratio = (ratio_renames, ratio_extension_flips, ratio_writes)
        self.sandbox.mkdir(parents=True, exist_ok=True)

    def _mkfile(self, name: str) -> Path:
        p = self.sandbox / name
        p.write_text("This is a benign document.\n")
        return p

    def benign_phase(self):
        for i in range(self.benign_files):
            name = f"{random.choice(BENIGN_WORDS)}_{i}.txt"
            p = self._mkfile(name)
            time.sleep(0.005)
            yield Event(now(), "write", p, {"sample": b"benign data\n"})

    def malicious_like_phase(self):
        n = self.malicious_wave_files
        ops = ["rename", "extension_flip", "write"]
        weights = list(self.ratio)
        files = list(self.sandbox.glob("*.txt"))
        if not files:
            for i in range(10):
                files.append(self._mkfile(f"seed_{i}.txt"))
        for _ in range(n):
            f = random.choice(files)
            op = random.choices(ops, weights=weights, k=1)[0]
            if op == "rename":
                new = f.with_name(f.stem + f"_v{random.randint(2,999)}" + f.suffix)
                f.rename(new)
                f = new
                yield Event(now(), "rename", f, {})
            elif op == "extension_flip":
                new_ext = random.choice([".locked", ".encrypted", ".payme"])  # suspicious-looking for detection demo
                new = f.with_suffix(new_ext)
                f.rename(new)
                f = new
                yield Event(now(), "extension_flip", f, {"new_ext": new_ext})
            else:  # write
                sample = os.urandom(1024)  # high-entropy bytes
                with open(f, "ab") as fh:
                    fh.write(b"X")
                yield Event(now(), "write", f, {"sample": sample})
            time.sleep(0.002)
