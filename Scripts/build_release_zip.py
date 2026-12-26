"""
Packages the clean customer-ready Doctor Doom Windows Theme ZIP in Release/.
"""

import os
import zipfile

BASE = r"C:\Users\Xander\.gemini\antigravity\scratch\DoctorDoom-Windows-Theme"
OUT_DIR = os.path.join(BASE, "Release")
os.makedirs(OUT_DIR, exist_ok=True)

zip_path = os.path.join(OUT_DIR, "DoctorDoom-Latveria-Windows-Theme-v1.0.zip")
root_files = [
    "DoctorDoom-Latveria.deskthemepack",
    "DoctorDoom.theme",
    "Install-DoctorDoomTheme.ps1",
    "Uninstall-DoctorDoomTheme.ps1",
    "README.md",
]
include_dirs = [
    ("Wallpapers", None),
    ("Icons", {".ico"}),
    ("Cursors", {".cur", ".png"}),
    ("Sounds", {".wav", ".vbs"}),
]

with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    top = "DoctorDoom-Windows-Theme"
    for rf in root_files:
        fp = os.path.join(BASE, rf)
        if os.path.exists(fp):
            zf.write(fp, os.path.join(top, rf))
    for dname, exts in include_dirs:
        dpath = os.path.join(BASE, dname)
        for f in sorted(os.listdir(dpath)):
            fp = os.path.join(dpath, f)
            if not os.path.isfile(fp):
                continue
            if exts and os.path.splitext(f)[1].lower() not in exts:
                continue
            zf.write(fp, os.path.join(top, dname, f))

print(f"[OK] Built Release ZIP: {zip_path} ({os.path.getsize(zip_path)/(1024*1024):.2f} MB)")
