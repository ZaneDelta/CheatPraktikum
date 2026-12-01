#!/usr/bin/env python3
"""CLI tool to render a code file into a CodeSnap PNG image."""

import argparse
import functools
import http.server
import os
import socketserver
import sys
import threading
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
VENV_PYTHON = ROOT_DIR / ".venv" / "bin" / "python"

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    if VENV_PYTHON.exists() and Path(sys.prefix) != (ROOT_DIR / ".venv"):
        os.execv(str(VENV_PYTHON), [str(VENV_PYTHON), *sys.argv])
    print(
        "Error: playwright is not installed. Run: python3 -m venv .venv && .venv/bin/pip install playwright",
        file=sys.stderr,
    )
    sys.exit(1)


EXT_TO_LANG = {
    ".c": "cpp",
    ".cc": "cpp",
    ".cpp": "cpp",
    ".cxx": "cpp",
    ".h": "cpp",
    ".hh": "cpp",
    ".hpp": "cpp",
    ".py": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".sh": "bash",
    ".bash": "bash",
}


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler that suppresses request logs."""

    def log_message(self, format, *args):
        pass


def start_server(directory: Path):
    """Start a background HTTP server on an ephemeral port."""
    handler = functools.partial(QuietHandler, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def find_chrome() -> str | None:
    """Return path to system Chrome/Chromium if available."""
    for candidate in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if os.path.exists(candidate):
            return candidate
    return None


def main():
    parser = argparse.ArgumentParser(description="Generate a CodeSnap PNG from a source file.")
    parser.add_argument("input", help="Path to the source code file (e.g. main.cpp, queue.h)")
    parser.add_argument("output", nargs="?", help="Output PNG path (default: <input>.png)")
    parser.add_argument("--lang", help="Override language (cpp, python, javascript, bash)")
    parser.add_argument("--title", default="", help="Optional window title")
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    if not input_path.is_file():
        print(f"Error: file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output) if args.output else input_path.with_suffix(".png")
    code = input_path.read_text(encoding="utf-8")
    lang = args.lang or EXT_TO_LANG.get(input_path.suffix.lower(), "cpp")

    httpd, port = start_server(ROOT_DIR)
    try:
        with sync_playwright() as p:
            chrome_path = find_chrome()
            launch_opts = {"headless": True}
            if chrome_path:
                launch_opts["executable_path"] = chrome_path

            browser = p.chromium.launch(**launch_opts)
            page = browser.new_page(
                viewport={"width": 1400, "height": 900},
                device_scale_factor=2,
            )
            page.goto(f"http://127.0.0.1:{port}/webview/", wait_until="networkidle")

            page.select_option("#lang-select", lang)
            if args.title:
                page.fill("#file-title", args.title)
            page.fill("#raw-input", code)

            page.wait_for_selector("#snippet pre.shiki", timeout=15000)
            # Small settle delay for layout/fonts
            page.wait_for_timeout(150)

            page.locator("#snippet-container").screenshot(path=str(output_path))
            browser.close()
    finally:
        httpd.shutdown()

    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
