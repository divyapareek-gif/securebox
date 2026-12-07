#!/usr/bin/env bash
set -euo pipefail

LOG_FILE="${1:-/var/log/auth.log}"
LOGGER="$(dirname "$0")/event_logger.sh"

# 1. Detect SSH Brute-Force (>= 3 failed password attempts from same IP)
if [[ -r "$LOG_FILE" ]]; then
    grep -E "Failed password" "$LOG_FILE" 2>/dev/null \
        | grep -oE '([0-9]{1,3}\.){3}[0-9]{1,3}' \
        | sort | uniq -c | while read -r count ip; do
            if (( count >= 3 )); then
                "$LOGGER" "linux_monitor" "ssh_bruteforce" "$ip" 7 "Detected $count failed SSH logins"
            fi
        done
fi

# 2. Detect World-Writable Files in /etc (Privilege Escalation Risk)
while IFS= read -r -d '' bad_file; do
    "$LOGGER" "linux_monitor" "insecure_permissions" "$bad_file" 8 "World-writable file found in /etc"
done < <(find /etc -maxdepth 2 -type f -perm -0002 -print0 2>/dev/null)

echo "[+] Linux monitor check finished."
