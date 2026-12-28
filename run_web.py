"""run_web.py - serve the web interface on this machine and open it in the browser."""

import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent / "web"
PORT = 8765


class Handler(SimpleHTTPRequestHandler):
    """Static files, with the types modules need whatever the registry says."""

    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".css": "text/css",
    }

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format: str, *args: object) -> None:
        pass


class Server(ThreadingHTTPServer):
    """The default queue of 5 refuses connections when a page loads many modules."""

    request_queue_size = 128
    # On Windows, reuse would let two servers share a port and the old one answer.
    allow_reuse_address = False


def make_server(port: int = PORT) -> Server:
    """Return a server for the web folder, reachable only from this machine."""
    handler = partial(Handler, directory=str(WEB_DIR))
    try:
        return Server(("127.0.0.1", port), handler)
    except OSError:
        # The port is taken, often by a copy still running: use any free one.
        return Server(("127.0.0.1", 0), handler)


if __name__ == "__main__":
    with make_server() as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"4ubik: {url}  (Ctrl+C to stop)")
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
