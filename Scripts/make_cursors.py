"""
Generates 15 ultra-sleek Rive-inspired Doctor Doom Windows .CUR cursors:
Smooth Bezier-curved futuristic geometry, luminous pure WHITE glossy cores,
delicate razor-thin NEON EMERALD GREEN edge highlights, and soft ambient green bloom.
Exports multi-DPI (32x32 + 48x48) standard 32-bit BGRA DIB .cur files.
"""

import math
import os
import struct
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = r"C:\Users\Xander\.gemini\antigravity\scratch\DoctorDoom-Windows-Theme"
CUR_DIR = os.path.join(BASE_DIR, "Cursors")

WHITE = (255, 255, 255, 255)
WHITE_SOFT = (240, 252, 245, 255)
NEON_BRIGHT = (24, 255, 120, 255)
NEON_MID = (0, 210, 88, 255)
DARK_CONTRAST = (4, 20, 11, 210)


def cubic_bezier(p0, p1, p2, p3, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts


def encode_dib_frame(rgba_img):
    w, h = rgba_img.size
    rgba = rgba_img.convert("RGBA")
    px = rgba.load()
    bih = struct.pack("<IIIHHIIIIII", 40, w, h * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    xor_bytes = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            xor_bytes.extend((b, g, r, a))
    row_bytes = ((w + 31) // 32) * 4
    and_bytes = bytearray()
    for y in range(h - 1, -1, -1):
        row = bytearray(row_bytes)
        for x in range(w):
            _, _, _, a = px[x, y]
            if a < 48:
                row[x // 8] |= (0x80 >> (x % 8))
        and_bytes.extend(row)
    return bih + bytes(xor_bytes) + bytes(and_bytes)


def save_cur(hi_res_img, dst_path, hotspot_32):
    sizes = [32, 48]
    frames = []
    for sz in sizes:
        im = hi_res_img.resize((sz, sz), Image.Resampling.LANCZOS)
        dib = encode_dib_frame(im)
        scale = sz / 32.0
        hx = min(sz - 1, max(0, int(round(hotspot_32[0] * scale))))
        hy = min(sz - 1, max(0, int(round(hotspot_32[1] * scale))))
        frames.append((sz, hx, hy, dib))

    header = struct.pack("<HHH", 0, 2, len(frames))
    offset = 6 + 16 * len(frames)
    entries = bytearray()
    blobs = bytearray()
    for sz, hx, hy, dib in frames:
        entries.extend(struct.pack(
            "<BBBBHHII",
            sz if sz < 256 else 0, sz if sz < 256 else 0,
            0, 0, hx, hy, len(dib), offset,
        ))
        blobs.extend(dib)
        offset += len(dib)

    with open(dst_path, "wb") as f:
        f.write(header + bytes(entries) + bytes(blobs))


def new_canvas():
    return Image.new("RGBA", (256, 256), (0, 0, 0, 0))


def style_rive_doom(white_shape, neon_accent=None, rim_px=4):
    """
    Takes a razor-clean white vector shape (256x256 RGBA) and applies the sleek
    Rive-meets-Doctor-Doom finish:
      - Soft ambient neon-emerald outer glow (not muddy, tight & luminous)
      - Subtle dark-emerald micro-shadow for legibility on white windows
      - Delicate crisp neon-emerald rim-light tracing the silhouette
      - Pure luminous white interior with subtle glossy bevel
    """
    out = new_canvas()
    w_alpha = white_shape.split()[3]

    # 1. Soft atmospheric neon emerald bloom
    neon_base = Image.new("RGBA", white_shape.size, NEON_BRIGHT)
    neon_base.putalpha(w_alpha.filter(ImageFilter.MaxFilter(rim_px * 2 + 1)))
    bloom = neon_base.filter(ImageFilter.GaussianBlur(radius=14))
    # Reduce outer bloom alpha slightly so it looks refined & glassy, not blobby
    ba = bloom.split()[3].point(lambda p: int(p * 0.62))
    bloom.putalpha(ba)
    out.alpha_composite(bloom)

    # 2. Subtle dark contrast micro-rim for clean visibility over bright white UI
    dark_rim = Image.new("RGBA", white_shape.size, DARK_CONTRAST)
    dark_rim.putalpha(w_alpha.filter(ImageFilter.MaxFilter(rim_px * 2 + 5)).point(lambda p: int(p * 0.50)))
    out.alpha_composite(dark_rim)

    # 3. Tight, crisp neon-emerald rim light
    rim = Image.new("RGBA", white_shape.size, NEON_BRIGHT)
    rim.putalpha(w_alpha.filter(ImageFilter.MaxFilter(rim_px * 2 + 1)))
    out.alpha_composite(rim)

    # 4. Pure bright white vector body
    out.alpha_composite(white_shape)

    # 5. Optional delicate inner neon accent (micro-detail)
    if neon_accent is not None:
        out.alpha_composite(neon_accent)

    return out


def draw_rive_delta_pointer(img, scale=1.0, ox=0, oy=0):
    """
    Iconic sleek Rive-style curved futuristic delta/triangle pointer:
    Razor-sharp tip at (24, 24) -> hotspot (3, 3), smooth aerodynamic swept edges,
    graceful concave crescent base — clean, modern, and unmistakably styled.
    """
    def s(pt):
        return (ox + pt[0] * scale, oy + pt[1] * scale)

    tip = s((24, 24))
    right_wing = s((196, 118))
    notch = s((106, 128))
    left_wing = s((84, 210))

    poly = []
    # Tip -> Right wing (subtle sleek curve)
    poly.extend(cubic_bezier(tip, s((84, 50)), s((148, 84)), right_wing, 24))
    # Right wing -> Concave inner notch (graceful Rive curve)
    poly.extend(cubic_bezier(right_wing, s((162, 124)), s((130, 122)), notch, 20))
    # Notch -> Left wing (graceful concave arc)
    poly.extend(cubic_bezier(notch, s((98, 152)), s((92, 180)), left_wing, 20))
    # Left wing -> Tip (subtle sleek curve)
    poly.extend(cubic_bezier(left_wing, s((60, 148)), s((40, 84)), tip, 24))

    d = ImageDraw.Draw(img)
    d.polygon(poly, fill=WHITE)

    # Subtle glossy pearl facet on the lower-right half for 3D Rive polish
    facet = [tip] + cubic_bezier(tip, s((84, 50)), s((148, 84)), right_wing, 16) + \
            cubic_bezier(right_wing, s((162, 124)), s((130, 122)), notch, 14) + [tip]
    d.polygon(facet, fill=WHITE_SOFT)


def make_arrow():
    w = new_canvas()
    draw_rive_delta_pointer(w)
    # Tiny crisp neon-emerald chevron glint tucked cleanly at the concave notch
    acc = new_canvas()
    da = ImageDraw.Draw(acc)
    da.line([(90, 122), (105, 118), (110, 102)], fill=NEON_MID, width=5)
    return style_rive_doom(w, acc, rim_px=4), (3, 3)


def make_help():
    w = new_canvas()
    draw_rive_delta_pointer(w, scale=0.78, ox=0, oy=0)
    d = ImageDraw.Draw(w)
    # Sleek thin modern '?' glyph
    d.arc((162, 134, 224, 190), 195, 45, fill=WHITE, width=14)
    d.line([(214, 166), (192, 190), (192, 206)], fill=WHITE, width=14)
    d.ellipse((184, 218, 200, 234), fill=WHITE)
    return style_rive_doom(w, rim_px=4), (3, 3)


def make_appstarting():
    w = new_canvas()
    draw_rive_delta_pointer(w, scale=0.76, ox=0, oy=0)
    d = ImageDraw.Draw(w)
    # Sleek minimalist Rive dual-arc loader ring at bottom-right
    cx, cy, r = 188, 188, 36
    d.arc((cx - r, cy - r, cx + r, cy + r), 210, 350, fill=WHITE, width=11)
    d.arc((cx - r, cy - r, cx + r, cy + r), 30, 170, fill=WHITE, width=11)
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=WHITE)
    return style_rive_doom(w, rim_px=4), (3, 3)


def make_wait():
    """Ultra-sleek Rive minimalist orbital arcs around a sharp glowing Latverian diamond."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    cx, cy = 128, 128
    # Outer slender sweeping twin arcs
    r1 = 84
    d.arc((cx - r1, cy - r1, cx + r1, cy + r1), 205, 345, fill=WHITE, width=13)
    d.arc((cx - r1, cy - r1, cx + r1, cy + r1), 25, 165, fill=WHITE, width=13)
    # Inner slender counter-arcs
    r2 = 54
    d.arc((cx - r2, cy - r2, cx + r2, cy + r2), 295, 75, fill=WHITE_SOFT, width=9)
    d.arc((cx - r2, cy - r2, cx + r2, cy + r2), 115, 255, fill=WHITE_SOFT, width=9)
    # Razor-sharp luminous white diamond core
    d.polygon([(cx, cy - 22), (cx + 22, cy), (cx, cy + 22), (cx - 22, cy)], fill=WHITE)
    return style_rive_doom(w, rim_px=4), (16, 16)


def make_crosshair():
    """Precision slender tapered darts around a crisp open center."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    cx, cy = 128, 128
    # 4 sleek needle darts
    d.polygon([(cx, 96), (cx - 10, 34), (cx, 24), (cx + 10, 34)], fill=WHITE)
    d.polygon([(cx, 160), (cx - 10, 222), (cx, 232), (cx + 10, 222)], fill=WHITE)
    d.polygon([(96, cy), (34, cy - 10), (24, cy), (34, cy + 10)], fill=WHITE)
    d.polygon([(160, cy), (222, cy - 10), (232, cy), (222, cy + 10)], fill=WHITE)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=WHITE)
    return style_rive_doom(w, rim_px=3), (16, 16)


def make_ibeam():
    """Ultra-slender luminous white beam with graceful curved concave serifs."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    cx = 128
    d.rounded_rectangle((cx - 6, 34, cx + 6, 222), radius=5, fill=WHITE)
    # Smooth curved serifs top & bottom
    d.arc((82, 4, 174, 44), 20, 160, fill=WHITE, width=11)
    d.arc((82, 212, 174, 252), 200, 340, fill=WHITE, width=11)
    return style_rive_doom(w, rim_px=3), (16, 16)


def make_nwpen():
    """Sleek aerodynamic tapered stylus pen pointing bottom-left (4, 27)."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    # Tapered sleek stylus body
    pts = [
        (32, 224),   # fine nib tip
        (60, 162),
        (184, 38),
        (202, 26),   # rounded cap
        (230, 54),
        (218, 72),
        (94, 196),
    ]
    d.polygon(pts, fill=WHITE)
    acc = new_canvas()
    da = ImageDraw.Draw(acc)
    da.line([(68, 166), (90, 188)], fill=NEON_MID, width=6)
    return style_rive_doom(w, acc, rim_px=4), (4, 27)


def make_no():
    """Refined slender glowing white circle with clean diagonal slash."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    d.ellipse((42, 42, 214, 214), outline=WHITE, width=16)
    d.line([(72, 72), (184, 184)], fill=WHITE, width=16)
    return style_rive_doom(w, rim_px=4), (16, 16)


def draw_rive_double_arrow(angle_deg):
    """Slender sleek Rive-style twin curved delta arrowheads on a delicate stem."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    cx, cy = 128, 128
    # Slender stem
    d.rounded_rectangle((cx - 7, 56, cx + 7, 200), radius=4, fill=WHITE)
    # Top sleek curved delta head
    top_poly = (
        cubic_bezier((cx, 20), (cx + 16, 44), (cx + 32, 64), (cx + 42, 82), 16)
        + cubic_bezier((cx + 42, 82), (cx + 18, 70), (cx - 18, 70), (cx - 42, 82), 16)
        + cubic_bezier((cx - 42, 82), (cx - 32, 64), (cx - 16, 44), (cx, 20), 16)
    )
    d.polygon(top_poly, fill=WHITE)
    # Bottom sleek curved delta head
    bot_poly = (
        cubic_bezier((cx, 236), (cx + 16, 212), (cx + 32, 192), (cx + 42, 174), 16)
        + cubic_bezier((cx + 42, 174), (cx + 18, 186), (cx - 18, 186), (cx - 42, 174), 16)
        + cubic_bezier((cx - 42, 174), (cx - 32, 192), (cx - 16, 212), (cx, 236), 16)
    )
    d.polygon(bot_poly, fill=WHITE)

    if angle_deg != 0:
        w = w.rotate(angle_deg, resample=Image.Resampling.BICUBIC)
    return style_rive_doom(w, rim_px=4), (16, 16)


def make_sizeall():
    """4 sleek curved delta chevrons orbiting a luminous center dot."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    cx, cy = 128, 128
    # Build one top chevron and rotate 4 times
    chev = new_canvas()
    dc = ImageDraw.Draw(chev)
    poly = (
        cubic_bezier((cx, 22), (cx + 14, 42), (cx + 28, 58), (cx + 36, 72), 14)
        + cubic_bezier((cx + 36, 72), (cx + 14, 60), (cx - 14, 60), (cx - 36, 72), 14)
        + cubic_bezier((cx - 36, 72), (cx - 28, 58), (cx - 14, 42), (cx, 22), 14)
    )
    dc.polygon(poly, fill=WHITE)
    for ang in (0, 90, 180, 270):
        w.alpha_composite(chev.rotate(ang, resample=Image.Resampling.BICUBIC))
    d = ImageDraw.Draw(w)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=WHITE)
    return style_rive_doom(w, rim_px=4), (16, 16)


def make_uparrow():
    """Sleek upward aerodynamic curved delta spear."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    cx = 128
    d.rounded_rectangle((cx - 11, 88, cx + 11, 226), radius=8, fill=WHITE)
    head = (
        cubic_bezier((cx, 20), (cx + 22, 54), (cx + 44, 86), (cx + 58, 112), 18)
        + cubic_bezier((cx + 58, 112), (cx + 24, 96), (cx - 24, 96), (cx - 58, 112), 18)
        + cubic_bezier((cx - 58, 112), (cx - 44, 86), (cx - 22, 54), (cx, 20), 18)
    )
    d.polygon(head, fill=WHITE)
    return style_rive_doom(w, rim_px=4), (16, 3)


def make_hand():
    """Ultra-sleek, refined modern pointing hand (smooth rounded fingers, curved ergonomic palm)."""
    w = new_canvas()
    d = ImageDraw.Draw(w)
    # Slender index finger centered at x=92 (hotspot 11, 3)
    d.rounded_rectangle((78, 22, 106, 146), radius=14, fill=WHITE)
    # Refined curved middle, ring, pinky fingers
    d.rounded_rectangle((112, 82, 138, 152), radius=13, fill=WHITE)
    d.rounded_rectangle((144, 92, 168, 158), radius=12, fill=WHITE)
    d.rounded_rectangle((174, 108, 196, 168), radius=11, fill=WHITE)
    # Smooth angled thumb
    thumb = [
        (78, 116), (48, 126), (40, 142), (48, 158), (86, 186), (92, 142)
    ]
    d.polygon(thumb, fill=WHITE)
    d.ellipse((38, 126, 66, 156), fill=WHITE)
    # Smooth ergonomic rounded palm
    d.rounded_rectangle((76, 122, 196, 224), radius=42, fill=WHITE)
    # Subtle thin neon-mint finger crease accents for refined readability
    acc = new_canvas()
    da = ImageDraw.Draw(acc)
    da.line([(109, 94), (109, 136)], fill=NEON_MID, width=4)
    da.line([(141, 104), (141, 140)], fill=NEON_MID, width=4)
    da.line([(171, 118), (171, 148)], fill=NEON_MID, width=4)
    return style_rive_doom(w, acc, rim_px=4), (11, 3)


def main():
    os.makedirs(CUR_DIR, exist_ok=True)
    builders = [
        ("doom_arrow", make_arrow),
        ("doom_help", make_help),
        ("doom_appstarting", make_appstarting),
        ("doom_wait", make_wait),
        ("doom_cross", make_crosshair),
        ("doom_ibeam", make_ibeam),
        ("doom_nwpen", make_nwpen),
        ("doom_no", make_no),
        ("doom_sizens", lambda: draw_rive_double_arrow(0)),
        ("doom_sizewe", lambda: draw_rive_double_arrow(90)),
        ("doom_sizenwse", lambda: draw_rive_double_arrow(45)),
        ("doom_sizenesw", lambda: draw_rive_double_arrow(-45)),
        ("doom_sizeall", make_sizeall),
        ("doom_uparrow", make_uparrow),
        ("doom_hand", make_hand),
    ]

    cols, rows = 5, 3
    cell = 160
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (7, 13, 10, 255))
    sd = ImageDraw.Draw(sheet)

    for idx, (name, fn) in enumerate(builders):
        hi_img, hotspot = fn()
        dst = os.path.join(CUR_DIR, f"{name}.cur")
        save_cur(hi_img, dst, hotspot)
        print(f"[OK] {name}.cur (hotspot={hotspot})")

        c, r = idx % cols, idx // cols
        x0, y0 = c * cell, r * cell
        sd.rectangle((x0 + 6, y0 + 6, x0 + cell - 6, y0 + cell - 6), fill=(11, 20, 16, 255), outline=(22, 92, 54, 255), width=2)
        thumb = hi_img.resize((104, 104), Image.Resampling.LANCZOS)
        sheet.alpha_composite(thumb, (x0 + 28, y0 + 18))
        sd.text((x0 + 18, y0 + 130), name.replace("doom_", ""), fill=(205, 250, 222, 255))

    preview_path = os.path.join(CUR_DIR, "cursor_preview.png")
    sheet.convert("RGB").save(preview_path, "PNG")
    print(f"Saved preview sheet: {preview_path}")


if __name__ == "__main__":
    main()
