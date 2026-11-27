#!/usr/bin/env python3
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
EVENTS_FILE = BASE_DIR / "logs" / "events.jsonl"
ALERTS_FILE = BASE_DIR / "logs" / "alerts.log"
SCORES_FILE = BASE_DIR / "logs" / "risk_scores.json"
BLOCKLIST_FILE = BASE_DIR / "response" / "blocked_entities.txt"

def correlate_and_respond():
    if not EVENTS_FILE.exists():
        print("[-] No events file found.")
        return

    grouped = defaultdict(list)
    with EVENTS_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            event = json.loads(line)
            grouped[event["entity"]].append(event)

    results = {}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for entity, events in grouped.items():
        # Base score: sum of (severity * 10), capped before correlation bonus
        raw_score = sum(e.get("severity", 1) * 10 for e in events)
        unique_types = {e["event_type"] for e in events}

        # Correlation bonus if multiple distinct attack behaviors hit the same entity
        bonus = 25 if len(unique_types) >= 2 else 0
        risk_score = min(100, raw_score + bonus)

        if risk_score >= 75:
            level = "CRITICAL"
        elif risk_score >= 40:
            level = "MEDIUM"
        else:
            level = "LOW"

        action = "MONITOR"
        if risk_score >= 75:
            action = f"BLOCKED ({entity})"
            with BLOCKLIST_FILE.open("a", encoding="utf-8") as bf:
                bf.write(f"{now} | BLOCKED | {entity} | score={risk_score}\n")
            with ALERTS_FILE.open("a", encoding="utf-8") as af:
                af.write(f"[{now}] CRITICAL ALERT: {entity} scored {risk_score}/100 ({', '.join(unique_types)}) -> Auto-Blocked\n")

        results[entity] = {
            "entity": entity,
            "risk_score": risk_score,
            "level": level,
            "event_count": len(events),
            "event_types": sorted(unique_types),
            "action_taken": action,
            "evaluated_at": now,
        }

    with SCORES_FILE.open("w", encoding="utf-8") as sf:
        json.dump(results, sf, indent=2)

    print(f"[+] Correlated {len(results)} entities. Scores saved to {SCORES_FILE}")
    for entity, info in results.items():
        print(f"    -> {entity}: Score={info['risk_score']}/100 [{info['level']}] | Action: {info['action_taken']}")

if __name__ == "__main__":
    correlate_and_respond()
