"""Offline counter replay or live loopback health checks. Python 3.9+."""
import csv
import http.client
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parent


def analyse(rows, unit="s"):
    alerts, outages, samples = [], [], []
    start = previous = None
    for row in rows:
        t, sent, received, ms, octets, speed, log = row
        t, sent, received, octets, speed = map(int, (t, sent, received, octets, speed))
        if sent <= 0 or not 0 <= received <= sent or speed <= 0:
            raise ValueError("Invalid counter or probe count")
        utilisation = None
        if previous:
            dt, delta = t - previous[0], octets - previous[1]
            if dt <= 0:
                raise ValueError("Time must increase")
            if delta >= 0:
                utilisation = round(800 * delta / (speed * dt), 2)
        previous = t, octets
        loss = 100 * (sent - received) / sent
        if received and not ms:
            raise ValueError("Successful probes need a response time")
        if not received and start is None:
            start = t
            alerts.append([t, "DOWN", "Open incident and check the upstream link"])
        elif received and start is not None:
            outages.append(t - start)
            alerts.append([t, "UP", f"Service responded after {t-start}{unit}. Verify the user path."])
            start = None
        elif received and loss:
            alerts.append([t, "LOSS", f"{loss:.0f}% of probes failed"])
        if utilisation is not None and utilisation >= 80:
            alerts.append([t, "LOAD", f"Inbound utilisation {utilisation}%"])
        samples.append(dict(t=t, loss=loss, ms=float(ms) if received else None,
                            load=utilisation, log=log))
    if not samples:
        raise ValueError("No samples")
    up = sum(x['loss'] < 100 for x in samples)
    return dict(samples=samples, alerts=alerts, up=round(100*up/len(samples), 1),
                mttr=sum(outages)/len(outages) if outages else None,
                state="DOWN" if start is not None else "UP")


def replay():
    with (ROOT / "link.csv").open() as f:
        reader = csv.reader(f)
        next(reader)
        return analyse(reader)


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(204)
        self.end_headers()

    def log_message(self, *args):
        pass


def live():
    # Use a disposable local service. Interrupt it for two measurement windows.
    server = HTTPServer(("127.0.0.1", 0), Health)
    port = server.server_port
    thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
    thread.start()
    rows = []
    try:
        begin = time.monotonic()
        for i in range(8):
            if i == 3:
                server.shutdown()
                server.server_close()
            if i == 5:
                server = HTTPServer(("127.0.0.1", port), Health)
                thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
                thread.start()
            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=0.4)
            start = time.monotonic()
            try:
                conn.request("GET", "/health")
                ok = int(conn.getresponse().status == 204)
            except (OSError, http.client.HTTPException):
                ok = 0
            finally:
                conn.close()
            ms = round((time.monotonic()-start)*1000, 3) if ok else ""
            rows.append([round((start-begin)*1000), 1, ok, ms, 0, 1, ""])
            report = analyse(rows, "ms")
            for t, code, note in report["alerts"]:
                if t == rows[-1][0]:
                    print(f"{t} ms | {code} |", "Local HTTP unavailable" if code == "DOWN" else note, flush=True)
            time.sleep(1)
    finally:
        server.shutdown()
        server.server_close()
    print("Sample availability:", report["up"], "% | Mean detected outage (ms):", report["mttr"])
    with (ROOT / "local-results.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["elapsed_ms","sent","received","http_ms"])
        w.writerows(row[:4] for row in rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--live"]:
        live()
    else:
        result = replay()
        print(json.dumps({k:v for k,v in result.items() if k != "samples"}, indent=2))
