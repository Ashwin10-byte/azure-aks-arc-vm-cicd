from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import socket


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = (
            f"Hello from Azure Hybrid CI/CD!\n"
            f"Host: {socket.gethostname()}\n"
            f"Path: {self.path}\n"
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Starting server on port {port}", flush=True)
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
