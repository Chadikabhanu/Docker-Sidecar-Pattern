import time
import os
import requests
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

APP_METRICS_URL = os.getenv("APP_METRICS_URL", "http://localhost:8080/metrics")
SERVICE_NAME = os.getenv("SERVICE_NAME", "unknown")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
current_metrics = "# No metrics scraped yet\n"

def scrape_loop():
    global current_metrics
    while True:
        try:
            response = requests.get(APP_METRICS_URL, timeout=2)
            if response.status_code == 200:
                enriched = []
                for line in response.text.split('\n'):
                    if line.startswith("#") or not line.strip():
                        enriched.append(line)
                        continue
                    
                    # Inject labels
                    if "{" in line:
                        name, rest = line.split("{", 1)
                        labels, value = rest.rsplit("}", 1)
                        new_lbl = f'{labels},service_name="{SERVICE_NAME}",environment="{ENVIRONMENT}"'
                        enriched.append(f'{name}{{{new_lbl}}}{value}')
                    else:
                        parts = line.split(" ", 1)
                        if len(parts) == 2:
                            name, value = parts
                            enriched.append(f'{name}{{service_name="{SERVICE_NAME}",environment="{ENVIRONMENT}"}} {value}')
                current_metrics = "\n".join(enriched)
        except Exception as e:
            print(f"Scrape error: {e}")
        time.sleep(15)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(current_metrics.encode())
        else:
            self.send_response(404)

def main():
    threading.Thread(target=scrape_loop, daemon=True).start()
    HTTPServer(('', 9100), Handler).serve_forever()

if __name__ == "__main__":
    main()