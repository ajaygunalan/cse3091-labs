# A small web server that needs 0.2 seconds of work for each request.
#   One worker:   python server.py 1
#   Ten workers:  python server.py 10
import os
import socketserver
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8000
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 1
free_workers = threading.Semaphore(WORKERS)  # how many requests can be served at once


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        with free_workers:   # wait here until a worker is free
            time.sleep(0.2)  # the work
        body = b"Hello from the server\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # keep the window quiet
        pass


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # let a whole crowd knock at once
    allow_reuse_address = os.name != "nt"  # on Windows, True lets two servers share one port

    def server_bind(self):  # skip a name lookup that can delay the start by 5 seconds
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = "localhost", PORT


try:
    server = Server(("0.0.0.0", PORT), Page)
except OSError as error:
    sys.exit(f"Cannot use port {PORT}: {error}\nStop the other server first (Ctrl + C in its window).")
print(f"Listening on port {PORT} with {WORKERS} worker(s). Ctrl + C stops it.")
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nBye.")
