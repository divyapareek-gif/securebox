#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "=== [1/5] Resetting logs for clean demo ==="
> logs/events.jsonl
> logs/alerts.log
> response/blocked_entities.txt

echo "=== [2/5] Running Linux & Network Watchers ==="
./monitors/linux_monitor.sh test_data/sample_auth.log
./monitors/net_monitor.sh
./monitors/event_logger.sh "network_monitor" "port_scan" "203.0.113.45" 5 "Rapid SYN scan detected from attacker IP"

echo "=== [3/5] Running DPDP Privacy Compliance Audit ==="
python3 compliance/dpdp_audit.py

echo "=== [4/5] Running CI/CD Pre-Deployment Security Gate ==="
./ci/ci_scan.sh

echo "=== [5/5] Running Correlation & Automated Response Engine ==="
python3 -m engine.correlator --once
python3 -m response.responder --reset
python3 -m response.responder --once

echo "=== Demo Pipeline Complete! Refresh http://127.0.0.1:5000 ==="
