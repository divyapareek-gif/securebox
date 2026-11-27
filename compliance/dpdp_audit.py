#!/usr/bin/env python3
import os
import re
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOGGER = BASE_DIR / "monitors" / "event_logger.sh"
SCAN_DIRS = [BASE_DIR / "test_data", BASE_DIR / "logs"]

PII_PATTERNS = {
    "unmasked_email": re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),
    "unmasked_phone": re.compile(r"\b[6-9]\d{9}\b"),
    "unmasked_aadhaar": re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"),
}

def emit_violation(event_type: str, entity: str, severity: int, details: str):
    subprocess.run(
        [str(LOGGER), "dpdp_audit", event_type, entity, str(severity), details],
        check=True,
    )

def run_dpdp_audit():
    findings = 0
    for scan_dir in SCAN_DIRS:
        if not scan_dir.exists():
            continue
        for file_path in scan_dir.rglob("*"):
            if not file_path.is_file() or file_path.name == "events.jsonl":
                continue

            # Check 1: Weak file permissions (readable by 'others')
            mode = file_path.stat().st_mode
            if mode & 0o004:
                rel = str(file_path.relative_to(BASE_DIR))
                emit_violation("dpdp_weak_acl", rel, 6, "File containing potential PII is world-readable")
                findings += 1

            # Check 2: Scan content for plaintext PII
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            rel = str(file_path.relative_to(BASE_DIR))
            for pii_type, pattern in PII_PATTERNS.items():
                matches = pattern.findall(content)
                if matches:
                    emit_violation(
                        f"dpdp_{pii_type}",
                        rel,
                        8,
                        f"Found {len(matches)} unmasked {pii_type.replace('unmasked_', '')} record(s)",
                    )
                    findings += 1

    print(f"[+] DPDP Privacy Audit complete. Total compliance findings: {findings}")

if __name__ == "__main__":
    run_dpdp_audit()
