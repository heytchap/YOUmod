# YOUmod v0.4.0 — Quick-Start & User Guide

Custom Display (`D2.13 smooth2`, `YOUmod v0.4.0`) + Power (`P3.10 v2 12.21`) firmware for the **Sanremo YOU**.

<!-- [![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/heytchap) -->
[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)

---

## 1. Building & Flashing

1. **Build your verified images** from the official Sanremo `D2.13 / P3.10` firmware using either:
   - The **YOUmod Web Firmware Builder** (`docs/index.html` / GitHub Pages), or
   - The CLI patcher: `python3 tools/patcher/youmod_patch.py apply YOU_CHANGELOG-fw-D2.13P3.10-1.zip`
2. **Prepare a USB drive:** Format as **FAT32** (MBR, ≤ 32 GB recommended) and copy the required file(s) to the **root** of the drive:

| Upgrading from | Copy to USB root | Boards flashed |
| --- | --- | --- |
| **Stock Sanremo** or **YOUmod ≤ v0.3.20** | `Midi.bin` **and** `image.bin` | **Both** Power + Display (Power first) |
| **YOUmod v0.3.21** | `image.bin` only | **Display only** (Power `12.21` unchanged) |

3. Turn the machine **OFF** and insert the USB drive.
4. **Flash Power (`Midi.bin`) first** (if upgrading Power): trigger Power Update from **Settings → System → Update** (or stock update menu), wait for completion, and power-cycle the machine.
5. **Flash Display (`image.bin`):** power ON while holding the touch screen (or trigger Display Update from **Settings → USB update**), wait for the progress bar to finish and reboot.
6. Verify in **Settings → System info**:
   - `Firmware`: **YOUmod v0.4.0**
   - `Display`: **D2.13 smooth2**
   - `Power`: **P3.10 v2 (12.21)**

> **Safety & Stock Recovery:** If the display fails to boot 3 times in a row, the built-in **Boot Guard** automatically falls back to stock **SAFE** mode. To return to stock at any time, flash the official Sanremo `P3.10 / D2.13` `Midi.bin` and `image.bin` via USB.

---

## 2. Gestures & Navigation

| Gesture | Where | Action |
| --- | --- | --- |
| **Swipe left-edge → right** | Any sub-screen | Go back |
| **Hold top status bar** | Home | Quick-cycle themes (`White → Light Grey → Grey → Dark`) |
| **Swipe row right** | Profiles / Preset Library / Stages | Reveal **Copy** & **Edit** (or **Duplicate**) |
| **Swipe row left** | Profiles / Stages | Reveal **Delete** |
| **Hold & drag** (wiggle mode) | Profiles / Stages | Reorder profiles or stages freely |
| **Long-press a row** | Shot History | **Pin / unpin** that shot as the active **Ghost Curve** |
| **Drag across chart** | Shot Summary / Overview / Preset Preview | Scrub exact time, pressure (`bar`), and flow (`ml/s`) |
| **Tap `Coach:` pill** | Shot Summary | Open full **Shot Feedback** modal with 3 reasons + `TRY NEXT` tip |

---

## 3. Core Features

### Profiles, 45-Preset Library & 12-Stage Editor
- **28 personal profile slots** (Flow, Pressure, and Custom) plus a **45-Preset Library** across 5 scrollable categories: **Meticulous**, **Decent**, **Antigravity**, **Lever**, and **Turbo**.
- **On-device Physics Preview:** Home, Library, Preset Preview, and Overview all simulate and plot physically coupled Pressure (amber) and Flow (cyan) curves.
- **Stage Editor:** Tap any stage to edit mode (Pressure / Flow / Duty), target, ramp, exit triggers (time, pressure, flow, volume/weight), and — on **Stage 2+** — **Stage temp** (`off` or `80.0–100.0 °C` in `0.5 °C` steps, `°C`/`°F` aware). Power `12.21` applies per-stage temperature live and restores your base brew temperature when the shot ends.

### Live Shot UI & On-Device Shot Coach
- **De-crowded Live Shot chart:** `210 px` plot with live pressure (`bar`), live flow (`ml/s` — including on Paddle, Manual, and Classic shots), Ghost Curve overlay, and live stage/bloom seconds counter.
- **Selectable Live chart labels:** Choose between **Card** *(default — colored swatches inside metric cards)* and **Line tags** *(live `bar` / `ml` badges riding the right tip of each curve)* in **Settings → Experience settings → Live chart labels**.
- **Manual Button Bloom:** Pressing Bloom during a Home Manual shot uses the same zero-flow pump clamp as physical Paddle Bloom.
- **Shot Coach:** Automatically evaluates every shot's pressure/flow telemetry into a color-coded verdict (`Well balanced`, `Grind finer`, `Grind coarser`, `Ramp overshoot`, `Channeling sign`, `Slow puck fill`) with 3 telemetry reasons and an actionable `TRY NEXT` tip.

### Pro Mode, Dose, Volumetric Est. & Brew-by-Weight
- **Dose & Ratio:** Set dose in Profile Overview or Live Shot to track live brew ratio (`1:X.X`) across Live Shot, Shot Summary, and Shot History.
- **Volumetric est. (`Auto` / `30–250 ml`):** Estimates cup yield without a scale by subtracting learned puck absorption from metered water in.
- **Brew-by-Weight:** Connect a Bluetooth scale via `YOUmodApp` (iOS), Beanconqueror, or `tools/telemetry/acaia_bbw_bridge.py` to stream live weight over local Wi-Fi and stop shots automatically at target yield.

### Rotary-Pump Control (`P3.10 v2 12.21`)
- **Post-bloom & linear-ramp upward slew:** Eliminates post-bloom pressure hammers and reduces overshoot on steep climbs.
- **Stiff-puck oscillation damping:** Smooths pressure and flow loops on high-resistance / low-compliance pucks.
- **Slip-compensated flow control:** Tracks low-flow preinfusion and declining-flow profiles smoothly under backpressure.

### Smart Standby, Time Slots & Screensaver
- **Smart Standby (`1×T / 2×T / 3×T`):** Progresses automatically from Full Ready → **Low Ready** (`85 °C` brew/group, `95 °C` steam) → Coffee Eco → Overnight Standby, and wakes cleanly on tap or brew.
- **Time Slot Idle Policy:** Choose what happens when idle inside a `Full on` Time Slot: **Low ready** *(default)*, **Stay hot**, or **Full sleep**.
- **Screensaver & Touch:** Custom `0–60 min` screensaver timeout, taller `48×212` clock with elevated boiler status card, and **Low (ghost filter)** touch sensitivity (150 ms dwell) in **Settings → Experience settings**.

### Customization (`Settings → Experience settings`)
- **Themes:** `White`, `Light Grey`, `Grey`, `Dark`
- **Accents:** 6 live-preview accent swatches (`Copper`, `Cobalt`, `Deep teal`, `Graphite`, `Burgundy`, `Olive`)
- **Home layouts:** `Pro`, `Pro+`, `Standard Wide`, `Standard Compact`

---

## Optional: Please consider supporting YOUmod!

Enjoying YOUmod? Support ongoing firmware development and the upcoming iOS companion app:

<!-- [![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/heytchap) -->
[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)
