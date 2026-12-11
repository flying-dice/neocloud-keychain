"""Serve sealed Keychain assets beneath the installed app mount."""

from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit

MOUNT = "/apps/keychain"
HEALTH = f"{MOUNT}/api/health"
UNAVAILABLE = {
    "status": "ok",
    "readiness": "partial",
    "credential_access": False,
    "reason": "An operator-installed host credential adapter and owner authorization are required.",
}


@contextmanager
def serve(public_dir, mount=MOUNT):
    class Handler(SimpleHTTPRequestHandler):
        def translate_path(self, path):
            return super().translate_path(path.removeprefix(mount))

        def log_message(self, *_):
            pass

        def do_GET(self):
            path = urlsplit(self.path).path
            if path in (mount, f"{mount}/"):
                self.path = f"{mount}/index.html"
                return super().do_GET()
            if path.startswith(f"{mount}/") and not path.startswith(f"{mount}/api/"):
                return super().do_GET()
            self.send_error(404)

    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=public_dir)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{mount}"
        finally:
            server.shutdown()
            thread.join()
