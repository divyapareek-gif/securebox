#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LOGGER="$BASE_DIR/monitors/event_logger.sh"
FAILED=0

echo "[*] Running SecureBox CI/CD Security Gate..."

# 1. Bash Syntax & Safety Check on all .sh scripts
while IFS= read -r -d '' script; do
    if ! bash -n "$script"; then
        "$LOGGER" "ci_gate" "ci_syntax_error" "${script#$BASE_DIR/}" 7 "Bash syntax error in script"
        FAILED=1
    fi
done < <(find "$BASE_DIR" -name "*.sh" -print0)

# 2. Hardcoded Secrets Scan (outside test_data and .git)
if grep -rnE "(API_KEY|SECRET_KEY|PASSWORD)\s*=\s*['\"][^'\"]+['\"]" "$BASE_DIR" \
    --exclude-dir=.git --exclude-dir=test_data --exclude-dir=ci 2>/dev/null; then
    "$LOGGER" "ci_gate" "hardcoded_secret" "repository" 9 "Hardcoded credential detected in source code"
    FAILED=1
fi

# 3. Dockerfile Hardening Check (if Dockerfile exists)
if [[ -f "$BASE_DIR/Dockerfile" ]]; then
    if grep -qE "^FROM .*:latest" "$BASE_DIR/Dockerfile"; then
        "$LOGGER" "ci_gate" "insecure_dockerfile" "Dockerfile" 6 "Avoid :latest base image tag"
        FAILED=1
    fi
    if ! grep -qE "^USER " "$BASE_DIR/Dockerfile"; then
        "$LOGGER" "ci_gate" "insecure_dockerfile" "Dockerfile" 7 "Container runs as root (missing USER directive)"
        FAILED=1
    fi
fi

if (( FAILED == 0 )); then
    echo "[+] CI/CD Security Gate PASSED."
else
    echo "[!] CI/CD Security Gate FAILED. Check logs/events.jsonl for details."
    exit 1
fi

