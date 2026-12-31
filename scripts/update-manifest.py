#!/usr/bin/env python3
"""Resolve the latest InkCut release on PyPI and pin it in the Flatpak Python manifest."""
from __future__ import annotations

import json
import pathlib
import re
import sys
import urllib.request

PYPI = "https://pypi.org/pypi/inkcut/json"
PY_MANIFEST = pathlib.Path("flatpak/python3-inkcut.yaml")
METAINFO = pathlib.Path("flatpak/io.github.inkcut.InkCut.metainfo.xml")
VERSION_FILE = pathlib.Path("VERSION")


def main() -> int:
    data = json.loads(urllib.request.urlopen(PYPI, timeout=60).read())
    info = data["info"]
    version = info["version"]
    if not re.fullmatch(r"\d+(?:\.\d+)*", version):
        print(f"Unexpected InkCut version: {version}", file=sys.stderr)
        return 1

    wheel = None
    for item in data.get("urls", []):
        if item["filename"] == f"inkcut-{version}-py3-none-any.whl":
            wheel = item
            break
    if wheel is None:
        print(f"No inkcut-{version}-py3-none-any.whl on PyPI", file=sys.stderr)
        return 1

    url = wheel["url"]
    sha256 = wheel["digests"]["sha256"]

    text = PY_MANIFEST.read_text()
    old_versions = set(re.findall(r'inkcut==([0-9][^"\s]*)', text))
    new_text, n = re.subn(
        r'url: https://files\.pythonhosted\.org/[^\n]*/inkcut-[0-9][^\n]*\.whl\n(\s+)sha256: [0-9a-f]+',
        f"url: {url}\n\\1sha256: {sha256}",
        text,
    )
    if n != 1:
        print("Could not uniquely locate the InkCut wheel in python3-inkcut.yaml", file=sys.stderr)
        return 1
    new_text = re.sub(r'inkcut==[0-9][^"\s]*', f"inkcut=={version}", new_text)
    if new_text != text:
        PY_MANIFEST.write_text(new_text)

    # PyPI does not expose an upload date in the `info` block; use the wheel upload time.
    published = (wheel.get("upload_time_iso_8601") or "")[:10]
    meta = METAINFO.read_text()
    new_meta, n = re.subn(
        r'<release version="[^"]+" date="[^"]+"/>',
        f'<release version="{version}" date="{published}"/>',
        meta,
        count=1,
    )
    if n == 1 and new_meta != meta:
        METAINFO.write_text(new_meta)

    version_line = f"{version} (published {published})\n"
    if not VERSION_FILE.exists() or VERSION_FILE.read_text() != version_line:
        VERSION_FILE.write_text(version_line)

    print(f"Resolved InkCut {version} ({published})")
    print(f"url={url}")
    print(f"sha256={sha256}")
    print("previous pinned versions:", ", ".join(sorted(old_versions)) or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
