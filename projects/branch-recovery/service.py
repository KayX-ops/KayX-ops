"""Disposable synthetic application. No payments or external connections."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/ready" or self.headers.get("Host") != "orders.test":
            return self.send_error(404)
        data = json.dumps(dict(service="orders", ready=True, peer=self.client_address[0])).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

ThreadingHTTPServer(("203.0.113.10", 8080), Handler).serve_forever()
