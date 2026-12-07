#!/usr/bin/env bash
set -euo pipefail

# Usage: ./monitors/event_logger.sh <source> <event_type> <entity> <severity> <details>
SOURCE="$1"
EVENT_TYPE="$2"
ENTITY="$3"
SEVERITY="$4"
DETAILS="$5"

EVENT_FILE="$(dirname "$0")/../logs/events.jsonl"
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

printf '{"timestamp":"%s","source":"%s","event_type":"%s","entity":"%s","severity":%d,"details":"%s"}\n' \
    "$TIMESTAMP" "$SOURCE" "$EVENT_TYPE" "$ENTITY" "$SEVERITY" "$DETAILS" >> "$EVENT_FILE"
