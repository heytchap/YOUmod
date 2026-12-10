# Introduction to YOUmod — Complete User Guide

Welcome to **YOUmod** — custom Display and Power firmware for the **Sanremo YOU** espresso machine.

Whether you just flashed YOUmod five minutes ago or you're ready to build your first multi-stage espresso profile, this guide explains everything in plain English: where to find every setting, what each option actually does, how to pull great shots, how to use the 45-preset library, and how to make your own profiles.

> **Current Firmware:** Display **`YOUmod v0.5.11`** (`D2.13 smooth2`) + Power **`P3.10 v2 (12.46)`** *(Release `v0.5.12`)* + optional ScaleRunner **`v1.3.10`**

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)

---

## Table of Contents

- [Your First 5 Minutes After Installing](#your-first-5-minutes-after-installing)
- [1. Installing, Updating & Returning to Stock](#1-installing-updating--returning-to-stock)
- [2. Touch Gestures Cheat Sheet](#2-touch-gestures-cheat-sheet)
- [3. Getting Around the Home Screen](#3-getting-around-the-home-screen)
- [4. How to Brew a Shot](#4-how-to-brew-a-shot)
- [5. After the Shot: Shot Summary, Shot Coach & Shot History](#5-after-the-shot-shot-summary-shot-coach--shot-history)
- [6. Using the 45-Preset Library & Managing Profiles](#6-using-the-45-preset-library--managing-profiles)
- [7. How to Make or Edit Your Own Profile](#7-how-to-make-or-edit-your-own-profile)
- [8. Pro Mode, Smart Brew & Brew-by-Weight](#8-pro-mode-smart-brew--brew-by-weight)
- [9. Complete Settings Directory (Where Everything Lives)](#9-complete-settings-directory-where-everything-lives)
- [10. Troubleshooting & FAQ](#10-troubleshooting--faq)

---

## Your First 5 Minutes After Installing

If you just finished flashing YOUmod and want to pull a great shot right away, do these 5 quick things:

1. **Check your versions:** Go to **Settings (`≡`) → Connectivity & system → System info** and confirm `Firmware` shows **YOUmod v0.5.11** and `Power` shows **P3.10 v2 (12.46)**.
2. **Pick your look:** Hold your finger on the **top status bar** on the Home screen to cycle themes (`White → Light Grey → Grey → Dark`), or visit **Settings → Display & experience** to pick an accent color and Home layout.
3. **Set your water source (plumbed-in users):** Go to **Settings → Machine & water → Water source** (`Tank` or `Plumbed`). If you're plumbed in, open **Line pressure** right below it and leave it on **Auto (Sensor)** (or set a manual pressure).
4. **Run Pump Calibration (takes ~18 seconds):** Go to **Settings → Brew & maintenance → Smart Brew → Pump calibration**, lock in a **blind basket** (no coffee), and tap **Start**. When it finishes, make sure **Use calibration** is ON and tap **Done**. This teaches YOUmod your exact pump curve for super-smooth pressure and flow control.
5. **Try a preset:** Tap the **Profiles** icon at the top of Home → **Browse library** → pick a preset (like *Decent Default*, *Londinium*, or *Italian 9-Bar*) → tap **To testing** to put it on your Home screen, then tap it to brew!

---

## 1. Installing, Updating & Returning to Stock

### Building & Flashing via USB
1. **Build your firmware files:** Open the **[YOUmod Web Firmware Builder](https://heytchap.github.io/YOUmod/#builder)** and drop in the official Sanremo `D2.13 / P3.10` firmware ZIP. Patching runs 100% locally in your browser and outputs `Midi.bin` (Power board) and `image.bin` (Display board).
2. **Prepare a USB flash drive:** Format a small USB 2.0 stick (**≤ 32 GB**, **FAT32**, **MBR** partition table) and copy both `Midi.bin` and `image.bin` to the **root folder** of the drive.
3. **Turn the machine OFF** and plug the USB drive into the machine's USB port.
4. **Flash Power (`Midi.bin`) first:**
   - Power on the machine and open **Settings → USB update** (or the stock update menu if coming from factory firmware).
   - Tap **Update**, wait for it to finish, then power-cycle the machine.
   - *(Note: If you are upgrading from `v0.5.11` to `v0.5.12`, Display `v0.5.11` is unchanged — you only need to flash `Midi.bin`. From `v0.5.10b` or older, flash both boards.)*
5. **Flash Display (`image.bin`):**
   - Power ON while holding your finger on the touchscreen (or trigger it from **Settings → USB update**), wait for the progress bar to finish, and let the machine reboot to Home.
6. **Verify:** Open **Settings → Connectivity & system → System info** and check:
   - `Firmware`: **YOUmod v0.5.11**
   - `Display`: **D2.13 smooth2**
   - `Power`: **P3.10 v2 (12.46)**

> **Safety & Stock Rollback:** All factory Sanremo protections (alarms, thermal cutoffs, pressure limits, watchdogs) remain active. If the display ever fails to boot 3 times in a row, the built-in **Boot Guard** automatically falls back to stock **SAFE** mode. To return to factory firmware at any time, simply flash the official Sanremo `P3.10` (`Midi.bin`) and `D2.13` (`image.bin`) files from a FAT32 USB drive.

---

## 2. Touch Gestures Cheat Sheet

YOUmod uses modern touchscreen gestures across the whole interface:

| Gesture | Where | What It Does |
| --- | --- | --- |
| **Swipe from left edge → right** | Any sub-screen | Go back to the previous screen |
| **Hold top status bar** | Home (or any full screen) | Quick-cycle themes (`White → Light Grey → Grey → Dark`) |
| **Tap a Quick Brew tile** | Home | Start brewing that profile immediately |
| **Hold a Quick Brew tile (1–4)** | Home | Swap which profile is assigned to that tile |
| **Hold the Testing card** | Home (`Pro` / `Pro+`) | Open that profile's Overview to inspect or edit it |
| **Hold `Manual` (or Top-Bar Purge)** | Home | Arm the **Paddle Recorder** (`Rec armed` → `Save paddle`) |
| **Swipe a row right** | Profiles / Library / Stages | Reveal **Copy** and **Edit** (full swipe right duplicates immediately) |
| **Swipe a row left** | Profiles / Library / Stages | Reveal **Delete** (or **Hide** / **Unhide**) |
| **Long-press & drag a row** | Profiles / Stages | Enter wiggle mode to reorder profiles or stages |
| **Long-press a shot row** | Shot History | **Pin / unpin** that shot as your active **Ghost Curve** |
| **Drag across any chart** | Shot Summary / Overview / Preset Preview | Scrub exact time (`s`), pressure (`bar`), and flow (`ml/s`) |
| **Tap the `Coach:` card** | Shot Summary | Open full **Shot Feedback** modal with 3 reasons + `TRY NEXT` tip |

---

## 3. Getting Around the Home Screen

### Top Status Bar
- **Wi-Fi icon (top-left):** Green = connected, Amber = enabled but disconnected, Dim with red slash = Wi-Fi off. **Tap** this corner to jump straight to **Wi-Fi & Scale** settings.
- **Scale icon (next to Wi-Fi):** Green = Bluetooth scale connected via ScaleRunner/bridge, Dim = disconnected.
- **Clock & Date:** Shows current time and date in your preferred format.
- **Tip:** Hold anywhere on this top strip to cycle themes!

### Top Icon Row
- **Power / Eco:** Opens **Power & standby** controls (Low Ready, Eco, Standby, Turn Off).
- **Profiles:** Opens your 28 personal profile slots and the 45-Preset Library.
- **History:** Opens your last 93 recorded shots.
- **Purge (droplet, optional):** Appears here if you enable `Top bar` under **Settings → Display & experience → Purge button** (giving you larger brew tiles below). Tap for a 3-second purge; hold to start Manual brew.
- **Settings (`≡`):** Opens the main Settings hub. Turns **red with a number badge** if any machine alarm is active.

### Boiler Status Tiles (`COFFEE >`, `GROUP >`, `STEAM >`)
Each tile displays the live temperature or steam pressure, a heat bar, and a status dot (Green = ready at target, Amber = heating or Eco, or `OFF`/`ECO`). **Tap any tile** to adjust it directly:
- **`COFFEE >`**: Set coffee boiler temperature (`80.0–100.0 °C` / °F) and toggle **Coffee & group** heaters ON/OFF.
- **`GROUP >`**: Set grouphead heater temperature (`80.0–110.0 °C` / °F).
- **`STEAM >`**: Opens **Steam & water** — set target steam pressure (`0.5–2.0 bar`), toggle **Steam boiler** and **Steam wand purge**, and adjust **HOT WATER TEMP** (`50–95 °C`) and **WATER MIX** (`0–100 %`).

### Choosing Your Home Layout
Change your Home layout anytime in **Settings → Display & experience → Layout**:
- **`Pro`** *(default)*: Features a large **TESTING PROFILE** hero card with a simulated pressure/flow chart on top, plus a 2×2 grid of 4 numbered **SAVED PROFILES** (`1–4`) below. Great if you like keeping 4 daily drivers pinned while testing new presets on top.
- **`Pro+`**: Same as `Pro`, except all 4 Saved Profile tiles *also* display their own live simulated pressure/flow mini-charts.
- **`Standard Wide`**: No Testing hero card — just 4 full-width stacked profile cards with name, target info, and mini-charts.
- **`Standard Compact`**: No Testing hero card — a clean 2×2 grid of 4 large profile cards with big mini-charts.

### Bottom Bar (`Purge` & `Manual`)
- **`Purge`:** Tap for a 3.0-second group flush (tap again to stop early).
- **`Manual`:** Tap to start a classic manual shot. **Hold** to arm the **Paddle Recorder** (`Rec armed`): pull a shot using the physical paddle, then tap **`Save paddle`** to save your exact paddle curve into a personal profile slot!

---

## 4. How to Brew a Shot

### Four Ways to Brew
1. **From a Saved Profile (Tiles 1–4):** Tap any tile on Home. *(To change which profile is on a tile, hold the tile and pick a new one.)*
2. **From the Testing Card or Library:** Tap the **TESTING PROFILE** card on Home, or tap **Try now → Confirm** inside any Preset Preview.
3. **Manual Mode:** Tap **Manual** at the bottom of Home to run a manual shot, then tap **STOP SHOT** when finished.
4. **Physical Paddle:** Move the paddle at any time to brew manually with full live pressure and flow curves on screen. While brewing with the paddle, an on-screen **`BLOOM`** button lets you pause the pump cleanly for a zero-flow bloom (`END BLOOM` resumes).

### Profile Preheat, Cooling & 1-Tap Cool Flush
If you turn on **Profile temperature** (**Settings → Brew & maintenance → Profile temperature**), each profile can have its own target brew temperature. When you start a profile whose target differs from your current coffee boiler temperature by more than `0.5 °C`, a smart helper modal pops up:
- **Heating up (`PREHEATING BOILER`):** Shows live `current → target °C` and an estimated countdown (`Est. ~XX s - prep puck now`).
- **Cooling down (`COOLING BREW BOILER`):** Passive cooling is slow, so YOUmod gives you a 1-tap **`Cool Flush (remove PF)`** button. Remove your portafilter and tap it — the machine flushes water through the group and **automatically stops** right as it reaches target temperature (or after 8.0 s max). Cool Flush does *not* log a fake shot in Shot History or increment your backflush counter.
- **Ready (`BREW TEMP READY!`):** The border turns **green**, the machine plays a gentle **chirp**, and the button switches to **`Start Brew`**.
  - **Safety note:** YOUmod **never auto-starts brewing** on its own — you won't accidentally bake a locked-in puck or spray water into an empty group. Prep your puck while it heats, wait for the green chirp, lock in your portafilter, and tap **`Start Brew`** (or tap **`Brew now`** at any time to skip waiting).

### Reading the Live Shot Screen
As soon as a shot begins, the **Live Shot** screen takes over:
- **Top bar:** Shows **`BREWING`** (or **`PADDLE`**) on the left and the profile name on the right.
- **Timer & Stage:** Large shot timer (`XX.X s`) on the left; current stage number, seconds in stage, and stage name on the right (or `PADDLE TGT` / `BLOOM Ns` during paddle shots).
- **3 Live Metric Cards:**
  1. **Pressure (`bar`)** — live pump pressure.
  2. **Flow (`ml/s`)** — live flow rate (works on profiles, Manual, Paddle, and Classic shots).
  3. **Output / Water:**
     - With a Bluetooth scale connected: shows live **`g out`** (cup weight) + water in (`XX ml`) and a progress bar toward your target yield.
     - Without a scale: shows **`ml in`** (water metered into the group), plus a green **`BBW XXg`** badge (when volumetric Brew-by-Weight is active) or a muted **`tgt XXg`** target reminder.
- **Live Chart:** Plots live **Pressure**, **Flow**, your profile's dotted **Target**, vertical stage markers, and your pinned **Ghost Curve** underneath. The time axis automatically stretches (`60 s → 120 s → 240 s`) for long shots.
  - *Tip:* Prefer floating `bar` / `ml` tags right on the tips of the curves? Switch **Settings → Display & experience → Live chart labels** from **Card** to **Line tags**.
- **Stopping:** Tap the red **`STOP SHOT`** button at any time (or let the profile/scale stop automatically). The final chart stays on screen for 6 seconds before opening Shot Summary (tap anywhere to jump straight to Summary).

---

## 5. After the Shot: Shot Summary, Shot Coach & Shot History

### Shot Summary
Every shot longer than 5 seconds opens **Shot Summary**, showing:
- **Interactive Chart:** Drag your finger left and right across the chart to scrub the exact `time`, `bar`, and `ml/s` at any moment of the pull.
- **3×2 KPI Grid:** `Output` (actual `g` from scale, or estimated `~g`), `Water in` (`ml`), `Peak pressure`, average `Flow rate`, `Puck resistance` (`peak bar ÷ avg ml/s`), and `Brew ratio` (`1:X.X` when dose is set).
- **Stage Breakdown:** Lists each stage, how long it ran, and *why* it exited (`time`, `pressure`, `flow`, `volume`, `weight`, etc.).

### On-Device Shot Coach
At the top of Shot Summary, the **`Coach:`** card automatically grades your shot. **Tap the Coach card** to open the full **SHOT FEEDBACK** modal with 3 specific telemetry observations and a **`TRY NEXT`** dial-in tip.

| Verdict | Color | What It Means |
| --- | --- | --- |
| **Well balanced** | Green | Smooth extraction with balanced puck resistance and/or hit target yield. |
| **Grind finer** | Amber | Flow ran fast, puck resistance was low, or shot over-yielded — tighten your grind. |
| **Grind coarser** | Red | Flow was slow, puck choked, resistance was very high, or shot hit max time. |
| **Channeling sign** | Amber | Sudden mid-shot flow jump or late puck breakdown while pressure stayed flat/fell. |
| **Ramp overshoot** | Amber | Pressure overshot target alongside a fast flow surge during the ramp (`TRY NEXT` tailors advice for plumbed vs. tank machines). |
| **Pressure high** | Amber | Peak pressure ran high with calm flow — `TRY NEXT` points you to **Line pressure** / inline regulator (if plumbed) or **Pump calibration** (if tank). |
| **High mains line** | Amber | Plumbed mains pressure tripped Preinfusion's pressure exit early *and* peak pressure overshot — recommends a **2.0–2.5 bar** inline PRV regulator, raising the Preinfusion exit, and enabling **Line pressure: Auto**. |
| **Set line pressure** | Amber | Plumbed mains pressure was detected on an overshooting shot while **Line pressure** is still `Off` or too low — recommends enabling **Line pressure: Auto** in **Settings → Machine & water**. |
| **Short preinfusion** | Amber | High mains pressure tripped Preinfusion early (skipping low-pressure soak) — recommends a **2.0–2.5 bar** inline PRV or raising/time-basing the Preinfusion exit. |
| **Slow puck fill** | Amber | Preinfusion took ≥ 18 s with very little pressure buildup. |
| **Under target yield** | Amber | Shot stopped below 80% of your target weight (early stop or low stop volume). |
| **Airbag rescued** | Amber | Smart Brew's **Puck airbag** caught channeling mid-shot and capped flow to save the cup. |
| **Auto-Dial-In active** | Amber | Smart Brew's **Auto-dial-in** detected a loose puck and trimmed pressure to prevent gushing. |

### `Shot options` (`More` button)
Tap **More** at the bottom-left of Shot Summary for quick post-shot actions:
- **Adjust profile:** Jump straight to the profile's Overview to tweak stages, pressure, flow, or temp.
- **Save profile copy:** Duplicate the profile into a new personal slot.
- **Save as Ghost curve / Clear Ghost curve:** Pin this shot's curves as a visual reference overlay for future shots on this profile.
- **Sync stop volume** *(if a scale was used)*: Locks the exact water-in `ml` from this shot as the profile's volumetric stop so you can repeat it accurately without a scale.
- **Log actual yield (g)** *(if no scale was used)*: Enter what your cup actually weighed (`5–150 g`) so YOUmod learns your coffee's water retention for smarter future estimates!
- **Delete shot:** Remove the shot from history.

### Shot History & Ghost Curves
Tap the **History** icon on Home (or **History** on Shot Summary) to browse your last **93 shots**:
- **Tap** any shot to reopen its full Shot Summary and scrub its chart.
- **Long-press** any profile shot to **pin / unpin** it as your active **Ghost Curve** (marked with an accent dot). Next time you pull that profile, your Ghost Curve appears softly behind the live curves so you can see at a glance if today's grind is running faster or slower than your god shot!

---

## 6. Using the 45-Preset Library & Managing Profiles

### Your 28 Personal Profile Slots
Tap the **Profiles** icon on Home to see your 28 personal slots (20 Flow + 8 Pressure), organized into 3 tabs:
- **`Flow`:** Flow-profiled and multi-stage v2 profiles.
- **`Pressure`:** Classic pressure profiles.
- **`Custom`:** Profiles you created from scratch or edited yourself.

**Managing rows:**
- **Tap** a profile to open its **Overview** (with interactive simulated chart and stage list).
- **Swipe right** to **Copy** or **Edit**.
- **Swipe left** to **Delete** (or **Hide** / **Unhide**).
- **Long-press & drag** to reorder your list.

### Exploring the 45-Preset Library
Tap **`Browse library`** at the bottom of Profiles to open **45 curated espresso profiles** built right into the machine across 5 swipeable categories:
1. **`Meticulous`** *(11 presets)* — Modern flow- and pressure-profiled recipes like *Substance*, *Low Contact*, *Damian's LRv3*, *Weis 1:3 Light*, and *Gentle Decline*.
2. **`Decent`** *(14 presets)* — Classics from the Decent community: *Decent Default*, *Decent Blooming*, *Rao Allonge*, *Gentle & Sweet*, *D-Flow*, *Adaptive 6-Bar*, *Extractamundo!*, and more.
3. **`Antigravity`** *(4 presets)* — YOUmod originals tuned for the Sanremo YOU: *Mizen98 Decent*, *Degassed Rescue*, *Pre-Comp Bloom*, and *Flow Concentrate*.
4. **`Lever`** *(10 presets)* — Spring- and direct-lever declining-pressure styles: *Londinium*, *Londinium-R*, *Cremina Lever*, *Slayer at Home*, *E61 Classic*, *Modern 6-Bar Lever*.
5. **`Turbo`** *(6 presets)* — Fast, low-pressure, high-extraction shots: *Turbo 6-Bar*, *Turbo Bloom*, *Filter 2.1*, *Italian 9-Bar*, *Turbo 4-Bar Soup*.

**Inside Preset Preview:**
- Drag across the chart to preview the simulated Pressure + Flow curves before pulling a shot.
- Tap **`(i)`** to read tasting notes, style tags, and shot parameters.
- Tap any stage in the list to see a plain-English explanation of what that stage does.
- Tap **`To testing`** to send it to your Home screen's `TESTING PROFILE` card.
- Tap **`Try now`** (then **`Confirm`** within 3 seconds) to brew it immediately!
- Tap **`...`** to **`Add to profiles`**, **`Save to slot`** (choose any of your 28 slots), or **`Edit stages`**.

> **Want even more profiles?** Browse and preview all 45 built-in presets plus community-submitted recipes online in the **[Interactive Web Profile Library](https://heytchap.github.io/YOUmod/profiles.html)** — or submit your own!

---

## 7. How to Make or Edit Your Own Profile

You don't need an engineering degree to build a custom profile. Think of a profile as a short playlist of **up to 12 stages** (most great espresso profiles only use **2 to 4 stages**).

### How to Start
- **From scratch:** Open **Profiles** → tap **`+`** in the top-right → choose **Flow profile** or **Pressure profile**.
- **By tweaking an existing one (recommended for beginners!):** Swipe right on any profile or Library preset → tap **Copy**, open it, and tweak from there.

### Profile Overview Controls
Before diving into individual stages, **Profile Overview** lets you adjust the whole profile at once:
- **Physics Preview Chart:** Updates live as you edit — drag across it to see how your changes affect pressure and flow.
- **Quick Pills:** Toggle **Profile Temperature** (`XX.X°C ON/OFF`) and per-profile **Fast fill** (`ON/OFF`).
- **`SHOT PARAMETERS` (`Adjust >`):** Set the safety & stop limits for the whole shot:
  - **`STOP VOLUME`** (`Off` or `5–300 ml`): Stops the shot when total water pumped reaches this volume.
  - **`MAX TIME`** (`Off` or `5–180 s`): Hard time safety cutoff.
  - **`MAX PRESSURE`** (`2.0–12.0 bar`): Overall pressure ceiling for the profile.
  - **`OUTPUT WEIGHT`** (`Off` or `1–120 g`): Target cup yield in grams (used for Brew-by-Weight and volumetric yield tracking).
- **`...` Menu:** Try now, Add to testing, Duplicate, Rename (up to 19 characters), Reset to stock (on edited built-ins), or Delete/Hide.

### Inside the Stage Editor (Plain-English Guide)
Tap any stage on Profile Overview (or tap **`+ New stage`** inside `Edit stages`) to configure it:

1. **Control Mode — What is the pump targeting?**
   - **`PRESSURE` (`bar`):** Holds or ramps to a target pressure (e.g., `9.0 bar` for classic espresso or `6.0 bar` for a gentler shot). Flow adjusts naturally based on your grind.
   - **`FLOW` (`ml/s`):** Pushes a steady flow of water (e.g., `2.0 ml/s`). Pressure adjusts naturally — great for gentle preinfusion, Slayer-style shots, and preventing channeling.
   - **`POWER` (`%`):** Runs the pump at a fixed duty percentage (useful for zero-pump blooms at `0%` or specialized recipes).
2. **Target (`-` / `+` or tap number for slider):**
   - Tap `-`/`+` for fine `0.1` adjustments; **hold** `-`/`+` for `1.0` jumps.
3. **Transition (`Shape` & `Ramp time`):**
   - **`step`:** Jumps immediately to the target.
   - **`linear`** + **`Ramp time` (`0.5–60.0 s`):** Smoothly glides from the previous stage's value to this stage's target (for example, a smooth 15-second decline from `9.0 bar` down to `6.0 bar` like a spring lever!).
4. **Safety Limiter:**
   - On a **Pressure** stage, you can add **`Max flow`** (`0.5–15.0 ml/s`) so a loose puck can't gush.
   - On a **Flow** or **Power** stage, you can add **`Max pressure`** (`0.5–12.0 bar`) so a fine grind can't over-pressurize.
5. **Stage Temperature *(Stage 2+ only)*:**
   - Leave `off` to keep your base brew temperature, or set a live target (`80.0–100.0 °C` in `0.5 °C` steps) for declining-temperature shots. YOUmod automatically restores your base temperature when the shot finishes.
6. **Exit Triggers (`EXIT WHEN ANY IS TRUE` — up to 3 per stage):**
   - Tells YOUmod *when to move to the next stage* (whichever trigger hits first wins!):
     - **`Time`** (`1–120 s`) — e.g., bloom for 15 seconds.
     - **`Stage volume`** / **`Total volume`** (`ml`) — e.g., exit preinfusion once 25 ml of water enters the puck.
     - **`Pressure above`** / **`Pressure below`** (`bar`) — e.g., end preinfusion as soon as puck pressure reaches `2.0 bar`, or end bloom if pressure drops below `1.0 bar`.
     - **`Flow above`** / **`Flow below`** (`ml/s`) — e.g., advance when flow settles.
     - **`Stage weight`** / **`Total weight`** (`g`, requires connected scale) — e.g., start declining pressure once `15 g` is in the cup, or end the shot at `36 g`.
   - *Tip:* Your **final stage** doesn't need an exit trigger if you want it to run until your `STOP VOLUME` or `OUTPUT WEIGHT` finishes the shot!

### Worked Example: Build Your First 3-Stage Blooming Profile in 2 Minutes
Want to try building a forgiving, syrupy modern espresso profile?
1. **Profiles → `+` → Flow profile**, and name it `My Bloom`.
2. **Stage 1 (Preinfusion):** Mode = **`FLOW`**, Target = `3.0 ml/s`, Max pressure = `3.0 bar`. Add 2 exits: **`Pressure above 2.0 bar`** AND **`Time 10 s`** (whichever comes first).
3. **Stage 2 (Bloom):** Tap `+ New stage`. Mode = **`FLOW`**, Target = `0.0 ml/s` (pump rests while puck saturates). Add 1 exit: **`Time 15 s`**.
4. **Stage 3 (Extraction):** Tap `+ New stage`. Mode = **`PRESSURE`**, Target = `6.0 bar`, Shape = **`linear`**, Ramp time = `20.0 s` (declines gently if you start at 9 bar, or set Target `8.0 bar` with `step` for steady pressure). Leave exits empty so it runs to your shot stop!
5. Tap **Save**, then set **`SHOT PARAMETERS`** to `OUTPUT WEIGHT: 36 g`, `STOP VOLUME: 75 ml`, `MAX TIME: 60 s`. Pull a shot and check Shot Coach!

---

## 8. Pro Mode, Smart Brew & Brew-by-Weight

### Pro Mode (Dose, Brew Ratio & Scale-Free Volumetric Yield)
Turn on **Pro mode** in **Settings → Brew & maintenance → Pro mode** to unlock coffee-nerds' favorite daily tools:
- **Global dose (`10.0–25.0 g`):** Enter your coffee dose (e.g., `18.0 g`) to see live brew ratios (`1:2.0`) on Live Shot, Shot Summary, and Shot History.
- **Global output (`15–120 g`):** Set your target cup yield (e.g., `36 g`). Also syncs automatically to ScaleRunner!
- **Volumetric (`Off` / `Auto` / `30–250 ml`):** Don't have a scale under your cup? Leave this on **`Auto`** (`A XXml`) and YOUmod automatically calculates how much water to pump to hit your `Global output` by adding your **Water offset** (the water absorbed by the coffee puck and headspace).
- **Water offset (`Multiplier` or `Manual ml`):**
  - **Multiplier** *(default `2.0x`)*: Estimates water absorbed as `dose × multiplier + 8 ml` (e.g., `18 g × 2.0 + 8 = 44 ml`).
  - **Manual ml** (`15–120 ml`): Set an exact fixed retention offset.
  - *Tip:* After pulling a shot without a scale, tap **More → Log actual yield (g)** on Shot Summary and YOUmod will learn your beans' exact retention automatically!
- **Override profiles:** Forces your Global dose/output/volumetric settings across every profile.
- **Per-profile learn:** Learns water retention separately for each profile instead of one global value.

### Smart Brew (`Settings → Brew & maintenance → Smart Brew`)
Five intelligent helpers built right into the brew engine — turn on the ones you want:
1. **Pump calibration (`Setup` → `C=X.X`):** Runs a safe ~18-second 5-step sweep (`2, 4, 6, 8, 10 bar`) against a **blind basket** (no coffee) to measure your exact pump response and hydraulic compliance (`C`). Automatically aborts if water flows past `25 ml` (in case you forgot the blind basket). Once `CALIBRATION COMPLETE!` appears, leave **Use calibration** ON and tap **Done**. **Recommended for everyone!**
2. **Auto-dial-in:** Measures your puck resistance (`R = Pressure ÷ Flow`) right after preinfusion. If your grind was a bit too coarse (`Loose`, `< 1.4`), it automatically trims target pressure (`70–95%`) to rescue the shot from gushing. Nominal (`1.4–3.5`) and Tight (`> 3.5`) pucks stay at `100%`.
3. **Puck airbag:** Watches for sudden mid-shot channeling spikes and clamps flow smoothly to rescue the extraction.
4. **Equilibrium bloom:** Automatically ends a bloom stage as soon as puck pressure flattens out (so you don't have to guess bloom duration).
5. **Headspace latch:** Compensates for headspace fill volume variations between different baskets and doses.

### Brew-by-Weight (Bluetooth Scales & ScaleRunner)
YOUmod supports **zero-hardware-mod Brew-by-Weight** — your shot automatically stops right at your target weight in grams (`±0.5 g`)!

- **10 Supported BLE Scale Families:** Acaia (Lunar Classic/2021, Pearl, Pyxis, Cinco), Bookoo (Themis/Mini/Ultra), Felicita (Arc/Parallel/Incline), Decent Scale, Timemore Black Mirror, DiFluid Microbalance, Eureka Precisa / CFS-9002, Skale 2, and Hiroia Jimmy.
- **How to connect a scale:**
  - **Option A — Standalone ScaleRunner (Seeed Studio XIAO ESP32-S3):** Plug a ~$10 XIAO ESP32-S3 (with its included U.FL antenna attached) into your YOU's USB-A port for 5V power, flash it in 1 click from Chrome/Edge at **[heytchap.github.io/YOUmod/scalerunner.html](https://heytchap.github.io/YOUmod/scalerunner.html)**, join `YOUmod-OTA-Setup` (`http://192.168.4.1`) to enter your Wi-Fi and YOU IP, then manage scales anytime at `http://youmod-ota.local/`.
  - **Option B — Mac / Windows / Linux / Raspberry Pi / Meticulous:** Run `youmod_scalerunner.py` (downloadable from the ScaleRunner page) with Python 3 + `bleak`.
  - **Option C — Companion Apps:** Works with **Beanconqueror** and the upcoming native **YOUmodApp** (iOS).
- **Smart protections built in:**
  - **Auto-Sync & Auto-Tare:** Automatically reads your profile's target weight (or `Pro Mode → Global output`) and tares on brew start.
  - **Self-Tuning Drip Lead:** Automatically learns how many grams drip into the cup after the valve closes so every shot lands right on target.
  - **Virtual-Scale Continuity & Safe Fallback:** Even if your scale drops Bluetooth mid-shot, ScaleRunner smoothly bridges brief dropouts using live machine telemetry, and YOUmod's volumetric limit guarantees your cup will never overflow.

---

## 9. Complete Settings Directory (Where Everything Lives)

Tap **`≡` (Settings)** on the Home screen to find everything organized into 7 clear sections:

### 1. Brew & maintenance
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Smart Brew** | Sub-menu (5 features) | Pump calibration, Auto-dial-in, Puck airbag, Equilibrium bloom, Headspace latch. |
| **Pro mode** | `ON` / `OFF` | Unlocks Global dose, Global output, Volumetric stop, Water offset, Override profiles, Per-profile learn. |
| **Profile temperature** | `ON` / `OFF` | Lets profiles set their own brew temperature (triggers Preheat / Cool Flush helper). |
| **Fast fill** | `ON` *(default)* / `OFF` | Quick initial headspace fill boost at the start of a shot. |
| **Auto-backflush** | 5-cycle wizard | Shows shots since last clean (highlights at 50+). Insert blind basket and tap **Start** for 5 automated `10 s @ 9 bar / 5 s pause` cycles. |
| **Partial / Total counters** | Read-only lists | View trip and lifetime shot/water counters. |

### 2. Display & experience
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Theme** | `White`, `Light Grey`, `Grey`, `Dark` *(default)* | Overall color scheme (also quick-cycled by holding the top bar). |
| **Accent** | `Copper`, `Cobalt`, `Deep teal`, `Graphite`, `Burgundy`, `Olive` | Highlight color for buttons, charts, and active indicators. |
| **Layout** | `Pro`, `Pro+`, `Standard Wide`, `Standard Compact` | Home screen tile arrangement. |
| **Purge button** | `Bottom` *(default)* / `Top bar` | Moves Purge to the top icon row to make Home profile tiles taller. |
| **Tile text** | `Small`, `Medium` *(default)*, `Large` | Font size on Home Quick Brew tiles. |
| **Live chart labels** | `Card` *(default)* / `Line tags` | Show pressure/flow color swatches in metric cards or floating badges on curve tips. |
| **Naming style** | `Profiles` *(default)* / `Recipes` | Renames "Profiles" to "Recipes" across the entire UI. |
| **Deck LEDs** | `Off`, `Low (25%)`, `Medium (50%)`, `High (100%)` | Grouphead / deck lighting brightness. |
| **Brightness** | `100%`, `75%`, `50%`, `30%` | Touchscreen backlight brightness. |
| **Screensaver** | `Off` or `1–60 min` *(default `5 min`)* | Idle time before showing the large clock + boiler status screensaver. |
| **Touch duration** | `Short (40 ms)`, `Long (120 ms)`, `Low (ghost filter)` | Touch responsiveness; use **Low (ghost filter)** if steam or moisture causes phantom taps. |

### 3. Power & standby
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Time slots** | Master ON/OFF + **Slots 1–6** | Schedule daily/weekly windows with Start/End time, Days (`Mo–Su`), and mode (`Full on`, `Low ready`, or `Standby off`). |
| **Standby** | Timer `10–90 min` (5 min steps) + **Smart standby** ON/OFF | With **Smart standby ON** *(default)*, steps down gently over 3 stages: **`1×`** Low Ready (`85 °C` brew / `95 °C` steam) → **`2×`** Coffee Eco (steam off) → **`3×`** Full Standby (all off). Tap screen or brew to wake. |
| **Full-on slot** *(inside Standby)* | `Low ready` *(default)*, `Stay hot`, `Full sleep` | Controls what happens when idle inside a scheduled `Full on` Time Slot. |
| **Low ready** | `ON` / `OFF` | Manually drop to eco warm mode (`85 °C` brew / `95 °C` steam) right now. |
| **Coffee / Steam boiler off** | `ON` / `OFF` | Independently turn off either boiler. |
| **Turn off machine** | Action | Put the machine into Standby immediately. |

### 4. Machine & water
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Temp units** | `Celsius` / `Fahrenheit` | Switches all temperatures across the machine. |
| **Water source** | `Tank` / `Plumbed` | Selects internal water tank or direct plumb-in line. |
| **Line pressure** | **`Auto (Sensor)`** or **`Manual`** (`Off` to `6.0 bar` in `0.1 bar` steps) | Tells the brew engine your incoming water-line pressure (for plumbed machines). **`Auto (Sensor)`** reads the live sensor automatically with configurable **`Sensor trim`** (`-0.5` to `+0.2 bar`, default `-0.2 bar`), ignores brief heating spikes, and auto-detects Tank mode (`≤ 0.3 bar`). **`Manual`** offers `0.1 bar` precision plus 1-tap **`Match`** and **`Tank`** buttons. |
| **Paddle max pressure** | `6.0–12.0 bar` *(default `9.0 bar`)* | Maximum pressure when the physical paddle is pushed all the way. |
| **Paddle calibration** | 2-step wizard | Calibrates your paddle's physical `MIN (RIGHT)` and `MAX (LEFT)` endpoints. |
| **Date & time** | Date, Time, `24-hour`/`12-hour`, 6 date formats | Sets the machine clock and date display format. |

### 5. Connectivity & system
- **Wi-Fi & Scale:** Toggle Wi-Fi module, view connection status & IP address, reset Wi-Fi setup, and check live Bluetooth scale status & weight.
- **System info:** Shows Display & Power firmware versions, Wi-Fi status, Scale status, Health (`0 faults`), and live Line pressure.
- **Alarms:** View active machine alarms (or `No active alarms`).

### 6. Technician & 7. USB update
- **Technician:** PIN-protected access to stock Technician / Factory menus (Paddle direction flip, Factory reset, Languages, I/O tests, and service parameters).
- **USB update:** Flash firmware updates from a FAT32 USB drive (`Midi.bin` + `image.bin`).

---

## 10. Troubleshooting & FAQ

- **My plumbed-in machine skips Preinfusion immediately!**
  If your house water line is higher than a profile's Preinfusion exit pressure (for example, `4.6 bar` mains pressure vs. a `4.0 bar` Preinfusion exit on *Decent Default*), Preinfusion finishes instantly. Install an inline pressure regulator set to **2.0–2.5 bar** (best practice for espresso machines), use **Settings → Machine & water → Line pressure → Auto (Sensor)**, or raise the profile's Preinfusion pressure exit threshold.
- **The screen stayed at `XPV43 BOOT PROGRESS: 100%` during a USB update.**
  Power-cycle the machine and re-flash using a small (**≤ 32 GB**) freshly formatted **FAT32 / MBR** USB 2.0 flash drive, then confirm both `YOUmod v0.5.3` and `P3.10 v2 (12.36)` appear in **Settings → Connectivity & system → System info**.
- **The screen registers random taps when steaming or wiping it down.**
  Go to **Settings → Display & experience → Touch duration** and select **`Low (ghost filter)`**.
- **My Bluetooth scale won't connect to ScaleRunner.**
  Bluetooth scales only accept **one active connection at a time**. Close any other phone app (Acaia, Beanconqueror, etc.) that might be connected to your scale, make sure your XIAO ESP32-S3's external U.FL antenna is snapped on, and check **Settings → Connectivity & system → Wi-Fi & Scale**.
- **How do I go back to factory Sanremo firmware?**
  Download the official Sanremo `D2.13 / P3.10` firmware ZIP, copy its stock `Midi.bin` and `image.bin` to a FAT32 USB stick, and flash Power then Display just like a normal update.

---

## Optional: Support YOUmod

YOUmod is a free, independent community project maintained by a one-person team. If this firmware makes your morning espresso better, consider grabbing a coffee on Ko-fi to help fund ongoing development, testing hardware, and the upcoming iOS companion app:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)
