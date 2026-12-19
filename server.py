import json
import subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs


def worker(lang, seats, count=1):
    return int(subprocess.check_output(
        [f'out/{lang}', str(seats), str(count)], timeout=5))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == '/':
            body = Path('index.html').read_bytes()
            mime = 'text/html; charset=utf-8'
        elif url.path in ('/c', '/rt'):
            values = parse_qs(url.query, keep_blank_values=True).get('seats', [])
            if len(values) != 1 or values[0] not in {str(i) for i in range(1, 101)}:
                return self.send_error(400, 'Enter 1 to 100 seats')
            try:
                cents = worker(url.path[1:], int(values[0]))
            except (OSError, subprocess.SubprocessError, ValueError):
                return self.send_error(502, 'Worker failed')
            body = json.dumps(dict(cents=cents)).encode()
            mime = 'application/json'
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    HTTPServer(('127.0.0.1', 8080), Handler).serve_forever()
