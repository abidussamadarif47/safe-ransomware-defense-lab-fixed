from pathlib import Path
from lab_config import SANDBOX, SNAPSHOTS, REPORT_PATH, TUNING, SCENARIO
from core.events import EventBus
from core.canary import CanaryManager
from core.detector import Detector
from core.backup import BackupManager
from core.response import Responder
from core.reporter import Reporter
from simulator.generator import EventGenerator

# Console helpers
def banner(msg: str):
    print("\n" + "="*len(msg))
    print(msg)
    print("="*len(msg))

def main():
    SANDBOX.mkdir(parents=True, exist_ok=True)
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)

    bus = EventBus()
    canary = CanaryManager(SANDBOX, bus)
    canary.create()

    detector = Detector(TUNING)
    backup = BackupManager(SANDBOX, SNAPSHOTS)
    responder = Responder(backup)
    reporter = Reporter(REPORT_PATH)

    gen = EventGenerator(
        SANDBOX,
        SCENARIO.benign_files,
        SCENARIO.malicious_wave_files,
        SCENARIO.ratio_renames,
        SCENARIO.ratio_extension_flips,
        SCENARIO.ratio_writes,
    )

    timeline = []

    def handle_event(evt):
        nonlocal timeline
        # pass-through: canary touch simulation
        if evt.etype != "touch" and canary.is_canary(evt.path):
            canary.on_fs_touch(evt.path)
        decision = detector.feed(evt)
        if decision and decision.alert:
            print(f"[ALERT:{decision.severity}] reasons = {[r.name for r in decision.reasons]}")
            actions = responder.respond(decision.severity)
            print(f" -> Response: {actions.message}")
        timeline.append({
            "ts": evt.ts,
            "etype": evt.etype,
            "path": str(evt.path),
        })

    bus.subscribe(handle_event)

    banner("Preemptive snapshot before activity")
    snap = responder.preemptive_snapshot()
    print(f"Snapshot created: {snap}")

    banner("Benign phase")
    for evt in gen.benign_phase():
        bus.publish(evt)

    banner("Malicious-like phase (synthetic)")
    for evt in gen.malicious_like_phase():
        if responder.blocked:
            print("Event stream blocked by responder.")
            break
        bus.publish(evt)

    banner("Incident Report")
    reporter.write(timeline)
    print(f"Report saved to: {REPORT_PATH}")

if __name__ == "__main__":
    main()
