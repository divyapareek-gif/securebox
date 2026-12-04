# SecureBox — Automated DevSecOps & DPDP Compliance Monitor

SecureBox is an automated security monitoring, threat correlation, and privacy compliance system for Linux hosts and containerized environments.

## Key Modules
- **`monitors/`** — Bash telemetry collectors (`linux_monitor.sh` for SSH brute-force & `/etc` permission checks; `net_monitor.sh` for unapproved listening ports) emitting standardized JSONL events via `event_logger.sh`.
- **`engine/correlator.py`** — Aggregates `logs/events.jsonl` per entity, calculates a 0–100 risk score with multi-vector correlation bonuses, and auto-blocks critical threats (`>= 75`).
- **`compliance/dpdp_audit.py`** — Enforces DPDP Act Section 8(5) technical safeguards by scanning for unmasked PII (emails, phone numbers, Aadhaar patterns) and weak file permissions (`0o004`).
- **`ci/ci_scan.sh`** — Pre-deployment gate checking Bash syntax (`bash -n`), hardcoded secrets, and Dockerfile hardening.
- **`dashboard/app.py`** — Zero-dependency live web dashboard (`http://127.0.0.1:5000`) with 5-second auto-refresh.

## Quickstart Demo
```bash
python3 dashboard/app.py &
./simulate_attack.sh
