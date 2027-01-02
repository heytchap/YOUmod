# YOUmod — Custom Firmware & Companion App for the Sanremo YOU

<!-- [![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/heytchap) -->
[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)

**YOUmod** is an independent custom firmware and iOS companion app project for the **Sanremo YOU** espresso machine.

Built on top of official Sanremo **Display `D2.13`** and **Power `P3.10`** firmware, YOUmod adds native closed-loop flow, pressure & pulse-percolation profiling, a 47-preset library, on-device Shot Coach, Brew-by-Weight, Smart Standby + Time Slots, a completely redesigned high-contrast UI, and a native SwiftUI iOS companion app (`YOUmodApp`).

> **Disclaimer:** YOUmod is an independent community project and is not affiliated with or endorsed by Sanremo Coffee Machines. Flashing modified firmware carries hardware risk — read the [Safety & Rollback](#safety--stock-rollback) section before flashing.

---

## YOUmod `v0.6.4` in Action *(Real Firmware Captures)*

| 1. Home, Carousel, Themes & Thermal | 2. Warmup Drum → Live Shot | 3. 3-Page Summary & Shot Coach |
| :---: | :---: | :---: |
| ![YOUmod Home, Carousel, Themes and Thermal](docs/media/04_pro_plus_home.gif) | ![Braun Warmup Drum to Live Shot](docs/media/01_home_to_shot.gif) | ![3-Page Summary and Shot Coach](docs/media/02_shot_to_coach.gif) |
| Default **YOUmod** Home with 4 Quick Slots & swipeable **Carousel**, *Carbon / Graphite / Warm Chalk* themes, and unified Coffee/Group/Steam controls | Braun rotating-drum warmup dial gliding across the red hairline into **Ready**, then real-time `bar`, `ml/s`, and Brew-by-Weight (`g`) curves | 3-page **Shot · Coach · Metrics** summary with 1-tap taste pills, showing both *Well balanced* and *Grind finer* diagnoses |

| 4. Profiles → 47-Preset Library | 5. Profiles → 4-Mode Stage Editor |
| :---: | :---: |
| ![Profiles to 47-Preset Library](docs/media/03_profiles_to_library.gif) | ![Profile and 4-Mode Stage Editor](docs/media/05_profile_editor.gif) |
| **47 curated profiles** across 5 categories (*Meticulous, Decent, Antigravity, Lever, Turbo* + Pour-Over) with live physics curve scrubbing | Configure **Pressure / Flow / Power / Pulse** targets, Step/Linear ramps, limiters, Stage temp, exit triggers, and fine value sliders |

---

## Full-Scope Features & Upgrades (Over Stock `D2.13 / P3.10`)

### 1. Native Closed-Loop Flow & Pressure Profiling
- Up to **12 stages per profile** with Pressure, Flow, Power (Duty), or **Pulse** (zero-pressure filter percolation) control and flexible exit triggers (time, pressure, flow, volume, or weight).
- **Limiters & Per-Stage Temperature:** Set pressure caps on flow stages, flow caps on pressure stages, and live **Stage 2+ temperature targets** (auto-restored when the shot finishes).
- **Rotary-Pump Control Upgrades:** Automatic Fast Fill, slip-compensated low-flow tracking, stiff-puck oscillation damping, smooth post-bloom & linear-ramp slew, zero-flow **Manual & Paddle Bloom**, and live `ml/s` flow even on Paddle, Manual, and Classic shots.

### 2. 47-Preset Library & On-Device Physics Preview
- **47 curated profiles** built right onto the machine across 5 categories (*Meticulous, Decent, Antigravity, Lever, Turbo*) plus **28 personal slots** and a full on-screen 12-stage editor.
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
- **3 Themes** (*Carbon, Graphite, Warm Stone*), **6 live-preview accents**, **6 customizable Standby clock styles**, and **3 Home layouts** (*Pro, Subdued, Standard Wide*) with *4 Quick Slots / Profile Slide / Carousel* pickers.
- Modern touch gestures (swipe-back, swipe-row actions, hold-and-drag reorder), Settings Search, `Fun stuff` hub (Bar Sign, Roulette, Ratio Calculator, Barista Stats, Blind A/B, Guest Mode), custom `0–60 min` screensaver with automatic pixel-shift, and a **Low (ghost-touch filter)** sensitivity mode.

### 6. Smart Standby & Time Slots
- Automatic 3-stage **Smart Standby:** *Low Ready* (`85 °C` brew/group, `95 °C` steam) → *Coffee Eco* → wakeable *Overnight Standby* (plus an opt-in **Deep standby** toggle for native stock screen-off sleep).
- Configurable **Time Slot idle policies** (*Low ready*, *Stay hot*, or *Full sleep*) inside scheduled `Full on` windows.

### 7. iOS Companion App *(Coming Soon)*
- Native SwiftUI app (currently in private development) with direct BLE scale Brew-by-Weight, visual 12-stage Profile Studio, Wi-Fi OTA profile push, 10 Hz shot journal, Visualizer.coffee export, and remote standby/purge/temp controls.

### 8. Safety & Easy Stock Rollback
- Every factory protection (`AL1–AL20` alarms, thermal cutoffs, pressure limits, watchdogs) remains 100% intact.
- Built-in **Display Boot Guard** automatically falls back to stock **SAFE** mode after 3 failed boots, and you can flash back to official Sanremo `D2.13 / P3.10` via USB at any time.

See [USER_GUIDE.md](USER_GUIDE.md) for full gesture and feature documentation, or browse all **47 built-in presets + community profiles** in the **[Interactive Profile Library](https://heytchap.github.io/YOUmod/profiles.html)** ([`profiles/`](profiles/)).

---

## ScaleRunner — Instant-Stop BLE Brew-by-Weight *(Seeed Studio XIAO ESP32-S3)*

Turn a **Seeed Studio XIAO ESP32-S3** (8 MB flash) powered by any standard **external 5V USB wall adapter** *(recommended — reserve the Sanremo YOU's USB-A port strictly for brief FAT32 USB-stick firmware updates)* into a standalone Brew-by-Weight bridge over Wi-Fi — zero phone or laptop needed:
- **Instant-Stop BLE ScaleRunner & LAN Companion Hub (`v1.4.1h`):** Connects directly to 12 BLE scale protocols (Acaia Official Open Protocol v1.0, Bookoo, Felicita, Decent, Varia AKU, Timemore, Eureka, Hiroia, Skale, SmartChef, Difluid, Generic) at 10 Hz over BLE, auto-syncs `Pro Mode → Global output` (up to `350 g` Pour-Over + isolated Stepdown learned loss + reliable Issue #62 mid-shot target sync), fires `< 100 ms` WebSocket instant stop, supports opt-in **First-Drop Stage-Advance** (`Power 12.62+`), and serves a hardened LAN web UI (**ScaleRunner | Profiles OTA | Shot Log | Integrations**) with non-blocking Wi-Fi JSON profile push to slots `0..15`, 12-shot journal, NTP-synced multi-series Visualizer export (grouphead input flow + scale weight flow + water dispensed), 1-click AI Shot Coach links, and compliance-adjusted **Hydraulic Drift / 3-Way Check** monitoring.
- **Live Zero-Reload Dashboard (`http://youmod-ota.local/`):** Displays live weight, flow, shot phase, **Installed on YOU** Display & Power versions (`YOUmod v0.7.6f` / `P12.73`), and a `Force Reboot YOU` control.
- **Required Hardware:** **Seeed Studio XIAO ESP32-S3** (8 MB flash, OPI PSRAM) + its included **U.FL external antenna** (snap on before powering up) + a USB cable for 5V power. *(Note: Wireless Virtual-USB firmware flashing is not supported on the Sanremo YOU — firmware updates still use a standard FAT32 USB flash drive.)*
- **1-Click Browser Flasher & Setup Guide:** **[heytchap.github.io/YOUmod/scalerunner.html](https://heytchap.github.io/YOUmod/scalerunner.html)** (supports **Stable `v1.4.1h`**, **Preview `v1.5.0-beta.4f`**, and **Beta `v1.5.0-beta.4f`** with NTP UTC clock + Visualizer input/weight flow, reliable Issue #62 mid-shot target sync, hardened Multi-Stage Weight Exits, Visualizer.coffee auto-upload, Home Assistant MQTT auto-discovery, and 1-click Web Profile Library LAN OTA — flash straight from Chrome/Edge, then join the `YOUmod-OTA-Setup` hotspot at `http://192.168.4.1` to enter your Wi-Fi and YOU IP).

---

## Release Channels: Stable, Preview (RC) & Beta

| Channel | YOUmod Firmware | ScaleRunner | What It Means | Direct Links |
| --- | --- | --- | --- | --- |
| **Stable *(Default)*** | **`v0.7.6f`** (`Display v0.7.6f` + `Power 12.73`) | **`v1.4.1h`** | Recommended for daily brewing — hardware-proven firmware with no experimental changes. | [Builder](https://heytchap.github.io/YOUmod/?channel=stable#builder) · [ScaleRunner](https://heytchap.github.io/YOUmod/scalerunner.html?channel=stable) |
| **Preview *(RC)*** | **`v0.8.0-rc.2`** (`Display v0.8.0-rc2` + `Power 12.75`) | **`v1.5.0-beta.4f`** | Feature-frozen release candidate for the next Stable — bug fixes and polish only while completing final validation. | [Builder](https://heytchap.github.io/YOUmod/?channel=preview#builder) · [ScaleRunner](https://heytchap.github.io/YOUmod/scalerunner.html?channel=preview) |
| **Beta *(Early Access)*** | **`v0.9.0-beta.1b`** (`Display v0.9.0-b1b` + `Power 12.75`) | **`v1.5.0-beta.4f`** | Early access for testers — brand-new features in active development (**Lossless QR v2**, Hub Golden Shot `v1.2`, upcoming `v0.9` telemetry). Expect rapid updates; keep a Stable FAT32 USB rollback stick handy. | [Builder](https://heytchap.github.io/YOUmod/?channel=beta#builder) · [ScaleRunner](https://heytchap.github.io/YOUmod/scalerunner.html?channel=beta) |

- **What's in Preview (`v0.8.0-rc.2`):** True Volume-Driven Lever Spring (`M_SPRING`, with Stage-1 / low-entry smooth ramp guard), Puck Resistance `R(t)` overlay + 1-Tap Coach Quick Apply & Undo, `System | Health` Preventive Maintenance Dashboard (Water filter `150/200/300 L`, Backflush & Group gasket counters), pressure-compensated `Est. hot water ~ml`, Shot Coach Stepdown choke fix (Issue #60), full cross-platform Spring/Pulse/weight-exit parity, transparent QR v1 partial-preview labels, and ScaleRunner `v1.5.0-beta.4f` (Issue #66 NTP clock + Visualizer input & weight flow, Issue #62 reliable mid-shot target sync, hardened Multi-Stage Weight Exits, Visualizer.coffee auto-upload, Home Assistant MQTT, Web LAN OTA).
- **What's new in Beta (`v0.9.0-beta.1b`):** Everything in `v0.8.0-rc.2` plus **Lossless Profile Share QR v2** (full 12-stage, 3-exit, Spring, Pulse, and stage-temperature binary QR v2 with CRC-16 and explicit V8 overflow protection) and **Hub Golden Shot `v1.2`** — Power `12.75` is unchanged from `v0.8.0-rc.2`.
- **Easy Rollback:** Switch back to **`v0.7.6f` Stable** (or official stock `D2.13 / P3.10`) via FAT32 USB anytime — EEPROM settings, bean slots, and shot history remain backwards-compatible.

---

## Profile Library (Built-in & Community)

- **Browse & Download Profiles:** Open the **[Interactive Web Profile Library](https://heytchap.github.io/YOUmod/profiles.html)** to compare & preview Pressure + Flow curves and download any of the **47 built-in presets** or **community profiles** as `.json`, or browse [`profiles/`](profiles/) directly.
- **Community Preset Picker & Dial-In Guide:** Try the unofficial **[YOUmod Shot Guide](https://hatem3221.github.io/apps/shot-guide/)** (community web app by Hatem Essawi) to pick a starting preset by roast, drink, and grinder, inspect stage-by-stage breakdowns, and calculate dose-to-yield targets.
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

## Download & Build YOUmod `v0.7.6f`

*Update scope: **DISPLAY-ONLY FROM `v0.7.6c` / `v0.7.6d` / `v0.7.6e`** (`image.bin` Display `v0.7.6f`; Power `12.73` unchanged). **BOTH BOARDS** from `v0.7.6b` or earlier (`Midi.bin` Power `12.73` + `image.bin` Display `v0.7.6f`). Paired with ScaleRunner **`v1.4.1h`**.*

**What's new in `v0.7.6f` & ScaleRunner `v1.4.1h` (Display `v0.7.6f` + Power `12.73` + ScaleRunner `v1.4.1h`):**
- **Fast Stepdown & Dose Target Auto-Sync ([Issue #67](https://github.com/heytchap/YOUmod/issues/67), ScaleRunner `v1.4.1h` & `v1.5.0-beta.4f`):** Prevents ScaleRunner from staying stuck on a previous 58 mm target after switching to Stepdown (e.g., 41 mm) or changing dose — tightens idle target polling to a coprime `1.4 s` cadence (catching every `4 s` target burst cleanly), automatically fast-polls at `0.75 s` whenever basket diameter or dose changes (or after an unsynced shot), extends startup sync to `90 s`, and reads target state before the `8 s` idle heartbeat so heartbeats never overwrite a target burst.
- **Visualizer.coffee Clock & Input Flow Fix ([Issue #66](https://github.com/heytchap/YOUmod/issues/66), ScaleRunner `v1.4.1h` & `v1.5.0-beta.4f`):** Initializes automatic NTP UTC clock sync on Wi-Fi connect (with an automatic HTTPS `Date` header fallback on LANs blocking UDP 123) so exported shots always carry the true shot timestamp instead of `Dec 22, 2025`, and upgrades Visualizer.coffee auto-upload and manual JSON export to multi-series JSON recording both **grouphead input flow** (`ml/s` from the volumeter) and **scale weight flow** (`g/s`) alongside **cumulative weight** and **water dispensed**.
- **ScaleRunner Mid-Shot Target Sync Fix ([Issue #62](https://github.com/heytchap/YOUmod/issues/62), ScaleRunner `v1.4.1d` & `v1.5.0-beta.4b`):** Fixed a race condition where switching profiles (or uploading a new profile) right before pressing Brew could leave ScaleRunner locked onto the previous profile's target weight if the machine's Wi-Fi cache hadn't refreshed within the first second. ScaleRunner now retries target sync cleanly past initial cache lag (up to 12 s while yielding to stops/knocks) and confirms unchanged targets at 3.5 s, plus fast-polls right after Profile OTA upload.
- **Shot Coach Stepdown Choke & Stall Detection Fix ([Issue #60](https://github.com/heytchap/YOUmod/issues/60), Display `v0.7.6f`):** Fixed a bug where severely choked/stalled shots on small Stepdown baskets (e.g., 41mm) could be misgraded as `Well balanced` instead of `Grind coarser`. Extraction windowing now preserves post-peak `0.0 ml/s` choked tails on declining-pressure profiles while still ignoring early pump-off blooms, and Shot Coach catches sustained post-peak stalls (`<= 0.2 ml/s` raw flow under `>= 3.0 bar` after reaching `>= 6.0 bar`) cleanly across all basket sizes.

**Included from `v0.7.6e` — Auto-Scaled Dual-Axis Charts, Free-Glide Wand Purge Sliders & ScaleRunner `v1.4.1c`:**
- **Unified Auto-Scaled Dual-Axis Charts (Display `v0.7.6e`):** Post-shot Summary, Shot History, and Profile Preview (both v2 Flow/Pressure and Classic profiles) now share crisp dual Y-axes with explicit **`bar`** (orange, left) and **`ml/s`** (blue, right) headers, subtle horizontal gridlines, and independent clean ceilings (`4 / 6 / 8 / 10 / 12 / 16 bar` and `4 / 6 / 8 / 10 / 12 ml/s`) so low-pressure blooming and filter pulls fill the chart cleanly.
- **Free-Glide Wand Purge Sliders & Edge-Swipe Lockout (Display `v0.7.6e`):** Both sliders on the **Wand purge** sheet (`Delay after steaming` `2–15 s` and `Purge burst` `0.5–1.5 s`) are symmetrically inset from the screen edges, glide freely at 1 px resolution while dragging (zero step snapping or deadzone), and lock out left-edge back-swipe strictly inside the slider band while keeping edge-swipe back active above/below.
- **ScaleRunner `v1.4.1c` Hydraulic Drift Calibration:** Raised the post-saturation hydraulic drift base threshold (`0.85 ml/s` + `20%` K-factor tolerance) to eliminate false `[Leak?]` alerts from normal 9-bar Hall-impeller micro-ripples on healthy machines, and clarified the 15 s blind-basket check (watch the group exhaust into the drip tray).

**Included from `v0.7.6d` — Streamlined 2-Slider Wand Purge & Settings Placement (Display `v0.7.6d` + Power `12.73`):**
- **Settings & Search Placement:** Added **`Steam wand purge`** directly under **Settings → Machine & water** (right next to **Auto-backflush**) and indexed it in **Settings Search** (`steam`, `wand`, `purge`), while keeping the quick shortcut on **Home → Steam**. Renamed **Settings → Brewing → Brew behavior → Purge duration** to **`Group purge`**.

**Included from `v0.7.6c` — Group Cold-Start Overshoot Fix ([Issue #50](https://github.com/heytchap/YOUmod/issues/50), Power `12.73` — Pure Sector-4, Zero Tier-2 Harvest):**
- **Earlier Group Cold-Start Braking Handoff (Power `12.73`):** Keeps fast cold-start heating through `~target - 8.8 °C`, then hands off back to the stock Group PID braking curve much earlier (at `target - 7.0 °C` instead of `target - 2.0 °C`), giving the E61 brass grouphead a full `7.0 °C` braking runway to settle cleanly on target without cold-start overshoot.

**Included from `v0.7.6b` — Settings Persistence & Standby/Temperature Reliability Fix ([Issue #49](https://github.com/heytchap/YOUmod/issues/49), Power `12.71` + Display `v0.7.6b` + ScaleRunner `v1.4.1b`):**
- **Closed-Loop Verified Settings Sync (Display `v0.7.6b`):** Every Display-to-Power setting change (Standby ON/OFF, Standby timer, Coffee/Group target temperature, Steam pressure, Water mix) is now automatically read back and verified against the Power board, retrying seamlessly if a link message is dropped or queued during a busy window — and reconciling the display to Power truth if a write is persistently rejected.
- **300 ms Display-to-Power Link Timeout (Display `v0.7.6b`):** Raises the Display's response timeout from `100 ms` to `300 ms` so routine end-of-shot Power EEPROM saves never cause a false timeout that silently flushes queued setting changes, and prevents stale link reads from blocking subsequent verification.
- **Guarded Thermal Editor Against `80.0 °C` Floor Clamping (Display `v0.7.6b`):** Prevents the Home Coffee/Group thermal editor and Shot Coach quick-tweak from ever clamping a transient uninitialized temperature reading down to the `80.0 °C` minimum and writing `80.0 °C` back to the machine.
- **Verified Power EEPROM Persistence (Power `12.71` — Zero Tier-2 Harvest):** Retries Power-board EEPROM writes on transient I2C NACK and refuses to let Power RAM silently diverge from EEPROM on persistent write failure, ensuring Standby OFF and target temperatures remain consistent across power cycles.

**Included from `v0.7.6` — Reliable Wi-Fi Wake, Heartbeat-Safe Commands & Authoritative Heater Telemetry (Power `12.69`):**
- **Non-Zero Unconditional Wi-Fi Wake (`keyTea cmd 1 val = 3`, Power `12.69` — Zero Tier-2 Harvest):** Wakes the machine cleanly out of Standby (persisting `CFG[0xE6] = 0` to EEPROM), Low Ready, and Coffee Eco in a single command without ever emitting `keyTea/0` (keeping legacy `val = 0` fully compatible).
- **ScaleRunner `keyTea/246` Heartbeat-Safe Remote Commands (Power `12.69`):** Stops periodic ScaleRunner `246` heartbeats from aborting an in-flight multi-step Wi-Fi command (while preserving `cmd 5 val = 246` = `104.6 °C` group temp), eliminating companion-app `"stuck on Waking"` failures.
- **Authoritative Live Heater-State & Standby Telemetry ([Issue #42](https://github.com/heytchap/YOUmod/issues/42), Power `12.69`):** Broadcasts live Steam & Coffee/Group heater-OFF flags (`CFG+0xE4/E5`), authoritative Standby state, and live SSR heater relay state via `keyTea 17000..17127` every `8 s` awake, every `4 s` when any heater is OFF, and every `4 s` in Standby (alongside live Group temp in Standby) so companion apps accurately show `Off` / `Standby` instead of `Heating`.
- **Remote-Stop Latch Expiry Fix (Power `12.69`):** Fixes a latent deadline-expiry check for the Wi-Fi and Display remote-stop latches so expired deadlines always clear reliably.

**Included from `v0.7.5` — Crisp Controlling-vs-Following Charts & Full-Stack Hardening (Power `12.68` + Display `v0.7.5` + ScaleRunner `v1.4.1`):**
- **Refined Controlling-vs-Following Curves & Taller Auto-Fit Home Charts (Display `v0.7.5` + Web Profile Library):** Replaced dashed following lines with crisp **bold bright solid (2 px)** controlling curves over **thin muted solid (1 px)** passive curves across every chart (`Home`, `Overview`, `Library`, `Shot Summary`, `Profile roulette`, and the Web Profile Library) — zero visual clutter, instant readability. Home preview charts now expand to **`52 px`** tall (reclaiming unused vertical space beneath `Ready` / `Low ready`) and dynamically auto-fit to each profile's real simulated duration and Pro Mode target yield (`e.g. 50g` stop).
- **Power `12.68` Safety & Control Hardening:**
  - Blocks EV7 Steam Auto-Purge from ever triggering during Standby wake or boot (`ost` guard + `swp_req` zeroing on Standby entry/wake).
  - Fixes Pulse-percolation (`M_PULSE`) dry-run stall safety timer so stalled pulse shots still trip protection reliably.
  - Hardens TIM2 LED blanking hook on warm reset, rejects `keyTea 246` standby sleep during active brew, and aligns Stepdown headspace physics across all 4 layers.
- **Display `v0.7.5` Bug Fixes & Guest Mode Enforcement:**
  - Fixes **Profile Roulette → `Load`** off-by-one slot bug (now loads the exact displayed profile onto Home) and **Ratio Calculator** high-yield (`> 255 g`) truncation.
  - Enforces **Guest Mode** locks cleanly across Stepdown quick-bar shortcuts, Classic Overview, Library, Home edit/swap gestures, and Shot Summary actions.
  - Hardens EEPROM profile/theme writes, Settings search bounds, and clean `v0.7.5` version telemetry (`keyTea 33705`, `EXPECTED_PWR_REV = 188`).
- **ScaleRunner `v1.4.1` & Web Platform Hardening (ESP32-S3 + Python + Web Tools):**
  - Eliminates ESP32-S3 Visualizer/MQTT stack overflow crashes (dedicated FreeRTOS network task), replaces blocking Wi-Fi Profile OTA with a non-blocking 550 ms state machine, fixes `compileV2()` / Web `compileV2Hex()` binary profile encoding to match Power v2 byte-for-byte across all 47 presets, hardens NimBLE disconnect teardown, enforces strict 10 Hz BBW stepping with mode-switch flow reset and post-stop cup-bump protection, and restricts LAN Hub CORS to explicit trusted origins.
  - Fixes 10× volume-exit scaling and `Eq bloom` / `Spring` decoding in **[YOUmod Share Card (`s.html`)](https://heytchap.github.io/YOUmod/s.html)** and adds manifest SHA-256 cross-checking + async race guards in the **[Web Firmware Builder](https://heytchap.github.io/YOUmod/#builder)**.

**Included from `v0.7.4` — Controlling-vs-Following Graphs, Fun Stuff Hub & Clean Menu Architecture (Display `v0.7.4` + Power `12.67`):**
- **Controlling vs. Following Curve Visualization ([Discussion #46](https://github.com/heytchap/YOUmod/discussions/46)):** Across Profile Previews (`Home`, `Library`, `Overview`, `Editor`, `Profile roulette`), Post-Extraction **Shot Summary**, and the **[Web Profile Library](https://heytchap.github.io/YOUmod/profiles.html)**, the actively **controlling** curve is drawn bright and bold on top while the passive **following** curve recedes behind — automatically swapping roles the instant a pressure or flow limiter clamps.
- **New `Fun stuff` Hub (`Settings → Fun stuff`, Display `v0.7.4`):**
  - **Machine name (Bar Sign):** Type a custom up-to-20-character name (with 1-tap `Dream` / `Espresso` / `Home Cafe` presets, persisted to EEPROM) shown in accent color above your Standby & Screensaver clock.
  - **Profile roulette ("Surprise me"):** Filter by `Any` / `Flow` / `Press` / `Turbo`, spin a random saved profile with a live controlling-vs-following curve preview, and 1-tap **`Load`** straight onto Home.
  - **Ratio calculator:** Dial `Dose (g)` and `Brew ratio (1:1.0–1:18.0)` (plus `1:1.5`, `1:2`, `1:2.5`, `1:15` quick chips) to compute target yield & style (`Ristretto` through `Filter`), with 1-tap **`Apply`** to your active bean & Pro mode.
  - **Barista stats:** Trophy dashboard computed from Shot History showing Logged shots, Great %, Best/current Great streak, Average pull time/yield, and Most-pulled profile.
  - **Blind A/B test** & **Guest mode** grouped neatly inside `Fun stuff` (all **52** settings searchable via Settings Search).
- **Streamlined Settings Architecture (Display `v0.7.4`):** `Fun stuff` placed cleanly above `Power & standby` (grouping daily/user features at top and machine/system below); **Brewing** trimmed to 5 zero-scroll rows (`Pro mode`, `Smart Brew`, `Brew behavior`, `Bean slots`, `Basket`); **Auto-backflush** moved into **Machine & water**; **System & info** is now a pure 5-row list.

**Included from `v0.7.3b` — Full Settings UI Polish, Expanded Roasts, Top-Bar Date & Screensaver Anti-Burn-In:**
- **Zero-Clipping 2-Line Settings & Grouped Controls (Display `v0.7.3b`):** Consistent left-column 2-line wrapping across **Brewing** (`Bean slots`, `Pro mode`, `Smart Brew`, `Basket`, `Blind A/B test`); decluttered **Pro mode** into 6 calm grouped rows (top 3 `[OFF|ON]` toggles + bottom 3 `val >` sheets, replacing the cramped `- OFF +` inline stepper with a dedicated **`Volumetric stop`** `Off | Auto | Manual` sheet); grouped **Machine & water** into top 3 bare config values + bottom 3 `>` sheets/screens; unified `66 px` row spacing across all 6-row Settings screens.
- **Expanded Roasts & Coffee Bag Labels (Display `v0.7.3b`):** **`Bean slots → Edit bean`** now supports **11 roast levels** (`Auto → Nordic → Super Light → Light → City → Med-Light → Medium → Full City → Med-Dark → Dark → French`) mapped accurately onto Shot Coach physics, plus **18 bag labels** adding `Light Roast`, `Med-Light`, `Medium Roast`, `Med-Dark`, `Dark Roast`, `City Roast`, `Full City`, and `Nordic`.
- **Optional Top-Bar & Screensaver Date Display (#44, Display `v0.7.3b`):** **`Settings → Display → Customization → Date display`** cycles `Screensaver` (default) / `Top bar + SS` / `Off` (searchable in Settings Search), showing compact date next to time (e.g. `09:42 · 24 Dec`) while staying clear of the Stepdown bar. Also fixes Poster Text Top Bar clock reading RTC hour/minute.
- **Automatic Screensaver Pixel-Shift (#45, Display `v0.7.3b`):** Subtly shifts the Screensaver & Standby clock, date, and thermal columns every 2 minutes automatically to prevent LCD image persistence while keeping the Standby `300 ms` Hold-to-Wake hitbox rock-solid.

**Included from `v0.7.3` — Settings Search, Custom Standby Clocks, Standby Wake Fix & 25% LED Fix (Power `12.67` + Display `v0.7.3`):**
- **Settings Search (`🔍`, Display `v0.7.3+`):** Tap the magnifying-glass icon in the top-right of **Settings** to search all 48 settings by name or keyword (`led`, `airbag`, `paddle`, `clock`, `date`, `stepdown`, `guest`, etc.) with title-first live filtering, popular quick jumps, and direct navigation to sheets and sub-menus.
- **Customizable Standby & Screensaver Clocks (Display `v0.7.3`):** **`Settings → Display → Customization → Clock style`** adds a live-preview picker with **6 clock styles** (`Inter`, `Inter stacked`, `Barlow`, `Barlow stacked`, `Thin line`, `Compact`) × **3 weights** (`Light`, `Regular`, `Bold`) × **3 sizes** (`Small`, `Medium`, `Large`), rendered with smooth anti-aliased scaling and persisted across power cycles.
- **Zero-Touch Spontaneous Power-On Fix + Standby Hold-to-Wake Guard (Power `12.67` + Display `v0.7.3`):** Smart Standby now persists its sleep state (`CFG[0xE6] = 1`) to EEPROM so a brief AC flicker, brownout, or Power-board reset can never spontaneously boot the machine ON with zero touch input; Display Standby Wake now requires a deliberate `300 ms` stationary hold inside the `Wake machine` pill (with live accent progress bar) and drops raw release-triggered wake, eliminating phantom capacitive/moisture ghost wakes.
- **Deck LED 25% Pulse/Strobe Fix (Power `12.67`):** Raised the TIM2 EEPROM stall-blanking guard from `3 ms` (`2.01 ms` quantized) to `8 ms` so normal `2–5 ms` superloop passes never chop sparse `25%` ON pulses while still blanking well inside any `15–45 ms` blocking EEPROM write.
- **Cleaner Settings Root (Display `v0.7.3`):** Moved **Guest mode** off the Settings root into **`Settings → System & info`** so Settings root is a pure 7-row category list.

**Included from `v0.7.2` — 2-Stage Group Fast-Approach Brake, Zero-Wait Low-Ready Group & Honest Preheat ETA (Power `12.64` + Display `v0.7.2`):**
- **2-Stage Group Fast-Approach → Stock Overshoot Brake (Power `12.64`):** During cold boot or large upward temperature jumps (`≥ 2.0 °C` below target), gently narrows the RAM group proportional band (`CFG+0xBA` `KB 40 → 30`) for `+3.5 °C` longer full 300 W heating and `+25–40%` more mid-ramp power while still freeing `10–65%` of each `2.0 s` window for the 120V `C/S` Steam boiler starting at `~84 °C`. The instant the grouphead crosses `target − 2.0 °C`, it flips immediately back to **100% stock `KB = 40`** (triggering an active derivative brake tap and a full `2.0 °C` stock braking runway — zero cold-start overshoot and zero post-shot overshoot since normal `< 2.0 °C` post-shot dips stay 100% stock `KB = 40`).
- **Zero-Wait Low-Ready Group Hold (Power `12.64`):** Holds the heavy brass grouphead at its `saved` target (`0.0 °C` drop) during Low Ready (Coffee still drops to `85 °C`, Steam to `95 °C`) so waking from Low Ready is instant for the grouphead (`0 s` group wait) with zero overshoot.
- **Honest Group Preheat ETA (Display `v0.7.2`):** Fixed a double-subtraction bug (`eta_g -= el_s`) in the Preheat screen that drove the Group estimate to `"About 5 s"` after ~10 s and left it pinned there for ~1 min while brass finished soaking under stock `KB = 40`. Now uses a realistic `~65 s/°C` braking fallback and live measured climb rate once `≥ 0.2 °C` is gained.

**Included from `v0.7.1` — Grouphead Thermal & 120V Warmup Fix + Auto Steam Wand Purge Fix (Power `12.63` + Display `v0.7.1`):**
- **Grouphead Cold-Start & Post-Shot Overshoot Fix + 120V `C/S` Steam Warmup Fix (Power `12.63` — Issues #38 & #39):** Removes `v0.7.0`'s RAM group proportional-band narrowing (`CFG+0xBA` `KB 40 → 20`) completely so stock `KB = 40` stays **100% untouched at all times** — eliminating `> 3 °C` cold-start overshoot, post-shot/purge overshoot, and 120V `Coffee/Steam` steam boiler warmup delay, while keeping the safe Wave 3 Low-Ready improvements (`saved − 0.5 °C` Low-Ready group hold + 110V `DYN_TMR ≥ 5` down to `0.2 °C`).
- **Auto Steam Wand Purge Lever-Release Fix (Power `12.63`):** Fixes a real-hardware race where pushing the steam lever to stop steaming kept `KEYEVT[6]` nonzero for `~150–400 ms` while releasing the lever and cancelled the 5 s countdown 1 ms after arming, and uses steam fault flags rather than the narrow ready-band bit so normal post-steam pressure dips never suppress the purge. Any *fresh* lever touch or key press during the 5 s countdown still cancels immediately.
- **Display `v0.7.1` Pairing & Classic Steam Polish:** Updates `System info` to `YOUmod v0.7.1` / `P3.10 v2 (12.63)` (`keyTea 33701`) and widens the Classic Steam screen `Steam wand purge` tap hitbox to full row height.

**Included from `v0.7.0` — Closed-Loop Flow Paddle, 5 s Steam Auto-Purge, Multi-Bean Slots, Blind A/B, Guest Mode, 1-Screen Settings & ScaleRunner `v1.4.0` LAN Hub (Power `12.62` + Display `v0.7.0` + ScaleRunner `v1.4.0`):**
- **Low-Ready Group Warmup Lag Fix (Power `12.62`):** Holds Group at `saved − 0.5 °C` during Low Ready (instead of `−1.0 °C`), temporarily narrows RAM group proportional band (`KB 40 → 20`, scaling P/I/D proportionally so derivative braking stays 100% intact) while `≥ 0.4 °C` below target, and extends 110 V Dynamic Heat priority down to `0.2 °C` so the group locks in fast on wake.
- **Opt-In Native EV7 Post-Steam Auto-Purge (Power `12.62` + Display `v0.7.0`):** Off by default (`Steam → Steam wand purge`: `Off` / `0.5 s` / `1.0 s` / `1.5 s`). After `≥ 3.0 s` of steaming, waits **`5.0 s`** (time to set down the pitcher, wipe the wand, and clear your hand) before launching a native timed EV7 purge burst; manually touching the steam lever cancels the timer immediately.
- **Standalone Closed-Loop Flow Paddle + Mid-Shot Flow Override (Power `12.62` + Display `v0.7.0`):** Consolidated **`Settings → Machine & water → Paddle`** sheet switches the physical brass paddle between **Pressure** (`6.0–12.0 bar`) and closed-loop **Flow** (`2.0–12.0 ml/s`, `8.5 bar` safety cap, `"Flow paddle"` live readout), plus opt-in **`Flow override`** to steer active flow-mode profile stages mid-shot.
- **Paired Group + Boiler Cold-Tail Surfing (Power `12.62`):** Multi-stage profile temperature changes now mirror the same delta onto the Group heater (`CFG+0x9C`) during the shot and cleanly restore both targets afterward.
- **Multi-Bean Dial-In Slots + 2-Tap Switcher & Aging Drift (Display `v0.7.0`):** **`Settings → Brewing → Bean slots`** (or 2 taps via **`Profile Overview → ... → Switch bean`**) stores 4 persistent bags (`name`, roast, dose, target yield, days off roast, and per-bag `Great shot` anchor) with automatic two-way sync to Pro mode & Shot Coach.
- **Blind A/B Tasting Roulette & Guest Mode (Display `v0.7.0`):** **`Settings → Brewing → Blind A/B test`** flips a coin between Profiles A & B with name & curve hidden until reveal on Summary (`Pull other >`); **`Settings → Guest mode`** locks profile editing & settings (shows `Guest · XXmm` if Stepdown is also active; hold the top status bar `3 s` on Home or tap `Exit guest` in Settings to unlock).
- **Streamlined 1-Screen Settings Menus (Display `v0.7.0`):** Every Settings menu from root to leaf fits cleanly on 1 screen with zero scrolling — `Settings` root (`8` rows), `Display` (`20 → 8` rows; niche tweaks under `Customization >` dynamically hiding inapplicable rows), `Machine & water` (`8 → 6` rows), `Smart Brew` (`6` rows, unified 3-way `Channeling Airbag`: `Off | Flow cap | Bailout` + `Warm flush`), `Brewing` (`7` rows + `Brew behavior >`), `Pro mode` (`9 → 7` rows w/ `Active bean`), and frameless `Stepdown basket` with `Status bar color` folded right in.
- **ScaleRunner `v1.4.0` LAN Companion Hub + First-Drop Stage-Advance (Power `12.62` + ScaleRunner `v1.4.0`):** 3-tab web dashboard (**ScaleRunner | Profiles OTA | Shot Log & OPV**) pushing custom JSON profiles straight to slots `0..15` over Wi-Fi (no USB stick needed), 12-shot journal with Visualizer JSON export and 1-click AI Shot Coach links, live post-saturation OPV leak slope monitor (`ml/s`), and opt-in **First-Drop Stage-Advance** (`cmd 15`) advancing Stage 1 → Stage 2 on first drops.

**Included from `v0.6.7` — On-Device Shot & Profile QR Sharing, Overview Ghost Overlay, High-Flow Charts & Touch Hardening (Display `v0.6.7`):**
- **Native On-Screen QR Share Cards (Shot Coach & Profiles):**
  - **Shot Summary → `More` → `Share / AI Coach QR`:** Renders a crisp scannable QR code directly on the YOU screen encoding your shot telemetry, burr/roast/taste tags, and extraction curve to **[YOUmod Share Card](https://heytchap.github.io/YOUmod/s.html)** — with JSON export and a **1-tap "Ask AI Shot Coach on GitHub"** button pre-filled with your shot data (no app or Wi-Fi required).
  - **Profile Overview → `...` → `Share QR`:** Scan any custom or built-in profile straight off your machine to view stages, copy a share link, or download its `.json`.
- **Ghost Curve Overlay on Profile Overview & Dynamic High-Flow Charts:** Saved Ghost Curves now draw faintly behind Profile Overview's simulated chart (`Simulated · Ghost`), and Live Shot / Shot Summary automatically expand their Y-axis up to `16` when high-flow compaction fills exceed `12 ml/s`.
- **Touch Anti-Ghosting & Live Shot `STOP` Hardening (Issue #26):** Added `±14 px` spatial-stability checking to touch dwell filtering (`Low (filter)` 150 ms and `Long` 20 ms off-Home) to reject wandering capacitive EMI/droplet spikes, and moved Live Shot `STOP` from raw `G_DOWN` to clean release (`G_TAP`) so stray glitches never abort an active pull.
- **System Info & Connectivity Polish (Issues #16 & #37):** System Info now warns in red (`Stock P3.10` + dynamic expected `Midi.bin` version) when stock Power firmware is still flashed, and Connectivity / System Info show green `Ready (BBW)` / `OK (Ready)` instead of `0.0 g` when ScaleRunner is linked at idle.

**Included from `v0.6.6e` — Hot Water Time, Water Mix Flicker & Fahrenheit Warmup Fixes (Display `v0.6.6e`):**
- **Hot Water Dispensing Time (`Hot water time`, Issue #33):** Restored the stock Hot Water dispensing duration control (`0–35 s` in `1 s` steps, `0 = Continuous`) right below `Water mix` on the Steam & Hot Water screen across `YOUmod`, `Original`, and `Poster` UIs.
- **Water Mix `X % ↔ 100 − X %` Flicker Fix (Issue #36):** Eliminated the brief `X % ↔ 100 − X %` flicker on the Hot Water screen caused by polling stock D2.13's Region-1 RAM buffer mid-chunked sync (before stock flips Power's inverted `100 − v` value back). Display now holds the settled Water Mix value while a Region-1 download is in flight.
- **Fahrenheit Warmup Delta Fix (Issue #34):** Fixed the Warmup screen showing `10×` too-large deltas in `°F` mode (e.g. `-600°F to go` → `-60°F to go`) by rounding tenths-of-°F cleanly to whole degrees.

**Included from `v0.6.6d` — Mid-Shot Total-Weight Exit Fix (Power `12.61` + Display `v0.6.6d`):**
- **Preserve Mid-Shot `Total weight` Exits When `Override profiles` Is ON (Power `12.61`):** Fixes a Power-board bug where enabling **`Settings → Brewing → Pro mode → Override profiles: ON`** suppressed `Total weight` exits across **all** stages of a multi-stage profile (preventing mid-shot stage transitions like Stage 4 → Stage 5 on custom 5-stage profiles). `Override profiles: ON` now suppresses `Total weight` strictly on the **final** stage so Global output still owns the final shot stop while mid-shot `Total weight` transitions execute normally (and scale by $k_M$ in Stepdown Mode).
- **Display `v0.6.6d` Pairing:** Updates `System info`, `EXPECTED_PWR_REV` (`181`), and telemetry version (`33664`) for Power `12.61`.

**Included from `v0.6.6c` — Quick Stepdown Top-Bar Shortcut & Bar Color Picker (Display `v0.6.6c`):**
- **Invisible 58 mm Top-Bar Quick Shortcut to Stepdown Mode:** In `58 mm` mode, the top status bar stays 100% visually clean — zero clutter for 58 mm-only users. Tapping the empty center of the top bar on Home, Profile Overview, or Library opens the Stepdown Setup Sheet directly with **`Cancel` | `Stepdown`** buttons (zero collision with Clock, Energy, Wi-Fi/Tank, Overview `(i)`, Alarms, or long-press layout switching); tapping `Cancel` or `<` restores `58 mm` cleanly without altering 58 mm dose or yield.
- **Selectable Stepdown Bar Color (`Settings → Display → Stepdown bar`):** New color picker right below `Accent` with a live `24 px` preview strip and 6 curated high-contrast bar colors (**`Petrol`** default `#1C4959`, **`Cobalt`**, **`Forest`**, **`Burgundy`**, **`Copper`**, and **`Slate`**), applied across the Home/Overview/Library top bar and the Live Shot diameter badge, and persisted across reboots.

**Included from `v0.6.6b` — Stepdown Shot #1 Loss Prior Tuning (Display `v0.6.6b`; Power `12.60` unchanged):**
- **Tighter Stepdown Headspace Void Prior:** Refined the Stepdown headspace water-loss prior from `+23 ml` @ `41 mm` / `+12 ml` @ `49 mm` to **`+13 ml` @ `41 mm` / `+7 ml` @ `49 mm` / `+5 ml` @ `51 mm`** (`((58 - d) * 3 + 2) / 4`), matching real wet headspace without overshooting Shot #1 volumetric stops.
- **Learned 58 mm Baseline Anchoring for Unlearned Stepdown Shots:** Before your first Stepdown shot learns its own dedicated `bsk_loss` EMA, Display now anchors the Stepdown Shot #1 water-loss prior to your learned 58 mm baseline (subtracting the dose reduction and adding the Stepdown headspace void, e.g. `48 ml @ 18 g → 43 ml @ 9 g 41 mm`), with a clean unanchored fallback when no 58 mm baseline exists yet. Display pushes the effective loss to Power `12.60` and ScaleRunner automatically over link reg `0x4224` (zero Power-board flash required).
- **`Learned` vs `Est loss` Status Indicator:** The Stepdown Setup Sheet summary card now shows **`Learned XXml`** once calibrated on your scale vs **`Est loss XXml`** while using the Shot #1 prior.

**Included from `v0.6.6a` — Stepdown Hotfix (Power `12.60` + Display `v0.6.6a`):**
- **Stepdown Bypass During Pump Calibration & Auto-Backflush (Power `12.60`):** Fixes a `v0.6.6` bug where having Stepdown Mode enabled (especially in `Keep grind`) could shorten Pump Calibration's `3.0 s` step timers below its `2.3 s` sample gate (finishing with `0/5` steps calibrated) or scale Auto-Backflush durations. Stepdown scaling is now unconditionally bypassed during Pump Calibration (`0xFE`) and Auto-Backflush (`0xFD`).
- **Embedded Profile Target Weight (`fweight`) $k_M$ Scaling in Stepdown Mode (Power `12.60` + Display `v0.6.6a`):** Fixes profiles carrying an embedded 58 mm target weight (e.g. `ExDos 36g` or custom profiles with `Target weight` set) staying unscaled at `36 g` when `Override profiles` is OFF. Non-Pulse embedded target weights now automatically scale by $k_M$ (`q_pct * t_pct / 100`, e.g. `36 g → 18 g` on a `41 mm` `0.50×` LM1 single) across Power BBW, ScaleRunner `keyTea` broadcasts (with immediate `4 s` target burst on Stepdown edits), Home tiles, Profile Overview, Live Shot, and Shot Coach — while keeping raw 58 mm profiles untouched when editing.

**Included from `v0.6.6` — Stepdown & 41 mm LM1 Single Basket Mode (Power `12.59` + Display `v0.6.6` + ScaleRunner `v1.3.17`):**
- **Dual-Mode On-the-Fly Physics Transposer (Power `12.59`):** Switch seamlessly between standard `58 mm` baskets, **`41 mm` LM1 singles** (`6.0–25.0 g` dose, `12–120 g` yield), and `45–57 mm` stepdown baskets (`49 mm`, `51 mm`, `53 mm`, `54 mm`, etc.) without duplicating or editing any of your 47 presets or custom profiles. Choose **`Hold time`** *(Mode B — default, re-grind: scales extraction flow by $k_M = \text{dose}_{\text{sd}} / \text{dose}_{58}$ to preserve 58 mm shot duration)* or **`Keep grind`** *(Mode A — zero dial change: scales extraction flow by $k_A / k_L = k_A^2 / k_M$ and extraction stage times & linear ramps by $k_L^2$ so you can pull a `7.5 g` LM1 single on your exact 58 mm double grind)*, with Pure Area ($D^2 / 3364$) fallback when dose is `Off`. Stage 0 fill stays `1.0×` unscaled for tall LM1 upper chambers (`+23 ml` void), Stage 1+ flow targets/limiters/flow exits scale by `q_pct`, Stage 1+ volume & weight exits scale automatically by $k_M$, and `M_PULSE` pour-over profiles are 100% exempt.
- **Stepdown Setup Sheet, Deep Petrol Top Status Bar & 1-Tap Quick Shortcut (Display `v0.6.6`):** Toggle **`Hold time`** vs **`Keep grind`** and configure diameter (`41–57 mm`), Stepdown dose (`6.0–25.0 g`), and Stepdown yield (`12–120 g`) with live `Q` & `T` factor readout and a 1-tap **`Match 58mm ratio`** helper under **`Settings → Brewing → Basket` / `Stepdown setup`**. Whenever Stepdown Mode is active, a full-width **Deep Petrol (`#1C4959`)** top status bar reading **`Stepdown mode`** (`stepdown mode` in Poster UI) spans Home, Overview, and Library — tapping the center label opens the Stepdown Setup Sheet directly and returns straight back to your screen on **`Done`** or **`Use 58mm`**. Live Shot displays a matching petrol diameter badge (e.g. `41mm` / `49mm`) in the top-right header.
- **Live Scaled Simulator, Isolated Water Loss & Normalized Shot Coach (Display `v0.6.6` + ScaleRunner `v1.3.17`):** Profile Overview curves and stage targets reflect active `q_pct`, `t_pct`, and $k_M$ live; Stepdown learned water loss is stored independently from your 58 mm per-profile EMA on both Display and **ScaleRunner `v1.3.17`** (`41–57 mm` TDM decoding, preventing 58 mm calibration drift or false OPV alerts when swapping baskets); and Shot Coach, Auto-Dial-In, and Puck Airbag normalize puck resistance ($R_{\text{eq}} = R \cdot q_{\text{pct}} / 100$) and flow thresholds per shot across Mode A and Mode B.

**Included from `v0.6.5c` (Power `12.58` + Display `v0.6.5c`):**
- **Puck Airbag v1 / v2 Acute-Fracture Tuning (Power `12.58`):** Eliminates false `Airbag v1/v2` triggers during smooth, healthy unimodal puck erosion (e.g., soluble medium roasts on high-uniformity flat burrs climbing smoothly from `~1.1 → 3.2 ml/s` over `8–12 s` at `9.0 → 7.6 bar`). Replaced the slow sliding baseline with an acute short-window fracture detector comparing live flow & puck resistance against the `1.2 s` baseline centered `1.7 s` earlier — smooth unimodal erosion (`+0.20..+0.42 ml/s/s`) **never** false-triggers, while genuine acute channeling fissures (`ΔQ >= +1.1 ml/s` AND `R < 58%` over `1.7 s` at steady/declining `P >= 4.5 bar`) still trigger Airbag v1/v2 rescue cleanly within `~0.5–0.8 s`.
- **Display `v0.6.5c` Pairing:** Updates `System info` and `EXPECTED_PWR_REV` for Power `12.58` (all `v0.6.5b` Live Shot Intervention Toasters & Shot Notifications Setting included).

**Included from `v0.6.5b` (Display `v0.6.5b`):**
- **Live Shot Extraction Intervention Toasters (Display `v0.6.5b`):** Surfaces every live Smart Brew and manual intervention directly on Live Shot as a crisp floating toaster (with countdown hairline, tap-to-dismiss, and spotless chart restore) plus a persistent semantic top-left status badge and `2 px` top accent line for the rest of the shot:
  - **Airbag v2:** **`Airbag v2 · Resealing`** (`Channel caught · 2s zero-P pause`) + soft `50 ms` chirp so a silent pump pause is immediately recognizable, auto-upgrading to **`Airbag v2 · Flow locked`** (`Re-ramped <=6b · finishing shot`) once pressure resumes.
  - **Airbag v1:** **`Puck airbag active`** (`Channel caught · flow capped`) + soft `40 ms` chirp.
  - **Auto-Dial-In:** **`Auto-dial-in · XX%`** (`Loose puck · softening peak`, live peak scale `%`).
  - **Equilibrium Bloom**, **Headspace Latch** (scale-free mode), and **Manual Paddle Override**.
- **`Settings → Display → Shot notifications` (Display `v0.6.5b`):** Persisted 1-tap toggle choosing **`Bottom`** *(default — floats cleanly above `Stop shot` leaving the 5–10 bar pressure curve unobstructed)* or **`Top`** *(notification-style drop-down below the stage progress bar)*.

**Included from `v0.6.5` (Display `v0.6.5`):**
- **Smart Cross-Shot Taste Memory & 7-Tag Taste Sheet (Display `v0.6.5`):**
  - **Auto Bean-Aging Anchor:** Shot Coach now scans Shot History for your most recent **`Great`** or **`Bright`** shot on the same profile (zero manual Ghost Curve setup required) and automatically flags grind drift / bean aging (`BEANS AGING (VS GREAT)` / `SLOWER THAN GREAT`).
  - **Multi-Shot Dial-In Memory:** Detects consecutive **`Sour <-> Bitter`** overshoots (*"Split your last change halfway back"*), escalates **`3rd Sour/Bitter in a row`** streaks, and flags recurring puck breakdown (**`Repeat channeling`**) on a dedicated Trend strip right on `Coach`.
  - **Compact 1-Row Taste Bar + Full 7-Tag Sheet (`YOUmod`, `Poster`, `Original`):** Replaces the 2-row 5-chip grid with 1-tap **`Great`** + **`Rate taste >`**, opening a crisp non-scrolling 7-tag sheet ordered by color (`Great`, `Bright`, `Sour`, `Thin`, `Sour + Dry`, `Bitter`, `Dry`) — distinguishing desirable sweet fruit acidity (**`Bright`**) from unpleasant under-extracted **`Sour`** and channeling (**`Sour + Dry`**), 100% backwards-compatible with existing Shot History with color-coded History tags.
- **Preheat Stuck & Live ETA Countdown Fix (Display `v0.6.5`):** Fixed the 100 ms signature-poll clock clobbering `t_draw` (which froze 500 ms Preheat ETA and 150 ms Cool/Warm Flush countdowns when temps paused), synced active `wait_temp` to live boiler target so a power-on fallback never strands Preheat above target, closed the power-on `Start in low ready` eco-wake race with auto-re-wake, and capped slow-soak Group ETA by remaining degrees so small 1–2 °C gaps never pin `About 5 min`.
- **Full-Width Standby `Wake machine` Button (Display `v0.6.5`):** Replaced the small `64×64` `ON` circle (`80×86 px` tap-only box) on Standby with a bold full-width **`232×64` `Wake machine`** button backed by the entire bottom third (`272×128 px`, accepting tap, hold, or release) while keeping the clock area safe from accidental wipes.

**Included from `v0.6.4m` (Display `v0.6.4m`):**
- **Accurate Profile Preview Simulator — Puck Absorption & Per-Stage Weight (Display `v0.6.4m`):** Fixed the on-device physics simulator counting simulated cup weight from `t = 0 s` with `0 ml` of headspace/puck wetting, which caused single-shot & bloom profiles (e.g. `18 g` Single Bloom) to cut off prematurely inside Stage 1 (`~11 s`). Now models realistic headspace + puck absorption before first drops (`24 ml` for single/small targets `≤ 24 g`, `32 ml` for doubles, `30 ml` for filter/pour-over) and separates per-stage **Weight** from cumulative **Total weight** exit checks across Overview, Home sparklines, Library, and Live Shot previews.

**Included from `v0.6.4l` (Display `v0.6.4l`):**
- **Poster UI Hot Water & Water Mix Controls (Display `v0.6.4l`):** Fixed the bottom-left `hot water · XX.X°C` indicator on the Poster UI Steam screen so tapping **`hot water · XX.X°C >`** opens a dedicated Poster **`hot water`** screen with full `-/+` steppers and drag sliders for **Hot water temp** (`50–95 °C` gradient slider) and **Water mix** (`0–100%`), returning cleanly to Poster Steam via `<` or the bottom-right check disc.

**Included from `v0.6.4k` (Display `v0.6.4k`):**
- **3-Mode Extraction Parameters Placement — `Bottom` (default) / `Top` / `Exposed` (Display `v0.6.4k`):** Upgraded **`Settings → Display → Extraction params`** to 3 persisted layout modes across `YOUmod`, `Poster`, and `Original` UIs:
  - **`Bottom` *(default)*:** Chart → `4.6+` stages → unified **`Extraction parameters`** footer at the bottom.
  - **`Top`:** Chart → unified **`Extraction parameters`** row right below the curve (globals-first top-down reading order) → `4.6+` stages flowing cleanly to the bottom.
  - **`Exposed`:** Chart → pinned 2-column **`BREW TEMP | TARGET WEIGHT`** strip above Stage 1 → stages → **`Extraction parameters`** footer.
  - Tapping **`Extraction parameters`** opens the unified non-scrolling sheet with **Brew temp** and **Target weight** right at the top, followed by `Stop volume`, `Max time`, and `Max pressure` inline sliders.

**Included from `v0.6.4i` (Display `v0.6.4i`):**
- **Home Carousel Card Redesign & Footer `Cancel preview` (Display `v0.6.4i`):** Replaced dead space and micro-print inside Carousel cards with a balanced 3-column instrument spec grid (**Yield / Max Vol** · **`10b` / `pressure`** · **`94.4°C` / `global|profile`**), added a subtle `3 px` leading-edge bar on the peeking next card to telegraph horizontal swiping, and moved **`Cancel preview`** into the bottom footer (replacing `Purge | Manual` while previewing) so the card stays full `114 px` height with zero compaction and the page indicator dots stay visible.

**Included from `v0.6.4h` (Display `v0.6.4h`):**
- **Profile Overview Pinned `Brew temp` & `Target weight` Bar (Display `v0.6.4h`):** Placed **`BREW TEMP`** and **`TARGET WEIGHT`** side-by-side in a pinned 2-column strip directly below the simulation chart and **above Stage 1** — always visible without scrolling, even on 12-stage profiles (across `YOUmod`, `Poster`, and `Original` UI styles). Tapping `Target weight` opens a dedicated 1-tap stepper (`0.5 g` steps up to `99 g` for espresso, `5 g` steps up to `350 g` for filter/pour-over; shows `Global` when falling back to Global BBW or `Off`), while safety caps (`Stop volume · Max time · Max pressure`) move into a clean **`Shot limits`** footer and give the scrollable stage list `+28 px` more vertical room.

**Included from `v0.6.4g` (Display `v0.6.4g`):**
- **Boot & Warmup `"Heating"` vs `"Recovering"` Fix (Display `v0.6.4g`):** Fixed Display showing `"Recovering"` instead of `"Heating"` right after booting/updating on a warm machine before reaching Ready (or when more than `3.0 °C` below target). Cold boot, warm update reboot, Standby wake, Low Ready wake, and large upward setpoint jumps now always show **`Heating`**, reserving **`Recovering`** strictly for post-Ready / post-shot dips within `3.0 °C` of target.

**Included from `v0.6.4f` + ScaleRunner `v1.3.14` (Display `v0.6.4f` + Power `12.57`):**
- **Dimmed LED 100% Brightness Flash Fix (Power `12.57`):** Eliminated random full-brightness LED bar flashes at dimmed levels (e.g. `50%` / `75%`) when stopping steam or saving settings on the touchscreen by tightening stall blanking to `3 ms`, latching pending OFF states immediately when stalled mid-shift, and hardening the pre-init dimmed LED gate.
- **Accurate Group Warmup ETA & Live Countdown (Display `v0.6.4f`):** Aligned the Warmup prompt Group threshold cleanly to `-1.0 °C` (matching Home Ready detection) and separated Coffee vs Group warmup ETA modeling — when the E61 brass grouphead is the bottleneck, Warmup now shows a realistic `~35 s/°C` estimate with a live second-by-second countdown and adapts to measured Group climb speed once Group rises `≥ 0.3 °C`.
- **Varia AKU BLE Scale Support — 11 Protocols Total (ScaleRunner `v1.3.14`, ESP32-S3 + Python):** Added native **Varia AKU** (Mini / Micro / Pro / Plus) weight decoding and Auto-Tare at brew start across both ESP32-S3 ScaleRunner and `youmod_scalerunner.py`.

**Included from `v0.6.4e` (Display `v0.6.4e` + Power `12.56`):**
- **Decent Blooming Preset Polish (Power `12.56` + Display `v0.6.4e`):** Tightened Stage 1 (`Fill`) safety timeout from `25 s` → **`15 s`** so an overly coarse grind cannot dump 100 ml before entering bloom, updated the on-device `(i)` About blurb to lead with **`Requires ultra-fine grind`** (`~8–9 bar` post-bloom peak), and synced all 47 presets (including `True Pour-Over`) into the compressed About table.
- **Shot Coach Blooming & Early-Fill Accuracy (Display `v0.6.4e`):**
  - Excludes pump-off bloom pauses and plumbed line-pressure soak shelves (`≤ 0.1 ml/s` below `4.5 bar`) from the active extraction window so 30 s blooms no longer distort `Avg flow` or inflate `Resistance`.
  - Adds **early-fill blowout detection**: when `≥ 50%` of total shot water pours during a `≥ 10 s` pressure-exit Fill stage, Shot Coach flags **`Grind finer`** (`"Fill used X% of water (Y s)"`) instead of a false green `Well balanced`.

**Included from `v0.6.4d` (Display `v0.6.4d` + Power `12.55`):**
- **Live Heater-Aware `"Recovering"` Status & Group `-1.0 °C` Ready Band (Power `12.55` + Display `v0.6.4d`):**
  - Power now streams live heater-relay activity (with a `3 s` smoothing latch across the `2 s` PID window) to the Display, and Group's ready floor now matches Coffee at **`-1.0 °C`** so minor post-shot group dips stay green **`Ready`**.
  - Home, thermal detail, and screensaver now distinguish yellow **`Recovering`** (post-shot near target, PID coasting, or 110V yielded to Steam) from active **`Heating`** (cold boot, Low Ready wake, or large upward setpoint jumps).
- **Cold-Boot Standby Backlight Flicker Fix (Display `v0.6.4d`):** Eliminated a hardware backlight flicker that could appear on first power-on from the rear main switch into Standby by preventing stock backlight resets from fighting YOUmod while Standby or Giant Clock screensaver is active.
- **Silky 60 fps Rotating-Drum Warmup Zoom & Glide (Display `v0.6.4d`):** Replaced the slow temperature-coupled zoom with a crisp **`420 ms`** VSync-locked cubic zoom transition (`≥ 84.0 °C` in / `≤ 81.5 °C` out hysteresis), sub-pixel anti-aliased ticks and target post, continuous coarse→precision tick/label alpha cross-fade (zero snap-pop), and smooth VSync-paced temperature scrolling.

**Included from `v0.6.4c` + ScaleRunner `v1.3.13` (Display `v0.6.4c` + Power `12.54`):**
- **Unified Global Output vs Profile Output Weight Precedence (Power `12.54` + Display `v0.6.4c`):**
  - Profile target weight now resolves cleanly whether set in **`Shot parameters → Output weight`** OR as a **final-stage `Total weight` (or single-stage `Weight`) exit**, matching across Power, Home, Live Shot, Shot Coach/Summary, and ScaleRunner target sync.
  - Exact precedence enforced end-to-end: `Global output = OFF` (or `Pro mode = OFF`) → **Profile wins** regardless of `Override profiles`; `Global = ON` + `Override = OFF` → **Profile wins** (Global fallback); `Global = ON` + `Override = ON` → **Global wins** and suppresses `Total weight` exits across all stages.
  - Added a live explanatory subtitle under `Settings → Brewing → Pro mode → Override profiles` (`Global overrides profile` / `Profile wins over global` / `Profile wins · global off`) and fixed Home tiles to ignore stored Global output when `Pro mode` is OFF.
- **Pour-Over / Filter BBW Target Sync up to `350 g` (Power `12.54` + ScaleRunner `v1.3.13`):** Lifted the `120 g` target-reporting cap so Pour-Over / Filter profiles up to `350 g` sync live to ScaleRunner (keeping `0.1 g` precision up to `150 g` and `1 g` steps from `151–350 g`).
- **Coexistence-Hardened Auto-Tare at Brew Start (ScaleRunner `v1.3.13`, ESP32-S3 + Python):** Gives NimBLE a `60 ms` radio-quiet head start on ESP32-S3's shared 2.4 GHz antenna before blasting shot-start `/api/doses` + `keyTea/246` Wi-Fi bursts (eliminating the Global-OFF auto-tare collision race), measures pre-drip retry timing post-HTTP with up to `2×` pre-drip retries (`450 ms` & `900 ms` before first drops) plus an immediate `20 ms` BLE write retry, and raises ScaleRunner manual Target Override to `350 g`.

**Included from `v0.6.4b` + ScaleRunner `v1.3.12` (Display `v0.6.4b` + Power `12.53`):**
- **Opt-In `Original` Boxed-Card UI Style (Display `v0.6.4b`):** Third UI style in `Settings → Display → Theme & UI → UI style` (**`YOUmod`** / **`Poster`** / **`Original`**). Selecting **`Original`** restores the classic `v0.4`/`v0.5` boxed-card aesthetic across Home (3 bordered boiler cards, bordered Hero curve card, 2×2 bordered Saved Profiles mini-curve tiles, bordered `Purge | Manual` footer), Live Shot, Library, Profile Overview, and Stage Editor, plus original `v0.4.0` controls (**Tap Hero → Brew**, **Hold Hero → Edit**, **Tap Saved tile → Load & Brew**, **Hold tile → Swap slot**), while keeping every `v0.6.4` feature (True Pour-Over Pulse mode, 47 presets, Pour-Over Shot Coach, Braun Drum Warmup Dial, Deep Standby). Incompatible Home layout rows lock cleanly (`Locked by Original UI`) and restore intact if you switch back.
- **ScaleRunner `v1.3.12` — Auto-Tare at Brew Start Fix (ESP32-S3 + Python `youmod_scalerunner.py`):** Cuts shot-start auto-tare latency from `3–4 s` down to `< 0.5 s` via `500 ms` idle polling while Auto-Tare + scale are live, fixes dropped BLE tare writes on mutex contention or `WRITE`-only characteristics (automatic `WRITE_NR` / `WRITE` fallback), adds a 1× pre-drip retry at `450 ms` before first drops, fixes Decent Scale repeat tares (incrementing counter `1..255` + heartbeat `0x01` + live XOR), brings full Auto-Tare parity to `youmod_scalerunner.py`, and adds `tare_attempts` / `tare_ok` / `tare_fail` counters to `/status.json` and `/api/diagnostics`.

**Included from `v0.6.4` (Display `v0.6.4` + Power `12.53`):**
- **True Pour-Over Zero-Pressure Pulse-Percolation Mode (Power `12.53` + Display `v0.6.4`):**
  - Native **`Pulse`** stage mode in the Stage Editor (`Pressure | Flow | Power | Pulse`): set Pour flow (`ml/s`), `Pour (ON)` duration, `Pause (OFF)` drawdown (`0.5 s` steps up to `60 s`), and ultra-gentle max pressure ceiling (default `0.3 bar`).
  - Gentle laminar spinup eliminates coffee-bed jetting; Tank mode keeps silent gravity drawdown (zero back-suction), while Plumbed mode cleanly closes the inlet valve during bloom soak and every drawdown pause.
  - Low-pressure filter profiles (`<= 3.0 bar`) extend smoothly up to **`300 s` (5:00)** (espresso stays locked at `180 s`), with **`400 ml`** stop-volume and **`350 g`** BBW output headroom.
  - Upgraded Preset #46 **`Filter Pour-Over`** to native Pulse mode and added Preset #47 **`4:6 Sweet Filter`** (Kasuya 40%/60% stepped percolation) — **47 built-in presets** total, with full-resolution non-aliased pulse previews in Profile Overview and live `Pulse pour` / `Drawdown` indicators on Live Shot.
- **Dedicated Pour-Over Shot Coach & 1-Tap Taste Coaching (Display `v0.6.4`):** Automatically recognizes Pulse and low-pressure filter brews, bypassing espresso-only channeling and resistance rules to deliver filter-specific grades (`Well balanced / POUR-OVER DIALED`, `Bed stalled`, `Ran fast`, `Short / aborted`) and dedicated 1-Tap Taste coaching (`Sour`, `Thin`, `Bitter`, `Dry`, `Great`).
- **Braun Rotating-Drum Temperature Dial on Brew Warmup & Readiness (Display `v0.6.4`):** Smooth pixel-gliding rotating drum dial with a fixed Signal Red center hairline, auto-range zoom (`10°` coarse cold ramp → `1°` precision espresso drum), live target post with off-stage directional chevron, and crisp green `Ready` lock band across °C/°F and all themes (`Carbon`, `Graphite`, `Warm Stone`).
- **Opt-In Stock Deep Standby (Power `12.53` + Display `v0.6.4`):** New **`Deep standby`** toggle in `Settings → Energy saving → Standby` (default **OFF** so tap-to-wake, Wi-Fi wake, and Time Slots keep working identically out of the box). When enabled, the final standby stage enters native stock Deep Standby (screen off, heaters off, pulsing red LED; wake via steam/water tap or brew paddle).

**Included from `v0.6.3c` (Display `v0.6.3c` + Power `12.52`):**
- **Auto-Backflush 3-Way Valve Vent Fix (Power `12.52`):** Fixed a Power-board issue where 1-Tap Auto-Backflush kept the group 3-way solenoid energized during each 5 s pause stage instead of venting to the drip tray. Each pause cycle now cleanly releases pressure and detergent into the drip tray while the pump stops; normal brewing is untouched.
- **Poster UI v2 Polish Pass (Display `v0.6.3c`):**
  - Replaced jagged polyline numerals across Poster Home, Coffee/Group/Steam Thermal, Live Shot, and Summary with smooth 4-bit anti-aliased **Inter Light** numerals, anti-aliased the Play disc triangle, centered tick dial labels, and tucked Steam's `bar` unit cleanly under the decimal.
  - Unlocked **`Home bar: Icons / Text`** under Poster (`Settings → Display → Home bar`) with either crisp 4-icon navigation or full on-screen `brew · profiles · history · settings` text (zero offscreen `settings` rolloff).
  - Fixed horizontal Hero profile swipes so stepping between Quick Slots `1–4` on Poster Home never accidentally opens Profile Overview/Editor on finger lift.
- **Shot Coach Burr × Roast × Shot-Type Consistency Pass (Display `v0.6.3c`):** Dynamic burr/roast/style tight & loose puck thresholds, textbook Conical + Dark ristretto support (`~0.9 ml/s @ 8.5 bar`), roast-aware untargeted over-yield alerts (`1:2.3` Dark up to `1:3.8` Super-Light), and Style × Burr × Roast Taste Coach hardening across Soup/Filter/Turbo and Unimodal + Light roasts.

**Included from `v0.6.3b` (Display `v0.6.3b`):**
- **Unified Saved Profiles Drag-to-Reorder Fix:** Removed the invisible mid-screen Flow-vs-Pressure wall that prevented cloned, Library-added, Summary-saved, or pressure-slot profiles from being dragged upward past the predefined profiles. Any profile (predefined, cloned, custom, or hidden while shown) can now be dragged smoothly all the way to the top or bottom of `Saved`, clamping cleanly past the bottom footer rows.
- **Shot Coach Round-2 5-Fix Accuracy Pass:**
  - *Blooming profiles (`Decent Blooming`, `Easy Blooming`, `Pre-Comp Bloom`):* measures late channeling and choke across the active extraction window rather than the 0-bar bloom pause.
  - *Fast Brew-by-Weight Turbo & Soup shots:* clean BBW stops no longer false-trigger `Short / aborted shot` (with the Turbo/Soup minimum lowered to `8.0 s`).
  - *Bitter high-ratio taste advice:* recommends `Shorten brew ratio (-5g)` across Light, Medium, and Dark roasts before pressure/grind suggestions.
  - *Mid-shot paddle takeover awareness:* skips profile-target pressure/stage warnings when you intentionally override a profile with the paddle mid-shot.
  - *Per-shot History snapshot:* newly recorded shots snapshot your active burr, roast, dose, and target yield with full backwards compatibility for existing saved shot history.

**Included from `v0.6.3` (Display `v0.6.3`):**
- **Opt-In `Poster` UI Style (`Settings → Display → Theme & UI → UI style: YOUmod / Poster`):** Default stays `YOUmod` (existing layout untouched). Switch anytime to `Poster` for a Braun / Zune typographic instrument experience across Home (Profile Name hero with next-slot swipe peek, `1 2 3 4` quick-slot bar, smooth anti-aliased thin-vector Brew Temp & calibrated tick ruler, and smooth Play disc), unified Coffee / Group / Steam Braun tick dials, Live Shot, and Summary. Contradictory `YOUmod`-only Display options remain visible in place but lock cleanly while `Poster` is active, unlocking with your prior preferences intact if you switch back.
- **Shot Coach 5-Fix Accuracy Pass:** Fixes false `Channeling sign` verdicts on healthy flat-plateau unimodal shots (requiring genuine late acceleration or breaking past the flow ceiling); keeps 6-bar declining espresso profiles with `3.0–3.5 ml/s` safety caps (`Mizen98 Decent`, `Pre-Comp Bloom`, `Gentle & Sweet`, `Modern 6-Bar Lever`) in the standard 6-bar espresso tier with channeling detection active; adds a flow floor on acute spike detection so normal tight-puck Ramp release doesn't false-alarm; ignores brief single-sample Ramp pressure crests for `Pressure high`; and hardens `High water loss` / OPV-weep alerts against `18 g → 22 g` basket swaps and low-pressure Filter/Soup brews.
- **Unified Backflush & Hero Storage + Flash Headroom Expansion:** Unified backup storage so your shots-since-backflush counter, persisted Hero profile, and UI style coexist cleanly across reboots and upgrades without overwriting each other, plus >400 KB of reclaimed stock display flash (with Boot Guard SAFE mode preserved) for future upgrades.

**Included from `v0.6.2h`, `v0.6.2g`, `v0.6.2f`, `v0.6.2e`, `v0.6.2d`, `v0.6.2c`, `v0.6.2b` & `v0.6.2` — Hardware Backlight Fix, Hero Persistence, Thermal Gauges, Shot Coach, Profile Slide, Paddle Bloom, Smart Standby, ExDos Flow Limiter, Subdued Layout, Smooth AA Graphics, Flicker Fix & Safety:**
- **Hardware Backlight Wake/Brightness Fix & Persistent Hero Profile (`v0.6.2h`):** Direct physical LED backlight control fixes displays staying dimmed after Standby wake or dimming while scrolling with Screensaver Off; last-loaded Hero profile persists across Standby, reboots, and power cycles, and hidden profiles no longer resurrect.
- **Proportional Thermal Gauges, Shot Coach Choked/Under-Yield Fix & Start-in-Low-Ready Hardening (`v0.6.2g`):** Fixed-scale physical thermal gauges (`80.0–100.0 °C` Coffee/Group, `0.0–2.0 bar` Steam) with flush white target markers; fixed false-green Shot Coach verdicts on choked low/medium-pressure and timed under-yield shots (e.g. `Mizen98 Decent`); hardened `Start in low ready` against warm-reboot steam PID ripple and startup wipes.
- **Profile Slide Tile Naming, Live Paddle Bloom Set Pressure & Touch Safety (`v0.6.2f`):** Fixed classic/stock tile naming on `Profile slide` pages 2+ so every tile matches the Hero 100%, collapsed empty `0.0 bar` stock slots out of `Profile slide` / `Carousel` / slot picker, restored live set paddle pressure readout (`X.X bar`) during Paddle bloom, nudged Live Shot `bar · ml/s` clear of `10`, switched `Bloom` / `End bloom` to release-trigger, and added a `350 ms` arming delay on the Group page boiler-off confirm.
- **Smart Standby + `Start in low ready` Fix & Progression Hardening (`v0.6.2e` / Power `12.51`):** `Start in low ready = ON` + `Standby timer = ON` now counts down cleanly `Low ready → Coffee eco (steam off) → Full standby (all off)`; Power `12.51` prevents routine link re-syncs from resetting idle timers and clears standby state on warm reset; self-diagnosing `Standby` screen with amber cap banners & live next-stage countdowns; Screensaver `Coffee eco` amber label.
- **Proactive Flow Limiter, Tuned ExDos Preinfusion & Adaptive Extraction Window (`v0.6.2d` / Power `12.50`):** Neutral tick-0 min-select flow limiter on pressure stages eliminates post-bloom ramp surges (plus Airbag v2 rescued-stage exit protection), tuned built-in `ExDos` preinfusion (`5.0 ml/s / > 4.0 bar / 12 s`), and adaptive `>= 1.0 bar` extraction window for coarse/turbo shots.
- **`Profile slide`, Proportional Heating Bars & Standby Polish (`v0.6.2c`):** Third Home picker mode (`4 Quick slots` / `Profile slide` / `Carousel`) sliding all 4 quick tiles together across pages of 4 profiles; proportional yellow heating bars on Home; fixed `Purge duration` sheet; `50%` Standby dim + atomic frame wake brightness.
- **Tear-Free Library Category Drag, Stage Gestures & Expandable Metrics Card (`v0.6.2b`):** Smooth VBLANK category-strip dragging, swipe-right-to-back and swipe-up-to-Home inside Stage Editor, and a tappable 2-line `Readjust: edit burr & roast` card on `Metrics` that re-scores Shot Coach inline.
- **Live Shot Hardware Flicker Eliminated:** Restored direct dual-buffer dirty-rect painting during live brewing for smooth, tear-free pressure and flow curves with zero screen flickering, plus an enlarged `Bloom` button for easier mid-shot taps.
- **Coherent Braun / Rams Design System & Subpixel Anti-Aliasing:**
  - New **`Subdued`** home layout (replaces Pro Calm) with a rounded `Brew` button and calm, consistent headers across every screen.
  - Subpixel anti-aliased Play discs and 2 px state rings (solid green when Ready; smooth amber/red/grey rings when Heating, Too hot, or Boiler off), Standard Wide outlines, Standby `ON` disc, and a true circular subpixel anti-aliased Screensaver vector clock with flush tangent seams.
  - **Cooled Matte Stone** light theme with unified high-contrast semantic pigments and `Ink` accent.
  - Tight `Purge | Manual` home footer reclaiming space for a larger, optically balanced Hero title and taller Standard Wide rows.
  - Rebuilt **Preheat / Too hot / Ready** screens with split header (profile name left, state right), restored 46 px temperature readouts, bold full-width thermal bars, zero-box slide toggles, unified negative-space secondary & red destructive buttons, and upgraded Home Carousel with clean peek strip & neutral `Cancel preview`.
- **Zero-Scroll Shot Coach & Clean Profiles:** Hero verdict, 3-line wrapped Action Card, diagnosis bullets, and taste chips fit above the fold (extraction window and coach tuning live in scrollable `Metrics`); `Saved` collapses empty stock slots and adds a clean `+ New profile` row.
- **Safety, Confirmation & Navigation Hardening:** Unified confirmation dialogs before turning off Coffee/Steam boilers (including Energy saving), resetting profiles/factory defaults, deleting stages, or discarding unsaved edits; Home `Manual` requires press-and-hold (tap shows an above-footer toast, Paddle Recorder moved to `Settings → Machine & water → Paddle settings`); drag-only Steam sliders; Play long-press no longer brews; bottom-bezel swipe-up-to-Home guard across all screens; fixed `Summary → More` exit, `Home picker` stability, Settings labels, `Energy saving` fit, and unconditional `USB update` trigger.

YOUmod firmware updates are distributed as closed-source binary delta patches (`.ympatch`, **All Rights Reserved — personal, non-commercial use only**; zero Sanremo bytes hosted).

1. Open the **[YOUmod Web Firmware Builder](https://heytchap.github.io/YOUmod/#builder)** in your browser.
2. Download the official Sanremo **D2.13 / P3.10** firmware ZIP directly from Sanremo (linked on the builder page — keep a copy as your stock rollback).
3. Drop the official ZIP onto the builder page. Everything patches **100% locally in your browser** and verifies SHA-256 hashes for both boards:
   - **Display `image.bin`** (`YOUmod v0.7.6f`, `1,599,696 B`): `b04cefbd6c8d85aeb0e459bb392b94dd3d72878bbe0555585f94c41a405e6e3d`
   - **Power `Midi.bin`** (`P3.10 v2 12.73`, `98,304 B`): `18b6cc6be6f65917f9d2defc4b0e3dc97a0c0f989f2d7b9090f8816679430c1e`
4. Copy **BOTH** `Midi.bin` and `image.bin` to the root of a **FAT32** USB drive (MBR, ≤ 32 GB) and flash via **Settings → USB update** (or full power-off → insert USB → power-on).

> [!TIP]
> **New to YOUmod? Read [Introduction to YOUmod — Complete User Guide](USER_GUIDE.md)**
> Plain-English walkthrough of your first 5 minutes after flashing, touch gestures, brewing flows, Shot Coach, the 47-preset library, building your own 12-stage profiles, Pro Mode, Smart Brew, ScaleRunner BBW, complete Settings directory, and troubleshooting.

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
