# logger.py

import json
from datetime import datetime

# Log file location
LOG_FILE = "logs/g116_spra_execution_log.jsonl"


def log_event(event_type, details):
   
    log_record = {
        "project": "g116_spra",
        "timestamp": datetime.now().isoformat(),
        "event_type": event_type,
        "details": details
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(log_record) + "\n")