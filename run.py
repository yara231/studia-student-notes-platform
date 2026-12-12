"""Start the Student Notes & Study Resources platform.

Usage:
    python run.py

That is the whole setup. On the first start the SQLite database is created in
the data/ folder and filled with the demo content; every later start reuses it.
"""
import os
import socket
import sys
import threading
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import create_app  # noqa: E402
from config import Config  # noqa: E402

DEFAULT_PORT = 5000


def pick_port(start=DEFAULT_PORT, attempts=12):
    """Use the first free port so a leftover server does not block the demo."""
    for port in range(start, start + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return start


def banner(url, db_path):
    lines = [
        "",
        "=" * 62,
        "  Studia - Student Notes & Study Resources Platform",
        "=" * 62,
        "  Database : %s" % db_path,
        "  Admin    : admin@ecu.edu.eg / Admin@123",
        "  Student  : malak.hossam@student.ecu.edu.eg / Student@123",
        "  Open     : %s" % url,
        "  Stop     : press CTRL+C in this window",
        "=" * 62,
        "",
    ]
    text = "\n".join(lines)
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        print(text.encode("ascii", "replace").decode("ascii"), flush=True)


def main():
    port = int(os.environ.get("STUDIA_PORT") or pick_port())
    url = "http://127.0.0.1:%d" % port

    app = create_app()
    banner(url, Config.DATABASE_PATH)

    if "--no-browser" not in sys.argv:
        threading.Timer(1.2, lambda: _open(url)).start()

    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)


def _open(url):
    try:
        webbrowser.open(url)
    except Exception:
        pass


if __name__ == "__main__":
    main()
