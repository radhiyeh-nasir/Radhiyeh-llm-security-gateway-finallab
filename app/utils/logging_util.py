import json, os
from datetime import datetime

LOG_FILE = "results/audit_log.jsonl"
os.makedirs("results", exist_ok=True)

def log_audit(response: dict):
    entry = {"timestamp": datetime.utcnow().isoformat(), **response}
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")