# Safe Ransomware Defense Simulator (Python)

Educational, defense-only lab. Uses synthetic events to mimic ransomware-like patterns in a controlled sandbox.
**This project never encrypts or harms real files.** It operates only within `lab_data/sandbox`.

## Run
```bash
python -V          # ensure 3.10+
python main.py
```

## What you’ll see
- Creation of a sandbox with canary files
- A replay of synthetic events (writes/renames/extension flips) **inside** the sandbox only
- Real-time rule evaluations
- Automatic snapshot before risky activity
- Simulated response actions (block further events, restore snapshot)
- An incident report written to `./lab_data/incident_report.json`

## Safety
- No external network, no process tampering, no encryption routines
- Only touches `./lab_data/sandbox`

## Customize
Open `lab_config.py` to tune thresholds and scenario.

## Tests
```bash
python -m pytest -q   # if you have pytest; otherwise run tests/test_rules.py directly
```
