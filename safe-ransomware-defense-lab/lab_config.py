from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
LAB_DATA = BASE_DIR / "lab_data"
SANDBOX = LAB_DATA / "sandbox"
SNAPSHOTS = LAB_DATA / "snapshots"
REPORT_PATH = LAB_DATA / "incident_report.json"

@dataclass
class DetectorTuning:
    burst_window_seconds: int = 5
    burst_write_threshold: int = 25   # N writes within window
    entropy_threshold: float = 7.5    # Shannon entropy per byte (0-8)
    suspicious_extensions: tuple[str, ...] = (".locked", ".encrypted", ".payme", ".deadbolt")

@dataclass
class Scenario:
    benign_files: int = 50
    malicious_wave_files: int = 120
    ratio_renames: float = 0.4
    ratio_extension_flips: float = 0.4
    ratio_writes: float = 0.2

TUNING = DetectorTuning()
SCENARIO = Scenario()
