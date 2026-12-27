"""Download the vanilla item icons for a Minecraft version from Nodecraft's Rendermite CDN.

Usage: py tools/fetch_icons.py <version> [out_dir]     e.g. py tools/fetch_icons.py 26.4.1
       Adds and refreshes icons; ids that only exist in other versions are left alone.
"""
import concurrent.futures
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

HOST = "https://assets.rendermite.dev/icons"


def get(path):
    req = urllib.request.Request(f"{HOST}/{path}", headers={"User-Agent": "icon-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    version = sys.argv[1]
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parents[1] / "static" / "items" / "minecraft"
    out.mkdir(parents=True, exist_ok=True)
    items = [i["id"].split(":")[-1] for i in json.loads(get(f"{version}/items-{version}.json"))["items"]]

    def fetch(name):
        try:
            data = get(f"{version}/items/minecraft/{name}.png")
        except (urllib.error.URLError, OSError) as e:
            return f"{name}: {e}"
        if not data.startswith(b"\x89PNG"):
            return f"{name}: not a PNG"
        (out / f"{name}.png").write_bytes(data)

    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        failed = [f for f in pool.map(fetch, items) if f]
    print(f"{len(items) - len(failed)} of {len(items)} icons -> {out}", *failed, sep="\n  ")


if __name__ == "__main__":
    main()
