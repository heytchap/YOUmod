# YOUmod — Custom Firmware & Companion App for the Sanremo YOU

<!-- [![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/heytchap) -->
[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)

**YOUmod** is an independent custom firmware and iOS companion app project for the **Sanremo YOU** espresso machine.

Built on top of official Sanremo **Display `D2.13`** and **Power `P3.10`** firmware, YOUmod adds native closed-loop flow & pressure profiling, a 46-preset library, on-device Shot Coach, Brew-by-Weight, Smart Standby + Time Slots, a completely redesigned high-contrast UI, and a native SwiftUI iOS companion app (`YOUmodApp`).

> **Disclaimer:** YOUmod is an independent community project and is not affiliated with or endorsed by Sanremo Coffee Machines. Flashing modified firmware carries hardware risk — read the [Safety & Rollback](#safety--stock-rollback) section before flashing.

---

## YOUmod `v0.4.0` in Action *(Real Firmware Captures)*

| 1. Pro+ Homescreen & 4 Themes | 2. Homescreen → Live Shot | 3. Shot → Post-Shot Coach |
| :---: | :---: | :---: |
| ![Pro+ Home and 4 Themes](docs/media/04_pro_plus_home.gif) | ![Homescreen to Live Shot](docs/media/01_home_to_shot.gif) | ![Live Shot to Shot Coach](docs/media/02_shot_to_coach.gif) |
| **Pro+** home layout with hero chart + 2×2 saved profile charts across *Dark, White, Light Grey, Grey* | Real-time `bar` & `ml/s` curves, stage progress, Ghost Curve overlay | Updated Shot Summary + **Shot Coach** showing both *Well balanced* and *Grind finer* feedback |

| 4. Profiles → 45-Preset Library | 5. Profiles → Stage Editor |
| :---: | :---: |
| ![Profiles to Preset Library](docs/media/03_profiles_to_library.gif) | ![Profile and Stage Editor](docs/media/05_profile_editor.gif) |
| 5-category library (*Meticulous, Decent, Antigravity, Lever, Turbo*) + live physics preview | From Profiles → Overview, swipe stage rows (*Copy / Edit / Delete*), inspect Stage Detail & exits, and adjust sliders |

---

## Full-Scope Features & Upgrades (Over Stock `D2.13 / P3.10`)

### 1. Native Closed-Loop Flow & Pressure Profiling
- Up to **12 stages per profile** with Pressure, Flow, or Duty control and flexible exit triggers (time, pressure, flow, volume, or weight).
- **Limiters & Per-Stage Temperature:** Set pressure caps on flow stages, flow caps on pressure stages, and live **Stage 2+ temperature targets** (auto-restored when the shot finishes).
- **Rotary-Pump Control Upgrades:** Automatic Fast Fill, slip-compensated low-flow tracking, stiff-puck oscillation damping, smooth post-bloom & linear-ramp slew, zero-flow **Manual & Paddle Bloom**, and live `ml/s` flow even on Paddle, Manual, and Classic shots.

### 2. 46-Preset Library & On-Device Physics Preview
- **46 curated profiles** built right onto the machine across 5 categories (*Meticulous, Decent, Antigravity, Lever, Turbo*) plus **28 personal slots** and a full on-screen 12-stage editor.
- On-device physics simulator lets you preview and scrub the expected pressure + flow curve of any profile before you pull a shot.

### 3. Live Shot UI, Shot History & On-Device Shot Coach
- Redesigned tall real-time **Live Shot** chart (`bar` + `ml/s` + stage progress + Ghost Curve overlay, with selectable *Card* or *Line tags* labels).
- Clean **Shot Summary** with interactive chart scrub, 3 KPI cards (*time / water in / output*), Peak pressure, Flow rate, Puck resistance, and Brew ratio (`1:X.X`).
- **On-Device Shot Coach:** Evaluates every shot's live telemetry into a tappable verdict (*Well balanced, Grind finer/coarser, Channeling sign, Ramp overshoot, Slow puck fill*) with 3 concrete reasons and a `TRY NEXT` dial-in tip.
- Persistent **Shot History** where you can long-press any past shot to pin it as a **Ghost Curve**.

### 4. Brew-by-Weight (Zero Hardware Mod) & Smart Yield
- Stream live Bluetooth scale weight (Acaia, Bookoo, Felicita, Decent) over local Wi-Fi via Beanconqueror, our Mac/ESP32 bridge, or our companion iOS app to auto-stop shots at target weight.
- **Pro Mode** tracks dose, brew ratio, and auto-learns puck water absorption for accurate scale-free volumetric yield estimates.

### 5. Redesigned Touchscreen UI & Quality-of-Life
- **4 Themes** (*White, Light Grey, Grey, Dark* — hold top bar to quick-cycle), **6 live-preview accents**, and **4 Home layouts** (*Pro, Pro+, Standard Wide, Standard Compact*).
- Modern touch gestures (swipe-back, swipe-row actions, hold-and-drag reorder), custom `0–60 min` screensaver with a taller `48×212` clock + boiler status card, and a **Low (ghost-touch filter)** sensitivity mode.

### 6. Smart Standby & Time Slots
- Automatic 3-stage **Smart Standby:** *Low Ready* (`85 °C` brew/group, `95 °C` steam) → *Coffee Eco* → wakeable *Overnight Standby*.
- Configurable **Time Slot idle policies** (*Low ready*, *Stay hot*, or *Full sleep*) inside scheduled `Full on` windows.

### 7. iOS Companion App *(Coming Soon)*
- Native SwiftUI app (currently in private development) with direct BLE scale Brew-by-Weight, visual 12-stage Profile Studio, Wi-Fi OTA profile push, 10 Hz shot journal, Visualizer.coffee export, and remote standby/purge/temp controls.

### 8. Safety & Easy Stock Rollback
- Every factory protection (`AL1–AL20` alarms, thermal cutoffs, pressure limits, watchdogs) remains 100% intact.
- Built-in **Display Boot Guard** automatically falls back to stock **SAFE** mode after 3 failed boots, and you can flash back to official Sanremo `D2.13 / P3.10` via USB at any time.

See [USER_GUIDE.md](USER_GUIDE.md) for full gesture and feature documentation, or browse all **46 built-in presets + community profiles** in the **[Interactive Profile Library](https://heytchap.github.io/YOUmod/profiles.html)** ([`profiles/`](profiles/)).

---

## ScaleRunner — Instant-Stop BLE Brew-by-Weight *(Seeed Studio XIAO ESP32-S3)*

Turn a **Seeed Studio XIAO ESP32-S3** (8 MB flash) plugged into your Sanremo YOU's USB-A port (or any 5V USB power adapter) into a standalone Brew-by-Weight bridge — zero phone or laptop needed:
- **Instant-Stop BLE ScaleRunner (`v1.1.0`):** Connects directly to your **Acaia Lunar (Classic / 2021), Pearl, or Pyxis** at 10 Hz over BLE, auto-syncs `Pro Mode → Global output` from the YOU (or takes a custom gram override), and fires `< 100 ms` instant stop using drip-lead prediction (`weight + flow * lead_s`).
- **Live Zero-Reload Dashboard (`http://youmod-ota.local/`):** Displays live weight, flow, shot phase, **Installed on YOU** Display & Power versions (`YOUmod v0.4.18` / `P12.28`), and a `Force Reboot YOU` control.
- **Required Hardware:** **Seeed Studio XIAO ESP32-S3** (8 MB flash, OPI PSRAM) + its included **U.FL external antenna** (snap on before powering up) + a USB cable for 5V power. *(Note: Wireless Virtual-USB firmware flashing is not supported on the Sanremo YOU — firmware updates still use a standard FAT32 USB flash drive.)*
- **1-Click Browser Flasher & Setup Guide:** **[heytchap.github.io/YOUmod/scalerunner.html](https://heytchap.github.io/YOUmod/scalerunner.html)** (flash straight from Chrome/Edge, then join the `YOUmod-OTA-Setup` hotspot at `http://192.168.4.1` to enter your Wi-Fi and YOU IP).

---

## Profile Library (Built-in & Community)

- **Browse & Download Profiles:** Open the **[Interactive Web Profile Library](https://heytchap.github.io/YOUmod/profiles.html)** to compare & preview Pressure + Flow curves and download any of the **46 built-in presets** or **community profiles** as `.json`, or browse [`profiles/`](profiles/) directly.
- **Upload Your Own Profile:** Use the **[Submit a Profile](../../issues/new?template=submit_profile.yml)** form (no Git required) or open a Pull Request adding a `.json` file to [`profiles/community/`](profiles/community/).

---

## Optional: Please consider supporting YOUmod!

YOUmod is an independent, free community project. Help me fund development costs for future improvements. YOUmod was built and is maintained by a one-man team. Grabbing a coffee on Ko-fi directly helps fund ongoing firmware development, testing hardware, AI compute, and the upcoming iOS companion app.

<!-- [![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/heytchap) -->
[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)

---

> [!WARNING]
> **Important Warning & Disclaimer:** YOUmod is an independent community modification and is **not affiliated with, endorsed by, or officially supported by Sanremo Coffee Machines**. Flashing modified firmware may void your factory warranty and carries inherent risk on a pressurized, high-temperature appliance. This software is provided **"AS IS"** without warranty of any kind — **you assume all risk and liability** from its installation and use. YOUmod and its author are not responsible for any machine damage, personal injury, property damage, or other loss.

---

## Download & Build YOUmod `v0.6.01`

*Update scope: **BOTH BOARDS REQUIRED** — flash BOTH `Midi.bin` (`Power 12.48`) and `image.bin` (`Display v0.6.01`). Optional **ScaleRunner `v1.3.11`** update available on the [ScaleRunner page](https://heytchap.github.io/YOUmod/scalerunner.html).*

**What's new in `v0.6.01` — Power `12.48` Quiet Pump Control, Simplified Settings IA, Continuity & Safety Hardening:**
- **Hardened Quiet Pump Control & Steam-Stay-OFF (`Power 12.48`):** Eliminates low-RPM pump clatter on declining pressure ramps (such as Decent Stage 3–4) via widened pressure-error filtering and gentle exponential duty glide while preserving crisp rising-ramp braking, hardens shot-state resets & pump calibration validation, and keeps the Steam boiler OFF across Coffee Eco & Time Slot wakes when turned off by the user.
- **Simplified Settings IA & Community Features (`Display v0.6.01`):** Streamlined 7-group Settings hub (`Brewing`, `Display`, `Power & standby`, `Machine & water`, `System & info`, `Technician`, `USB update`), dedicated **`Pro mode`** dial-in workspace (with clarified `Volumetric ~89ml / Auto estimate` display), adjustable **`Purge duration` (`2–10 s`, default `3 s`)** in `Brewing`, zero-scroll 6-row `Smart Brew`, consolidated `System & info`, scrollable decoded `Alarms log` (up to 32 EEPROM entries), and fixed `Settings → Display` crash.
- **UI Continuity, New Home Layouts & 6 Flow Upgrades (`Display v0.6.01`):** Added `Pro Calm` and `Pro+` (horizontal swipeable profile bar) layouts, matching tiny top-left `1`–`4` slot superscripts across Home quick-access tiles and `Saved` rows, bold `Saved / Library` hero header & `24 px` category sub-tabs matching `Coffee / Group / Steam`, promoted `Save | Try now` footer on Preset Preview, inline `+ Add stage` in Profile Overview (retiring duplicate boxed editor), canonical `y = 404` divider on Stage Editor, honest Home alarm routing (red status bar → Active Alarms; clean Settings hamburger → Settings with active alarms pinned at Row 0), and 3-page Shot Summary (`Shot · Coach · Metrics`) with `Compare` moved safely above `Delete` in `Shot options`.
- **Stability Fixes & ScaleRunner `v1.3.11`:** Fixed off-Home screensaver activation & timebase, steaming screensaver reset, Saved swipe-back Layer 2 restore, `Library > ...` new-profile menu, and Classic rename isolation. ScaleRunner `v1.3.11` holds 500 ms post-shot polling for 5 s so the bounce guard runs, widens startup sync to 45 s, formats Display `v0.6.01`, and disables legacy unauthenticated VUSB/ArduinoOTA routes by default.

YOUmod firmware updates are distributed as closed-source binary delta patches (`.ympatch`, **All Rights Reserved — personal, non-commercial use only**; zero Sanremo bytes hosted).

1. Open the **[YOUmod Web Firmware Builder](https://heytchap.github.io/YOUmod/#builder)** in your browser.
2. Download the official Sanremo **D2.13 / P3.10** firmware ZIP directly from Sanremo (linked on the builder page — keep a copy as your stock rollback).
3. Drop the official ZIP onto the builder page. Everything patches **100% locally in your browser** and verifies SHA-256 hashes for both boards:
   - **Display `image.bin`** (`YOUmod v0.6.01`, `1,635,552 B`): `340d6d83745da17884c92ff4a0ee682dd39775395e4f8c22c87939c418aa5770`
   - **Power `Midi.bin`** (`P3.10 v2 12.48`, `98,288 B`): `55051e6a3fee95657f362fb73d965cdeb5b5443957b85406e45058326610d919`
4. Copy **BOTH** `Midi.bin` and `image.bin` to the root of a **FAT32** USB drive (MBR, ≤ 32 GB) and flash via **Settings → USB update** (or full power-off → insert USB → power-on).

> [!TIP]
> **New to YOUmod? Read [Introduction to YOUmod — Complete User Guide](USER_GUIDE.md)**
> Plain-English walkthrough of your first 5 minutes after flashing, touch gestures, brewing flows, Shot Coach, the 46-preset library, building your own 12-stage profiles, Pro Mode, Smart Brew, ScaleRunner BBW, complete Settings directory, and troubleshooting.

---

## Feedback, Bug Reports & Feature Requests

We welcome testing reports, shot logs, profile ideas, and bug reports:
- **Found a bug or UI glitch?** Open a [Bug Report](../../issues/new?template=bug_report.yml).
- **Have an idea for a feature or UI tweak?** Open a [Feature Request](../../issues/new?template=feature_request.yml).
- **Sharing a profile or shot feedback?** Use [Profile & Shot Feedback](../../issues/new?template=shot_feedback.yml) or start a thread in [Discussions](../../discussions).

---

## License & Attribution

- **YOUmod Core (Closed Source — All Rights Reserved):** Firmware source code, binary patches (`.ympatch`), build/simulation tools, hardware bridges/OTA flashers, and the iOS companion app (`YOUmodApp`) are closed source and proprietary. Published binary patches are licensed for **personal, non-commercial use only**; commercial use or OEM/vendor incorporation is prohibited without a separate written license. See [LICENSE](LICENSE).
- **Preset Library & Public Docs (Open Source — MIT):** The Preset Library and the public documentation and showcase assets in this repository are released under the [MIT License](LICENSE).
- **Third-Party Firmware:** Sanremo firmware remains the property of Sanremo Coffee Machines and is not included in this repository.

Preset curves in the library are adapted for the Sanremo YOU rotary-pump architecture from open-source community profiles by **Decent Espresso** (`decentespresso/de1app`) and **MeticulousHome** (`ProfileDefaults` — MIT, `met-community-profiles` — Apache-2.0).
