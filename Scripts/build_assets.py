"""
Builds all wallpapers and multi-resolution transparent Windows .ICO files
for the Doctor Doom (Latveria) Windows Theme.
"""

import collections
import math
import os
import shutil
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BRAIN_DIR = r"C:\Users\Xander\.gemini\antigravity\brain\ac886519-c31c-48e6-bdfc-bc4b07939657"
BASE_DIR = r"C:\Users\Xander\.gemini\antigravity\scratch\DoctorDoom-Windows-Theme"
WALL_DIR = os.path.join(BASE_DIR, "Wallpapers")
ICON_DIR = os.path.join(BASE_DIR, "Icons")
RAW_DIR = os.path.join(ICON_DIR, "Raw")

SRC_CASTLE = os.path.join(BRAIN_DIR, "wallpaper_castle_1798194160087.jpg")
SRC_DOOM_HEAD = os.path.join(BRAIN_DIR, "icon_recycle_full_1798194207841.jpg")
SRC_GAUNTLET = os.path.join(BRAIN_DIR, "icon_user_files_1798194204262.jpg")
SRC_NETWORK = os.path.join(BRAIN_DIR, "icon_network_1798194211038.jpg")
SRC_FOLDER = os.path.join(BRAIN_DIR, "icon_folder_doom_1798194208560.jpg")


def remove_dark_background(img, threshold=24, feather=18):
    """Flood-fill removes solid dark background from borders while preserving interior shadows."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    visited = [[False] * w for _ in range(h)]
    queue = collections.deque()

    def is_bg(r, g, b):
        return max(r, g, b) <= threshold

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

    bg = [[False] * w for _ in range(h)]
    while queue:
        cx, cy = queue.popleft()
        bg[cy][cx] = True
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b, _ = px[nx, ny]
                if is_bg(r, g, b):
                    visited[ny][nx] = True
                    queue.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                apx[x, y] = 0
            else:
                r, g, b, _ = px[x, y]
                m = max(r, g, b)
                if m < threshold + feather:
                    near = any(
                        0 <= nx < w and 0 <= ny < h and bg[ny][nx]
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    )
                    if near:
                        apx[x, y] = int(255 * (m - threshold) / max(1, feather))

    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.8))
    rgba.putalpha(alpha)

    bbox = rgba.getbbox()
    if bbox:
        cropped = rgba.crop(bbox)
        cw, ch = cropped.size
        side = int(max(cw, ch) * 1.10)
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.paste(cropped, ((side - cw) // 2, (side - ch) // 2), cropped)
        return canvas
    return rgba


def save_ico(rgba_img, name):
    base_256 = rgba_img.resize((256, 256), Image.Resampling.LANCZOS)
    ico_path = os.path.join(ICON_DIR, f"{name}.ico")
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    base_256.save(ico_path, format="ICO", sizes=sizes)
    print(f"Created icon: {name}.ico")


def make_dormant_doombot(src_img):
    """Creates a powered-off, unlit gunmetal Doombot version for Recycle Bin (Empty)."""
    rgba = src_img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            # Suppress bright green arcane lightning/glow & eyes into dark dormant steel
            green_excess = g - max(r, b)
            if green_excess > 18:
                # If it's faint outer lightning on black, fade to black
                if max(r, b) < 42 and g < 185:
                    px[x, y] = (0, 0, 0, a)
                else:
                    # Eye slits / bright seams -> dim dark gunmetal
                    lum = int(0.25 * r + 0.20 * g + 0.25 * b)
                    lum = min(lum, 52)
                    px[x, y] = (lum, lum + 3, lum + 6, a)
            else:
                # Slightly cooler, dimmer gunmetal tone
                lum = int(0.30 * r + 0.58 * g + 0.12 * b)
                nr = int(r * 0.45 + lum * 0.55)
                ng = int(g * 0.45 + lum * 0.55)
                nb = int(min(255, (b * 0.45 + lum * 0.55) * 1.06))
                px[x, y] = (int(nr * 0.85), int(ng * 0.85), int(nb * 0.88), a)
    return remove_dark_background(rgba, threshold=22, feather=16)


def make_doom_this_pc_icon(src_head):
    """Frames the metallic Doom head inside an iconic dark emerald hooded cloak emblem."""
    size = 1024
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Outer dark emerald hood silhouette (layered polygons for rich shaded cloak)
    hood_outer = [
        (512, 48), (745, 130), (885, 340), (920, 620),
        (850, 860), (690, 960), (512, 980), (334, 960),
        (174, 860), (104, 620), (139, 340), (279, 130)
    ]
    draw.polygon(hood_outer, fill=(10, 56, 30, 255))

    # Mid emerald velvet fold highlight
    hood_mid = [
        (512, 80), (715, 160), (840, 355), (868, 610),
        (805, 825), (660, 915), (512, 935), (364, 915),
        (219, 825), (156, 610), (184, 355), (309, 160)
    ]
    draw.polygon(hood_mid, fill=(18, 92, 48, 255))

    # Inner deep shadow inside hood
    hood_inner = [
        (512, 135), (675, 210), (775, 385), (788, 610),
        (720, 805), (512, 875), (304, 805), (236, 610),
        (249, 385), (349, 210)
    ]
    draw.polygon(hood_inner, fill=(6, 20, 12, 255))

    # Gold Latverian cloak clasp border accents at bottom shoulders
    draw.line([(174, 860), (334, 960), (512, 980), (690, 960), (850, 860)], fill=(198, 162, 74, 255), width=16)
    draw.ellipse([(275, 865), (355, 945)], fill=(212, 175, 82, 255), outline=(92, 70, 25, 255), width=8)
    draw.ellipse([(669, 865), (749, 945)], fill=(212, 175, 82, 255), outline=(92, 70, 25, 255), width=8)

    # Soften hood folds slightly
    canvas = canvas.filter(ImageFilter.GaussianBlur(radius=1.5))

    # Composite the cleaned metallic Doom mask inside the hood
    head_clean = remove_dark_background(src_head, threshold=24, feather=18)
    head_resized = head_clean.resize((740, 740), Image.Resampling.LANCZOS)
    canvas.alpha_composite(head_resized, (142, 150))
    return canvas


def make_marvel_f4_icon():
    """Supersampled 3D glossy Fantastic Four cosmic-blue & silver emblem."""
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 512, 512

    # Outer metallic titanium ring
    d.ellipse((56, 56, 968, 968), fill=(180, 194, 210, 255), outline=(90, 104, 120, 255), width=18)
    d.ellipse((96, 96, 928, 928), fill=(16, 44, 96, 255), outline=(215, 230, 248, 255), width=14)
    # Inner cosmic blue radial gradient approximation
    for r in range(390, 20, -12):
        t = 1.0 - (r / 390.0)
        col = (int(12 + 32 * t), int(62 + 125 * t), int(158 + 95 * t), 255)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)

    # Subtle glowing ring
    d.ellipse((128, 128, 896, 896), outline=(100, 210, 255, 220), width=10)

    # Crisp geometric "4" with silver bevel + white core
    # Vertical stem, horizontal bar, diagonal
    four_polys = [
        [(545, 225), (655, 225), (655, 795), (545, 795)],  # vertical
        [(265, 540), (745, 540), (745, 645), (265, 645)],  # horizontal
        [(545, 225), (640, 225), (380, 565), (265, 565)],  # diagonal
    ]
    # Drop shadow
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for poly in four_polys:
        sd.polygon([(x + 12, y + 16) for x, y in poly], fill=(4, 14, 38, 180))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14))
    img.alpha_composite(shadow)

    d = ImageDraw.Draw(img)
    for poly in four_polys:
        d.polygon(poly, fill=(238, 246, 255, 255))
    return img


def make_marvel_arc_reactor_icon():
    """Supersampled 3D glossy Arc Reactor metallic & glowing cyan emblem."""
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 512, 512

    # Outer crimson & titanium bezel
    d.ellipse((48, 48, 976, 976), fill=(42, 48, 56, 255), outline=(165, 178, 192, 255), width=20)
    d.ellipse((96, 96, 928, 928), fill=(18, 24, 34, 255), outline=(212, 166, 64, 255), width=14)

    # Glowing cyan plasma ring
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((150, 150, 874, 874), outline=(40, 220, 255, 255), width=68)
    gd.ellipse((325, 325, 699, 699), fill=(120, 242, 255, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=28))
    img.alpha_composite(glow)

    d = ImageDraw.Draw(img)
    d.ellipse((165, 165, 859, 859), outline=(195, 248, 255, 255), width=36)

    # 10 metallic copper/titanium coils around the ring
    for k in range(10):
        ang = (2 * math.pi * k) / 10.0
        x1 = cx + 295 * math.cos(ang)
        y1 = cy + 295 * math.sin(ang)
        x2 = cx + 400 * math.cos(ang)
        y2 = cy + 400 * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=(52, 60, 72, 255), width=36)
        d.line([(x1, y1), (x2, y2)], fill=(182, 146, 78, 255), width=14)

    # Bright inner core
    d.ellipse((345, 345, 679, 679), fill=(175, 245, 255, 255), outline=(255, 255, 255, 255), width=14)
    d.ellipse((415, 415, 609, 609), fill=(255, 255, 255, 255))
    return img


def make_marvel_shield_icon():
    """Supersampled 3D glossy Vibranium concentric crimson/silver/blue Star Shield emblem."""
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 512, 512

    rings = [
        (464, (175, 24, 34, 255)),
        (374, (226, 232, 240, 255)),
        (284, (175, 24, 34, 255)),
        (194, (22, 58, 128, 255)),
    ]
    for r, col in rings:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col, outline=(25, 25, 30, 120), width=6)

    # 5-pointed brushed silver star
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = 175 if i % 2 == 0 else 68
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=(240, 245, 252, 255), outline=(140, 152, 168, 255))

    # Subtle specular sheen across upper-left
    sheen = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.pieslice((56, 56, 968, 968), 195, 285, fill=(255, 255, 255, 42))
    sheen = sheen.filter(ImageFilter.GaussianBlur(radius=22))
    img.alpha_composite(sheen)
    return img


def build_wallpapers():
    os.makedirs(WALL_DIR, exist_ok=True)
    # Wallpaper 1: Castle Doom panoramic matte painting
    w1_path = os.path.join(WALL_DIR, "01_Castle_Doom_Latveria.jpg")
    shutil.copy2(SRC_CASTLE, w1_path)
    print("Created wallpaper: 01_Castle_Doom_Latveria.jpg")

    # Wallpaper 2: Ultra-clean dark obsidian + emerald arcane Doom Mask desktop wallpaper (2560x1440)
    W, H = 2560, 1440
    bg = Image.new("RGB", (W, H), (6, 10, 9))
    draw = ImageDraw.Draw(bg)

    # Subtle radial emerald glow behind right-side focal point
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    fx, fy = int(W * 0.68), int(H * 0.50)
    for rad in range(760, 40, -24):
        t = 1.0 - (rad / 760.0)
        alpha = int(28 * (t ** 1.6))
        gd.ellipse((fx - rad, fy - rad, fx + rad, fy + rad), fill=(16, 158, 84, alpha))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=45))
    bg = Image.alpha_composite(bg.convert("RGBA"), glow_layer)

    # Subtle Latverian geometric circuit grid lines
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grd = ImageDraw.Draw(grid)
    step = 96
    for x in range(0, W, step):
        grd.line([(x, 0), (x, H)], fill=(26, 110, 62, 16), width=1)
    for y in range(0, H, step):
        grd.line([(0, y), (W, y)], fill=(26, 110, 62, 16), width=1)
    # Concentric arcane tech rings centered on Doom mask
    for rad in (420, 510, 610):
        grd.ellipse((fx - rad, fy - rad, fx + rad, fy + rad), outline=(36, 185, 102, 42), width=2)
    bg = Image.alpha_composite(bg, grid)

    # Blend the glowing Doom metallic mask cleanly on the right side
    doom_head = remove_dark_background(Image.open(SRC_DOOM_HEAD), threshold=20, feather=22)
    doom_head = doom_head.resize((920, 920), Image.Resampling.LANCZOS)
    bg.alpha_composite(doom_head, (fx - 460, fy - 460))

    w2_path = os.path.join(WALL_DIR, "02_Doctor_Doom_Obsidian.jpg")
    bg.convert("RGB").save(w2_path, "JPEG", quality=95)
    print("Created wallpaper: 02_Doctor_Doom_Obsidian.jpg")

    # Wallpaper 3: Latverian Gauntlet & Emerald Crest over darkened Castle Doom backdrop (2560x1440)
    castle = Image.open(SRC_CASTLE).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    castle = ImageEnhance.Brightness(castle).enhance(0.42)
    castle = ImageEnhance.Contrast(castle).enhance(1.18)
    castle = castle.filter(ImageFilter.GaussianBlur(radius=4))
    w3 = castle.convert("RGBA")

    # Subtle vignette + emerald aura at center-right
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    cx, cy = int(W * 0.50), int(H * 0.50)
    for rad in range(620, 40, -24):
        t = 1.0 - (rad / 620.0)
        vd.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(18, 175, 92, int(24 * t * t)))
    vig = vig.filter(ImageFilter.GaussianBlur(radius=40))
    w3 = Image.alpha_composite(w3, vig)

    crest = remove_dark_background(Image.open(SRC_GAUNTLET), threshold=22, feather=18)
    crest = crest.resize((780, 780), Image.Resampling.LANCZOS)
    w3.alpha_composite(crest, (cx - 390, cy - 390))

    w3_path = os.path.join(WALL_DIR, "03_Latveria_Royal_Crest.jpg")
    w3.convert("RGB").save(w3_path, "JPEG", quality=95)
    print("Created wallpaper: 03_Latveria_Royal_Crest.jpg")


def build_icons():
    os.makedirs(RAW_DIR, exist_ok=True)
    # Archive raw generated images
    for src, name in [
        (SRC_DOOM_HEAD, "doom_head_raw.jpg"),
        (SRC_GAUNTLET, "doom_gauntlet_raw.jpg"),
        (SRC_NETWORK, "doom_network_raw.jpg"),
        (SRC_FOLDER, "doom_folder_raw.jpg"),
    ]:
        shutil.copy2(src, os.path.join(RAW_DIR, name))

    head_img = Image.open(SRC_DOOM_HEAD)
    gauntlet_img = Image.open(SRC_GAUNTLET)
    network_img = Image.open(SRC_NETWORK)
    folder_img = Image.open(SRC_FOLDER)

    # 1. This PC: Hooded Doctor Doom iconic mask emblem
    save_ico(make_doom_this_pc_icon(head_img), "doom_this_pc")
    # 2. User Files: Armored Gauntlet & Emerald Orb Shield
    save_ico(remove_dark_background(gauntlet_img), "doom_user_files")
    # 3. Network: Latverian Arcane Tech Portal Globe
    save_ico(remove_dark_background(network_img), "doom_network")
    # 4. Recycle Bin (Empty): Dormant unlit gunmetal Doombot head
    save_ico(make_dormant_doombot(head_img), "doom_recycle_empty")
    # 5. Recycle Bin (Full): Active emerald-surging Doombot head
    save_ico(remove_dark_background(head_img), "doom_recycle_full")
    # 6. Custom Doom Folder
    save_ico(remove_dark_background(folder_img), "doom_folder")
    # 7-9. Bonus Marvel Character Emblems
    save_ico(make_marvel_f4_icon(), "marvel_fantastic_four")
    save_ico(make_marvel_arc_reactor_icon(), "marvel_arc_reactor")
    save_ico(make_marvel_shield_icon(), "marvel_vibranium_shield")


if __name__ == "__main__":
    build_wallpapers()
    build_icons()
    print("All wallpapers and ICO icons built successfully.")
