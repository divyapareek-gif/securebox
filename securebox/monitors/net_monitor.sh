#!/usr/bin/env bash
set -euo pipefail

LOGGER="$(dirname "$0")/event_logger.sh"
ALLOWED_PORTS_REGEX="^(22|53|80|443|5000|631)$"

# Check all listening ports and flag any unexpected ones
ss -tulnH | awk '{print $5}' | grep -oE '[0-9]+$' | sort -u | while read -r port; do
    if [[ ! "$port" =~ $ALLOWED_PORTS_REGEX ]]; then
        "$LOGGER" "network_monitor" "unexpected_open_port" "localhost:$port" 6 "Unapproved listening port $port detected"
    fi
done

echo "[+] Network monitor check finished."
