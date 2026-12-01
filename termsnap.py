#!/usr/bin/env python3
"""CLI tool to render terminal output text into a VS Code dark terminal PNG."""

import argparse
import html
import os
import sys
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


def find_chrome() -> str | None:
    """Return path to system Chrome/Chromium if available."""
    for candidate in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if os.path.exists(candidate):
            return candidate
    return None


def main():
    parser = argparse.ArgumentParser(description="Render terminal output into a VS Code terminal PNG.")
    parser.add_argument("input", nargs="?", default="-", help="Input text file, or '-' for stdin (default: stdin)")
    parser.add_argument("output", nargs="?", default="output.png", help="Output PNG path (default: output.png)")
    parser.add_argument("--cmd", default="./main", help="Command shown after prompt (default: ./main)")
    parser.add_argument("--path", default="~/code/cpp/tp12", help="Working path shown in prompt")
    parser.add_argument("--user", default="dhikskuy@dhikskuy-ThinkPad-Herrscher", help="User@host in prompt")
    args = parser.parse_args()

    if args.input == "-":
        if sys.stdin.isatty():
            print("Paste output terminal di bawah, lalu tekan Ctrl+D (Linux/Mac):", file=sys.stderr)
        raw_text = sys.stdin.read()
    else:
        raw_text = Path(args.input).read_text(encoding="utf-8")

    escaped_text = html.escape(raw_text.rstrip("\n"))
    escaped_user = html.escape(args.user)
    escaped_path = html.escape(args.path)
    escaped_cmd = html.escape(args.cmd)

    page_html = f"""<!DOCTYPE html>
<html>
<head>
<style>
  body {{
    margin: 0;
    background: #1e1e1e;
    color: #cccccc;
    display: inline-block;
    padding: 10px 14px;
    font-family: "JetBrains Mono", "Fira Code", "Ubuntu Mono", monospace;
    font-size: 14px;
    line-height: 1.35;
  }}
  .prompt-dot {{
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #0e639c;
    margin-right: 6px;
    vertical-align: middle;
  }}
  .user {{ color: #4ec9b0; font-weight: 600; }}
  .path {{ color: #569cd6; font-weight: 600; }}
  pre {{ margin: 0; white-space: pre; font-family: inherit; }}
</style>
</head>
<body>
  <div><span class="prompt-dot"></span><span class="user">{escaped_user}</span>:<span class="path">{escaped_path}</span>$ {escaped_cmd}</div>
  <pre>{escaped_text}</pre>
</body>
</html>"""

    output_path = Path(args.output)
    with sync_playwright() as p:
        chrome_path = find_chrome()
        launch_opts = {"headless": True}
        if chrome_path:
            launch_opts["executable_path"] = chrome_path
        browser = p.chromium.launch(**launch_opts)
        page = browser.new_page(viewport={"width": 1200, "height": 900}, device_scale_factor=2)
        page.set_content(page_html)
        page.locator("body").screenshot(path=str(output_path))
        browser.close()

    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
