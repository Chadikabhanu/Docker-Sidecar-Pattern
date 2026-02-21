import time
import os
import json
import requests
import sys

# Configuration
LOG_FILE = "/var/log/app/app.log"
AGGREGATOR_URL = os.getenv("LOG_AGGREGATOR_URL", "http://log-aggregator:8080/logs")
SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

def follow(file):
    # Start from beginning to capture startup logs
    file.seek(0, 0)
    while True:
        line = file.readline()
        if not line:
            time.sleep(0.1)
            continue
        yield line

def main():
    print(f"Starting logging sidecar for {SERVICE_NAME}...", flush=True)
    
    while not os.path.exists(LOG_FILE):
        print(f"Waiting for log file {LOG_FILE}...", flush=True)
        time.sleep(2)

    try:
        with open(LOG_FILE, "r") as f:
            for line in follow(f):
                if not line.strip(): continue
                try:
                    log_entry = json.loads(line)
                    # Enrich logs
                    log_entry["service_name"] = SERVICE_NAME
                    log_entry["environment"] = ENVIRONMENT
                    
                    # Forward logs
                    try:
                        requests.post(AGGREGATOR_URL, json=log_entry, timeout=2)
                    except requests.exceptions.RequestException as e:
                        print(f"Failed to send log: {e}", file=sys.stderr)
                        
                except json.JSONDecodeError:
                    pass
    except Exception as e:
        print(f"Fatal Error: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()