# I AM DOOM — Ultimate Windows 10 & 11 Theme Pack

> *"All of you have lived stolen lives. But now... you must give them back."* — **Victor von Doom**

<p align="center">
  <img src="Release/Selar_Cover_DoctorDoom_Theme_Square.jpg" alt="I AM DOOM — Doctor Doom Latveria Windows Theme" width="480" />
</p>

Transform your Windows 10 or Windows 11 desktop into **Castle Doom (Latveria)** — complete with 38 high-resolution wallpapers, 15 custom glowing neon-emerald & white mouse cursors, 9 custom Doctor Doom & Marvel desktop icons, Lock Screen integration, and 12 custom Windows action sounds featuring iconic Doctor Doom voice lines.

---

## Sample Previews

> *"Hell answers to me! For I am DOOM!"*

<p align="center">
  <img src="Wallpapers/02_Doctor_Doom_Obsidian.jpg" alt="Doctor Doom Obsidian Minimalist Wallpaper" width="48%" />
  <img src="Wallpapers/37_Movie_doctor_doom_holding_stormbreaker_5h.jpg" alt="Doctor Doom Holding Stormbreaker 5K" width="48%" />
</p>
<p align="center">
  <img src="Wallpapers/01_Castle_Doom_Latveria.jpg" alt="Castle Doom Latveria Aurora Wallpaper" width="48%" />
  <img src="Wallpapers/25_Movie_doctor_doom_thor_avengers_doomsday_2026_zn.jpg" alt="Doctor Doom vs Thor Avengers Doomsday 4K" width="48%" />
</p>

> *"I was a god, Valeria. I found it... beneath me."* — **Doctor Doom**

---

## Features

### 1. 38 High-Resolution Wallpapers (`Wallpapers/`) — 1080p to 6K Slideshow
- **Custom Artwork (3):** Panoramic Castle Doom under an emerald aurora, minimalist obsidian Doom metallic mask, and Latverian Royal Gauntlet crest.
- **Curated HD–6K Doctor Doom Wallpapers (20):** Ranging from `1920×1080` Full HD up to `5993×3371` 6K.
- ***Avengers: Doomsday* Movie Stills (15):** Fourteen `3840×2160` 4K and one `5120×2880` 5K cinematic scenes.
- **Windows Lock Screen:** Automatically sets Castle Doom as your Windows Lock Screen background so Doom greets you before you even sign in.

### 2. 15 Stylized Neon-Emerald & White Mouse Cursors (`Cursors/`)
Sleek, smooth Bézier-curved futuristic cursors with luminous bright-white cores, glowing neon-green rims, and multi-DPI `32×32` + `48×48` `.cur` frames for every Windows pointer state:

<p align="center">
  <img src="Cursors/cursor_preview.png" alt="Doctor Doom Neon-Emerald & White Cursors Preview" width="680" />
</p>

### 3. 9 Custom Transparent Multi-Size Desktop Icons (`Icons/`)
**Applied automatically to Windows Desktop Icons:**
- **This PC:** `doom_this_pc.ico` — Hooded Doctor Doom metallic mask with gold clasps
- **User's Files:** `doom_user_files.ico` — Armored gauntlet gripping an emerald arcane orb
- **Network:** `doom_network.ico` — Latverian arcane-tech portal globe
- **Recycle Bin (Empty → Full):** `doom_recycle_empty.ico` (dormant unlit Doombot) → `doom_recycle_full.ico` (active emerald-surging Doombot)

**Bonus Icons (for custom folders & shortcuts):**
- `doom_folder.ico`, `marvel_fantastic_four.ico`, `marvel_arc_reactor.ico`, and `marvel_vibranium_shield.ico`

### 4. 12 Custom Action Sounds (`Sounds/`)
- **Windows Startup / Sign-In:** Iconic **"For I am DOOM!"** (`Doom_WindowsLogon.wav`) triggered immediately via Windows Task Scheduler (`AtLogOn`, or `AtStartup` at the Lock Screen when installed as Admin)
- **Doom Shutdown Shortcut:** Desktop **`Doom Shutdown`** shortcut plays **"All of you have lived stolen lives..."** (1.5× speed, `Doom_WindowsLogoff.wav`) before cleanly shutting down Windows
- **10 Everyday System Actions:** Subtle dark-orchestral metallic & arcane chimes for Notifications, Warnings, Critical Stop, Default Beep, Asterisk, UAC Prompt, USB Connect/Disconnect, Empty Recycle Bin, and Explorer Navigation

---

## Quick Install (Windows 10 & 11)

### Option 1 — Clone & Run the 1-Click Installer (Recommended)
```powershell
git clone https://github.com/xanderelsmith/I_AM_DOOM.git
cd I_AM_DOOM
powershell -ExecutionPolicy Bypass -File ".\Install-DoctorDoomTheme.ps1"
```

> **Tip (Lock Screen Startup Audio):** To hear *"For I am DOOM!"* right when the **Lock Screen** appears (before typing your PIN), run the installer once as Administrator:
> ```powershell
> Start-Process powershell -Verb RunAs -ArgumentList '-ExecutionPolicy Bypass -File ".\Install-DoctorDoomTheme.ps1"'
> ```

### Option 2 — Build a Portable `.deskthemepack`
```powershell
powershell -ExecutionPolicy Bypass -File ".\Scripts\build_themepack.ps1"
```
Then double-click the generated `DoctorDoom-Latveria.deskthemepack` to import into Windows Personalization.

---

## Uninstall / Restore Windows Defaults
Run the included uninstaller at any time to cleanly remove the theme, restore Windows Default cursors/sounds, and remove the Task Scheduler entry and desktop shortcut:
```powershell
powershell -ExecutionPolicy Bypass -File ".\Uninstall-DoctorDoomTheme.ps1"
```

---

## Regenerating Assets (Developers)
All build scripts are open source inside `Scripts/`:
- `Scripts/make_cursors.py` — Generates all 15 neon-emerald & white `.cur` cursors + preview sheet
- `Scripts/generate_sounds.py` — Synthesizes the 12 cinematic metallic/arcane `.wav` sounds (pure Python stdlib)
- `Scripts/build_assets.py` — Builds custom wallpapers and multi-resolution `.ico` files
- `Scripts/build_themepack.ps1` — Packages a self-contained `.deskthemepack` via Windows `makecab.exe`
- `Scripts/make_selar_square_cover.py` — Generates the 1200×1200 square cover graphic

## License
Scripts and original theme assets are released under the [MIT License](LICENSE). Doctor Doom and Marvel imagery/audio remain the property of their respective copyright holders.

---

> *"Doctor Doom does not beg. All hope lies in Doom."* 👑💚
