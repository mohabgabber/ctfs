#!/usr/bin/env python3
"""Minimal educational emulation of the Webmin 1.910 backdoored endpoint.

This is intentionally not a full Webmin distribution. It reproduces only the
HTTP banner and password_change.cgi command-injection behavior needed for a
controlled CVE-2019-15107 research exercise.
"""

import argparse
import html
import ssl
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse


HOME = """<!doctype html>
<html><head><meta charset="utf-8"><title>Legacy Firewall Gateway</title>
<style>body{font-family:Arial,sans-serif;background:#e7eaed;margin:0}.bar{background:#263746;color:white;padding:14px 24px}
.card{background:white;max-width:760px;margin:3rem auto;padding:2rem;border:1px solid #b8c0c7}.muted{color:#68737d}</style></head>
<body><div class="bar">Northstar Legacy Network Security Gateway</div><div class="card">
<h1>System Administration</h1><p>Linux Firewall module status: <strong>enabled</strong></p>
<p>Authentication is required to change gateway policy.</p>
<form><label>Username <input value="admin"></label><br><br><label>Password <input type="password"></label></form>
<p class="muted">Management framework: Webmin 1.910</p></div></body></html>"""


class LegacyFirewallHandler(BaseHTTPRequestHandler):
    server_version = "MiniServ/1.910"
    sys_version = ""
    protocol_version = "HTTP/1.0"

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"{self.client_address[0]} {fmt % args}", flush=True)

    def send_html(self, status: int, body: str) -> None:
        encoded = body.encode("utf-8", errors="replace")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            self.send_html(200, HOME)
            return
        self.send_html(404, "<h1>Not found</h1>")

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/password_change.cgi":
            self.send_html(404, "<h1>Not found</h1>")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_html(400, "<h1>Bad request</h1>")
            return
        if length <= 0 or length > 16384:
            self.send_html(413, "<h1>Invalid request size</h1>")
            return

        form = parse_qs(self.rfile.read(length).decode("utf-8", errors="replace"), keep_blank_values=True)

        # INTENDED VULNERABILITY 4: emulates the CVE-2019-15107 qx-style command injection.
        command = (form.get("old") or form.get("expired") or [""])[0]
        if not command:
            self.send_html(400, "<h1>Password changing is not enabled!</h1>")
            return

        try:
            completed = subprocess.run(
                command,
                shell=True,
                executable="/bin/sh",
                cwd="/tmp",
                text=True,
                capture_output=True,
                timeout=5,
                check=False,
            )
            output = (completed.stdout + completed.stderr)[:16384]
        except subprocess.TimeoutExpired:
            output = "Command timed out."

        self.send_html(
            200,
            "<html><body><h1>Password change failed</h1><pre>"
            + html.escape(output)
            + "</pre></body></html>",
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=10000)
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), LegacyFirewallHandler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(args.cert, args.key)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    print(f"Legacy firewall console listening on https://{args.host}:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
