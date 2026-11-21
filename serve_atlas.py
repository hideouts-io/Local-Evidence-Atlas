"""Serve the saved Atlas on an available loopback port using only Python's library.

The document root is the relative site directory. Repository metadata, parent
files and symbolic links outside that directory are not served. This helper
makes no external requests and does not open devices or change system settings.
"""

from __future__ import annotations

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import BinaryIO


class AtlasRequestHandler(SimpleHTTPRequestHandler):
    """Keep HTTP file access within the saved site and exclude Git metadata."""

    def send_head(self) -> BinaryIO | None:
        site_root = Path(self.directory).resolve()
        candidate = Path(self.translate_path(self.path))
        resolved = candidate.resolve()
        if not resolved.is_relative_to(site_root):
            self.send_error(403, "Only saved Atlas site files are available.")
            return None
        if ".git" in candidate.relative_to(site_root).parts or ".git" in resolved.relative_to(site_root).parts:
            self.send_error(403, "Repository metadata is not served.")
            return None
        return super().send_head()


def main(site_root: Path) -> None:
    """Print the selected local address, serve site files and close on Ctrl-C."""
    if site_root.is_symlink() or not site_root.is_dir():
        raise SystemExit("The saved site directory is missing or is a symbolic link; restore the site folder beside this helper.")
    handler = partial(AtlasRequestHandler, directory=str(site_root.resolve()))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        print("Serving site/ only. Press Ctrl-C to stop.", flush=True)
        try:
            server.serve_forever(poll_interval=0.25)
        except KeyboardInterrupt:
            print("Atlas local server stopped.", flush=True)


if __name__ == "__main__":
    main(Path(__file__).resolve().parent / "site")
