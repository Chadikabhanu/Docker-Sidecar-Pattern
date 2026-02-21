import time
import os
import json
import requests
import sys

LOG_FILE = "/var/log/app/app.log"
AGGREGATOR_URL = os.getenv("LOG_AGGREGATOR_URL", "http://log-aggregator:8080/logs")
SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

def follow(file):
    file.seek(0, 2)
    while True:
        line = file.readline()
        if not line:
            time.sleep(0.1)
            continue
        yield line

def main():
    print(f"Starting logging sidecar for {SERVICE_NAME}...")
    while not os.path.exists(LOG_FILE):
        print(f"Waiting for log file {LOG_FILE}...")
        time.sleep(2)

    with open(LOG_FILE, "r") as f:
        for line in follow(f):
            try:
                log_entry = json.loads(line)
                log_entry["service_name"] = SERVICE_NAME
                log_entry["environment"] = ENVIRONMENT
                try:
                    requests.post(AGGREGATOR_URL, json=log_entry, timeout=2)
                except Exception as e:
                    print(f"Failed to send: {e}", file=sys.stderr)
            except json.JSONDecodeError:
                pass

if __name__ == "__main__":
    main()