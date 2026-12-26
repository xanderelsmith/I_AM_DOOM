"""
Fetches 15 additional HD/4K Doctor Doom movie poses & notable snips
(Avengers: Doomsday, Fantastic Four, cinematic Doctor Doom) from public unblocked
wallpaper galleries (HDQWalls, 4KWallpapers, Wallhaven) and verifies each with Pillow.
"""

import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from PIL import Image

BASE_DIR = r"C:\Users\Xander\.gemini\antigravity\scratch\DoctorDoom-Windows-Theme"
WALL_DIR = os.path.join(BASE_DIR, "Wallpapers")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
}


def fetch_text(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as r:
        if r.status != 200:
            return ""
        return r.read().decode("utf-8", errors="ignore")


def existing_hashes():
    hashes = set()
    for f in os.listdir(WALL_DIR):
        p = os.path.join(WALL_DIR, f)
        if os.path.isfile(p):
            with open(p, "rb") as fh:
                hashes.add(hashlib.md5(fh.read()).hexdigest())
    return hashes


def collect_hdqwalls(query):
    urls = []
    search_url = f"https://hdqwalls.com/search?q={urllib.parse.quote_plus(query)}"
    try:
        html = fetch_text(search_url)
        # Match thumbnail URLs like https://images.hdqwalls.com/download/... or /wallpapers/thumb/...
        thumbs = re.findall(r'https://images\.hdqwalls\.com/wallpapers/(?:thumb|bthumb)/([^"\'\s<>]+\.(?:jpg|jpeg|png))', html)
        seen = set()
        for slug in thumbs:
            if slug in seen:
                continue
            seen.add(slug)
            # Full original high-res wallpaper URL on HDQWalls
            full_url = f"https://images.hdqwalls.com/wallpapers/{slug}"
            label = re.sub(r'[^a-zA-Z0-9]+', '_', os.path.splitext(slug)[0]).strip('_')[:45]
            urls.append((full_url, f"Movie_{label}"))
    except Exception as e:
        print(f"[HDQWalls '{query}'] skipped: {e}")
    return urls


def collect_4kwallpapers(page_url):
    urls = []
    try:
        html = fetch_text(page_url)
        # 4kwallpapers uses /images/walls/thumbs_2t/ or /images/walls/thumbs_3t/ -> /images/wallpapers/... or /images/walls/thumbs_3t/
        # Extract full-size /images/walls/thumbs_3t/ID.jpg or /images/wallpapers/...
        imgs = re.findall(r'https://4kwallpapers\.com/images/walls/thumbs_[23]t/(\d+\.(?:jpg|png))', html)
        seen = set()
        for fname in imgs:
            if fname in seen:
                continue
            seen.add(fname)
            # thumbs_3t are full 1920+/4k desktop previews on 4kwallpapers
            full_url = f"https://4kwallpapers.com/images/walls/thumbs_3t/{fname}"
            urls.append((full_url, f"Movie_Doomsday_{os.path.splitext(fname)[0]}"))
    except Exception as e:
        print(f"[4KWallpapers] skipped: {e}")
    return urls


def collect_wallhaven_movie():
    urls = []
    existing_ids = set()
    for f in os.listdir(WALL_DIR):
        if "_HD_" in f:
            existing_ids.add(f.split("_HD_")[1].split(".")[0])

    for q in ["avengers doomsday", "dr doom", "doctor doom", "fantastic four movie"]:
        try:
            params = urllib.parse.urlencode({
                "q": q, "atleast": "1600x900", "ratios": "16x9,16x10,21x9",
                "purity": "100", "sorting": "relevance", "page": 1
            })
            data = json.loads(fetch_text(f"https://wallhaven.cc/api/v1/search?{params}")).get("data", [])
            for item in data:
                wid = item["id"]
                if wid not in existing_ids:
                    existing_ids.add(wid)
                    tag = "Avengers_Doomsday" if "doomsday" in q else "Doom_Cinema"
                    urls.append((item["path"], f"Movie_{tag}_{wid}"))
            time.sleep(0.3)
        except Exception as e:
            print(f"[Wallhaven '{q}'] skipped: {e}")
    return urls


def download_and_verify(url, dst_path, seen_hashes):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
    h = hashlib.md5(data).hexdigest()
    if h in seen_hashes:
        return None
    with open(dst_path, "wb") as f:
        f.write(data)
    with Image.open(dst_path) as im:
        im.verify()
    with Image.open(dst_path) as im:
        w, h_px = im.size
        if w < 1600 or h_px < 900 or w <= h_px:
            os.remove(dst_path)
            return None
        seen_hashes.add(h)
        return (w, h_px, len(data))


def main():
    seen_hashes = existing_hashes()
    candidates = []

    # 1. Avengers: Doomsday & Doctor Doom movie stills from HDQWalls
    candidates.extend(collect_hdqwalls("Avengers Doomsday"))
    candidates.extend(collect_hdqwalls("Doctor Doom"))
    candidates.extend(collect_hdqwalls("Doctor Doom Robert Downey Jr"))
    # 2. 4KWallpapers Avengers Doomsday collection
    candidates.extend(collect_4kwallpapers("https://4kwallpapers.com/movies/avengers-doomsday-29025.html"))
    # 3. Wallhaven movie/cinematic fallback
    candidates.extend(collect_wallhaven_movie())

    # Deduplicate URLs preserving order
    unique_candidates = []
    seen_urls = set()
    for url, label in candidates:
        if url not in seen_urls:
            seen_urls.add(url)
            unique_candidates.append((url, label))

    print(f"Collected {len(unique_candidates)} candidate movie poses/snips.")

    # Next sequential index
    existing_nums = [int(f[:2]) for f in os.listdir(WALL_DIR) if f[:2].isdigit()]
    idx = (max(existing_nums) + 1) if existing_nums else 24

    target = 15
    downloaded = []

    for url, label in unique_candidates:
        if len(downloaded) >= target:
            break
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower()
        if ext not in (".jpg", ".jpeg", ".png"):
            ext = ".jpg"
        fname = f"{idx:02d}_{label}{ext}"
        dst = os.path.join(WALL_DIR, fname)
        try:
            info = download_and_verify(url, dst, seen_hashes)
            if info:
                w, h_px, sz = info
                downloaded.append((fname, w, h_px, sz))
                print(f"[OK] {fname} ({w}x{h_px}, {sz // 1024} KB)")
                idx += 1
            else:
                print(f"[SKIP] {label}: low-res, portrait, or duplicate")
        except Exception as e:
            print(f"[ERR] {label}: {e}")
            if os.path.exists(dst):
                os.remove(dst)
        time.sleep(0.2)

    print(f"\nDownloaded & verified {len(downloaded)} new HD Doctor Doom movie snips.")


if __name__ == "__main__":
    main()
