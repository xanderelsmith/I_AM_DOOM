"""
Generates a Selar-compliant 1:1 square product cover image (1200x1200 px, < 1 MB)
for the Doctor Doom — Latveria Windows Theme Pack.
"""

import os
from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\Xander\.gemini\antigravity\scratch\DoctorDoom-Windows-Theme"
OUT_DIR = os.path.join(BASE, "Release")
S = 1200


def get_font(size, bold=True):
    return ImageFont.truetype(
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        size,
    )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = Image.open(os.path.join(BASE, "Wallpapers", "01_Castle_Doom_Latveria.jpg")).convert("RGB")
    sw, sh = src.size
    crop_x0 = int((sw - sh) * 0.62)
    bg = src.crop((crop_x0, 0, crop_x0 + sh, sh)).resize((S, S), Image.Resampling.LANCZOS)

    # Dark top & bottom bands for crisp contrast, Gothic Castle visible in the center
    overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(S):
        if y < 410:
            alpha = int(200 * (1.0 - y / 410.0) + 55)
        elif y > 650:
            alpha = int(215 * ((y - 650) / (S - 650)) + 55)
        else:
            alpha = 60
        od.line([(0, y), (S, y)], fill=(4, 12, 8, min(232, alpha)))
    cover = Image.alpha_composite(bg.convert("RGBA"), overlay)

    cd = ImageDraw.Draw(cover)
    cd.rectangle((24, 24, S - 24, S - 24), outline=(24, 235, 110, 200), width=4)

    def draw_centered(y, text, font, fill):
        bb = cd.textbbox((0, 0), text, font=font)
        tw = bb[2] - bb[0]
        cd.text(((S - tw) // 2, y), text, font=font, fill=fill)

    draw_centered(54, "WINDOWS 10 & 11 THEME PACK", get_font(28, True), (45, 255, 132, 255))
    draw_centered(94, "DOCTOR DOOM", get_font(96, True), (255, 255, 255, 255))
    draw_centered(200, "LATVERIA EDITION", get_font(44, True), (195, 245, 215, 255))

    # Row of 4 iconic desktop icons cleanly centered below header
    icons = ["doom_this_pc.ico", "doom_user_files.ico", "doom_network.ico", "doom_folder.ico"]
    ic_size = 112
    gap = 38
    start_x = (S - (4 * ic_size + 3 * gap)) // 2
    for idx, iname in enumerate(icons):
        im = Image.open(os.path.join(BASE, "Icons", iname)).convert("RGBA").resize((ic_size, ic_size), Image.Resampling.LANCZOS)
        cover.alpha_composite(im, (start_x + idx * (ic_size + gap), 272))

    # Bottom-right neon cursor preview card
    cur_prev = Image.open(os.path.join(BASE, "Cursors", "cursor_preview.png")).convert("RGBA").resize((460, 276), Image.Resampling.LANCZOS)
    card = Image.new("RGBA", (472, 288), (22, 225, 105, 230))
    card.paste(cur_prev, (6, 6))
    cover.alpha_composite(card, (S - 526, 755))

    # Bottom-left feature highlights
    cd = ImageDraw.Draw(cover)
    bullets = [
        "38 HD / 4K / 5K / 6K Wallpapers",
        "15 Neon-Green & White Cursors",
        "9 Custom Doom & Marvel Icons",
        "12 Action Sounds + Doom Voices",
        "1-Click Install + .deskthemepack",
    ]
    y = 758
    for b in bullets:
        cd.rounded_rectangle((64, y + 6, 82, y + 24), radius=4, fill=(24, 255, 118, 255))
        cd.text((98, y), b, fill=(245, 252, 248, 255), font=get_font(29, True))
        y += 58

    # Bottom centered badge
    badge_text = "INSTANT DOWNLOAD  •  1-CLICK WINDOWS INSTALL"
    f_badge = get_font(24, True)
    bb = cd.textbbox((0, 0), badge_text, font=f_badge)
    tw = bb[2] - bb[0]
    bx0 = (S - (tw + 64)) // 2
    cd.rounded_rectangle((bx0, S - 108, bx0 + tw + 64, S - 50), radius=12, fill=(16, 130, 64, 238), outline=(45, 255, 135, 255), width=3)
    cd.text((bx0 + 32, S - 94), badge_text, fill=(255, 255, 255, 255), font=f_badge)

    out_path = os.path.join(OUT_DIR, "Selar_Cover_DoctorDoom_Theme_Square.jpg")
    cover.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    print(f"[OK] Saved Selar 1:1 square cover: {out_path} ({S}x{S}, {os.path.getsize(out_path)//1024} KB)")


if __name__ == "__main__":
    main()
