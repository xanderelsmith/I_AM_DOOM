"""
Fetches 20 verified high-resolution (>= 1920x1080 widescreen) Doctor Doom wallpapers
from Wallhaven's public API and saves them into Wallpapers/.
"""

import json
import os
import time
import urllib.parse
import urllib.request
from PIL import Image

BASE_DIR = r"C:\Users\Xander\.gemini\antigravity\scratch\DoctorDoom-Windows-Theme"
WALL_DIR = os.path.join(BASE_DIR, "Wallpapers")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def search_wallhaven(query, page=1, sorting="favorites"):
    params = urllib.parse.urlencode({
        "q": query,
        "atleast": "1920x1080",
        "ratios": "16x9,16x10,21x9",
        "purity": "100",
        "sorting": sorting,
        "page": page,
    })
    return fetch_json(f"https://wallhaven.cc/api/v1/search?{params}")


def download_and_verify(url, dst_path):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    with open(dst_path, "wb") as f:
        f.write(data)
    # Verify with Pillow
    with Image.open(dst_path) as im:
        im.verify()
    with Image.open(dst_path) as im:
        w, h = im.size
        if w < 1920 or h < 1080 or w <= h:
            os.remove(dst_path)
            return None
        return (w, h, len(data))


def main():
    os.makedirs(WALL_DIR, exist_ok=True)
    seen = {}

    # Query multiple Doctor Doom terms (exact phrases & tag matches)
    queries = [
        ('"doctor doom"', 1),
        ('"dr doom"', 1),
        ('"dr doom"', 2),
        ('doctor doom marvel', 1),
        ('victor von doom', 1),
        ('latveria', 1),
    ]

    for q, pg in queries:
        try:
            res = search_wallhaven(q, page=pg, sorting="favorites")
            for item in res.get("data", []):
                wid = item["id"]
                if wid not in seen:
                    seen[wid] = item
            time.sleep(0.4)
        except Exception as e:
            print(f"Search error ({q}, p{pg}): {e}")

    print(f"Found {len(seen)} unique candidate wallpapers from Wallhaven.")

    # Prioritize higher resolution & favorites
    candidates = sorted(
        seen.values(),
        key=lambda x: (x.get("dimension_x", 0) >= 2560, x.get("favorites", 0), x.get("dimension_x", 0)),
        reverse=True,
    )

    downloaded = []
    idx = 4  # 01-03 are our custom Castle Doom / Obsidian / Royal Crest wallpapers
    target = 20

    for item in candidates:
        if len(downloaded) >= target:
            break
        wid = item["id"]
        path_url = item["path"]
        ext = os.path.splitext(urllib.parse.urlparse(path_url).path)[1].lower() or ".jpg"
        if ext not in (".jpg", ".jpeg", ".png"):
            ext = ".jpg"
        fname = f"{idx:02d}_Doctor_Doom_HD_{wid}{ext}"
        dst = os.path.join(WALL_DIR, fname)
        try:
            info = download_and_verify(path_url, dst)
            if info:
                w, h, sz = info
                downloaded.append((fname, w, h, sz))
                print(f"[OK] {fname} ({w}x{h}, {sz // 1024} KB)")
                idx += 1
            else:
                print(f"[SKIP] {wid}: failed resolution check")
        except Exception as e:
            print(f"[ERR] {wid}: {e}")
            if os.path.exists(dst):
                os.remove(dst)
        time.sleep(0.25)

    print(f"\nSuccessfully downloaded & verified {len(downloaded)} high-res wallpapers.")


if __name__ == "__main__":
    main()
