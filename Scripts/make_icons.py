"""
Converts raw square icon images into crisp, transparent-background multi-size Windows .ICO files.
Uses flood-fill from image borders to cleanly remove solid dark backgrounds while preserving
dark metallic interior shadows inside the icon artwork.
"""

import collections
import os
import sys
from PIL import Image, ImageFilter


def remove_dark_background_floodfill(img, threshold=28, feather=14):
    """Flood-fills near-black pixels starting from the border so interior dark armor stays intact."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    visited = [[False] * w for _ in range(h)]
    queue = collections.deque()

    def is_bg(r, g, b):
        # Luminance / max-channel check for near-black background
        return max(r, g, b) <= threshold

    # Seed from all 4 borders
    for x in range(w):
        for y in (0, h - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b) and not visited[y][x]:
                visited[y][x] = True
                queue.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            r, g, b, _ = px[x, y]
            if is_bg(r, g, b) and not visited[y][x]:
                visited[y][x] = True
                queue.append((x, y))

    bg_mask = [[False] * w for _ in range(h)]
    while queue:
        cx, cy = queue.popleft()
        bg_mask[cy][cx] = True
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_bg(r, g, b):
                    visited[ny][nx] = True
                    queue.append((nx, ny))

    # Build alpha channel with smooth anti-aliased edge transition
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        for x in range(w):
            if bg_mask[y][x]:
                apx[x, y] = 0
            else:
                # Check if adjacent to background for soft feathering of dark fringe
                r, g, b, _ = px[x, y]
                m = max(r, g, b)
                if m < threshold + feather:
                    # Check 4-neighbors
                    near_bg = any(
                        0 <= nx < w and 0 <= ny < h and bg_mask[ny][nx]
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    )
                    if near_bg:
                        apx[x, y] = int(255 * (m - threshold) / max(1, feather))

    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.6))
    rgba.putalpha(alpha)

    # Crop tightly to non-transparent content and re-center with 6% padding on a square canvas
    bbox = rgba.getbbox()
    if bbox:
        cropped = rgba.crop(bbox)
        cw, ch = cropped.size
        side = int(max(cw, ch) * 1.12)
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.paste(cropped, ((side - cw) // 2, (side - ch) // 2), cropped)
        return canvas
    return rgba


def convert_to_ico(src_path, dst_ico_path):
    img = Image.open(src_path)
    clean = remove_dark_background_floodfill(img)
    # Resize base to 256x256 with LANCZOS for crisp multi-size ICO
    base_256 = clean.resize((256, 256), Image.Resampling.LANCZOS)
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    base_256.save(dst_ico_path, format="ICO", sizes=sizes)
    # Also save transparent preview PNG next to raw
    preview_png = os.path.splitext(dst_ico_path)[0] + "_preview.png"
    base_256.save(preview_png, format="PNG")
    print(f"Converted {os.path.basename(src_path)} -> {os.path.basename(dst_ico_path)}")


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base, "Icons", "Raw")
    out_dir = os.path.join(base, "Icons")
    if not os.path.isdir(raw_dir):
        print("No Raw icons directory found.")
        sys.exit(1)
    files = sorted(f for f in os.listdir(raw_dir) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
    for f in files:
        stem = os.path.splitext(f)[0]
        convert_to_ico(os.path.join(raw_dir, f), os.path.join(out_dir, f"{stem}.ico"))


if __name__ == "__main__":
    main()
