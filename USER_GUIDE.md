# Introduction to YOUmod — Complete User Guide

Welcome to **YOUmod** — custom Display and Power firmware for the **Sanremo YOU** espresso machine.

Whether you just flashed YOUmod five minutes ago or you're ready to build your first multi-stage espresso or pour-over profile, this guide explains everything in plain English: where to find every setting, what each option actually does, how to pull great shots, how to use the 47-preset library, and how to make your own profiles.

> **Release Channels:** Choose your track on the **[Web Firmware Builder](https://heytchap.github.io/YOUmod/#builder)** and **[ScaleRunner Flasher](https://heytchap.github.io/YOUmod/scalerunner.html)**:
>
> | Channel | YOUmod Firmware | ScaleRunner | What It Means |
> | --- | --- | --- | --- |
> | **Stable *(Default)*** | **`v0.7.6f`** (`Display v0.7.6f` + `Power 12.73`) | **`v1.4.1d`** | Recommended for daily brewing — hardware-proven firmware with no experimental changes ([Builder](https://heytchap.github.io/YOUmod/?channel=stable#builder) · [ScaleRunner](https://heytchap.github.io/YOUmod/scalerunner.html?channel=stable)). |
> | **Preview *(RC)*** | **`v0.8.0-rc.2`** (`Display v0.8.0-rc2` + `Power 12.75`) | **`v1.5.0-beta.4b`** | Feature-frozen release candidate for the next Stable — bug fixes and polish only while completing final validation ([Builder](https://heytchap.github.io/YOUmod/?channel=preview#builder) · [ScaleRunner](https://heytchap.github.io/YOUmod/scalerunner.html?channel=preview)). |
> | **Beta *(Early Access)*** | **`v0.9.0-beta.1b`** (`Display v0.9.0-b1b` + `Power 12.75`) | **`v1.5.0-beta.4b`** | Early access for testers — active development (Lossless QR v2, Hub Golden Shot `v1.2`, upcoming `v0.9` telemetry). Expect rapid updates; keep a Stable FAT32 USB rollback stick handy ([Builder](https://heytchap.github.io/YOUmod/?channel=beta#builder) · [ScaleRunner](https://heytchap.github.io/YOUmod/scalerunner.html?channel=beta)). |

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)

---

## Table of Contents

- [Your First 5 Minutes After Installing](#your-first-5-minutes-after-installing)
- [1. Installing, Updating & Returning to Stock](#1-installing-updating--returning-to-stock)
- [2. Touch Gestures Cheat Sheet](#2-touch-gestures-cheat-sheet)
- [3. Getting Around the Home Screen](#3-getting-around-the-home-screen)
- [4. How to Brew a Shot](#4-how-to-brew-a-shot)
- [5. After the Shot: Shot Summary, Shot Coach & Shot History](#5-after-the-shot-shot-summary-shot-coach--shot-history)
- [6. Using the 47-Preset Library & Managing Profiles](#6-using-the-47-preset-library--managing-profiles)
- [7. How to Make or Edit Your Own Profile](#7-how-to-make-or-edit-your-own-profile)
- [8. Pro Mode, Smart Brew & Brew-by-Weight](#8-pro-mode-smart-brew--brew-by-weight)
- [9. Complete Settings Directory (Where Everything Lives)](#9-complete-settings-directory-where-everything-lives)
- [10. Troubleshooting & FAQ](#10-troubleshooting--faq)

---

## Your First 5 Minutes After Installing

If you just finished flashing YOUmod and want to pull a great shot right away, do these 5 quick things:

1. **Check your versions:** Go to **Settings (`≡`) → System & info → System info** and confirm `Firmware` shows **YOUmod v0.7.6f** and `Power` shows **P3.10 v2 (12.73)**.
2. **Pick your look:** Visit **Settings → Display** to choose your **UI style** (`YOUmod` default or opt-in `Poster` typographic instrument UI), theme (`Carbon`, `Graphite`, or `Warm Stone`), accent color (`Ink`, `Copper`, `Cobalt`, `Deep teal`, `Burgundy`, or `Olive`), and (in `YOUmod` style) Home picker (`4 Quick slots`, `Profile slide`, or `Carousel`), Home bar (`Icons` or `Text`), and layout (`Pro`, `Subdued`, or `Standard Wide`). You can also long-press the **Home top status bar or nav bar** to cycle between `4 Quick slots`, `Profile slide`, and `Carousel` anytime.
3. **Set your water supply (plumbed-in users):** Go to **Settings → Machine & water → Water supply** (`Tank` or `Plumbed`). If you're plumbed in, open **Line pressure** right below it and leave it on **Auto (Sensor)** (or set a manual pressure).
4. **Run Pump Calibration (takes ~18 seconds):** Go to **Settings → Brewing → Smart Brew → Pump calibration**, lock in a **blind basket** (no coffee), and tap **Start**. When `Calibrated: C=...` appears, make sure **Use calibration** is ON and tap **Done**. This teaches YOUmod your exact pump curve for super-smooth pressure and flow control.
5. **Try a preset:** Tap **Profiles** at the top of Home → **Library** → pick a preset (like *Decent Default*, *Londinium*, or *Italian 9-Bar*) → tap **Save** (or **Try now → Confirm** to brew immediately), or open `...` → **Load on Home**!

---

## 1. Installing, Updating & Returning to Stock

### Building & Flashing via USB
1. **Build your firmware files:** Open the **[YOUmod Web Firmware Builder](https://heytchap.github.io/YOUmod/#builder)** and drop in the official Sanremo `D2.13 / P3.10` firmware ZIP. Patching runs 100% locally in your browser and outputs `Midi.bin` (Power board) and `image.bin` (Display board).
2. **Prepare a USB flash drive:** Format a small USB 2.0 stick (**≤ 32 GB**, **FAT32**, **MBR** partition table) and copy both `Midi.bin` and `image.bin` to the **root folder** of the drive.
3. **Flash both boards (`Midi.bin` + `image.bin`):**
   - Plug the USB drive into the machine's USB port, open **Settings → USB update**, and tap **Restart** (or power OFF completely at the rear switch, insert the USB drive, and power ON).
   - Wait patiently for **BOTH** boards (Power `Midi.bin` and Display `image.bin`) to finish flashing and return to Home. Do not turn off power while flashing.
4. **Verify:** Open **Settings → System & info → System info** and check:
   - `Firmware`: **YOUmod v0.7.6f**
   - `Display`: **D2.13 smooth2**
   - `Power`: **P3.10 v2 (12.73)**

> **Safety & Stock Rollback:** All factory Sanremo protections (alarms, thermal cutoffs, pressure limits, watchdogs) remain active. If the display ever fails to boot 3 times in a row, the built-in **Boot Guard** automatically falls back to stock **SAFE** mode. To return to factory firmware at any time, simply flash the official Sanremo `P3.10` (`Midi.bin`) and `D2.13` (`image.bin`) files from a FAT32 USB drive.

---

## 2. Touch Gestures Cheat Sheet

YOUmod uses modern touchscreen gestures across the whole interface:

| Gesture | Where | What It Does |
| --- | --- | --- |
| **Swipe from left edge → right** | Any sub-screen | Go back to the previous screen |
| **Swipe up from bottom bezel** | Sub-screens | Return directly to Home |
| **Long-press top status or nav bar** | Home (`Pro` / `Subdued`) | Cycle between **4 Quick slots**, **Profile slide**, and **Swipe Carousel** |
| **Tap Play / Brew button** | Home | Start brewing the loaded profile (opens Preheat / Cooling helper if not at target) |
| **Tap a Quick Slot (1–4)** | Home | Load that profile into the Hero (does not start brewing) |
| **Hold a Quick Slot (1–4)** | Home | Swap which profile is assigned to that slot |
| **Tap or hold the Hero card** | Home (`Pro` / `Subdued`) | Open that profile's Overview to inspect or edit it |
| **Hold `Manual`** | Home | Start a manual shot (tap shows `"Hold Manual to start"`) |
| **Swipe a row right** | Profiles / Library / Stages | Reveal **Copy** and **Edit** |
| **Swipe a row left** | Profiles / Library / Stages | Reveal **Delete** (or **Hide** / **Unhide**) |
| **Long-press & drag a row** | Profiles / Stages | Enter wiggle mode to reorder profiles or stages |
| **Drag across any chart** | Shot Summary / Overview / Preset Preview | Scrub exact time (`s`), pressure (`bar`), and flow (`ml/s`) |
| **Swipe left / right** | Shot Summary | Switch between **Shot**, **Coach**, and **Metrics** |

---

## 3. Getting Around the Home Screen

### Top Status Bar
- **Clock (top-left):** Shows current time in 24-hour or 12-hour format. Tap to jump to **Wi-Fi & Scale** settings.
- **Stepdown Basket Mode banner (center, when active):** When a `41–57 mm` stepdown or LM1 single basket is active, the entire top bar turns **Deep Petrol** (`#1C4959`) and reads **`Stepdown mode`** (`stepdown mode` in Poster UI). **Tap the center label** from Home, Overview, or Library to jump straight into the **Stepdown Setup Sheet** and return cleanly on **Done** or **Use 58mm**.
- **Top bar long-press:** Long-press to cycle between **4 Quick slots**, **Profile slide**, and **Swipe Carousel**.
- **Wi-Fi & Scale icons (top-right):** Green = connected, Amber = enabled/disconnected, Dim = off. Turns into a red **alarm badge** if any machine alarm is active — tap it to open **Alarms**.

### Top Navigation Bar (`Icons` or `Text`)
Switch between **Icons** and **Text** (`Standby | Profiles | History | Settings`) under **Settings → Display → Home bar**:
- **Standby / Power:** Opens **Energy saving** (Standby, Time slots, Low ready, Boiler toggles, Turn off machine).
- **Profiles:** Opens your 28 personal profile slots (**Saved**) and the 47-Preset **Library**.
- **History:** Opens your recent recorded shots (up to 22–25 listed on screen).
- **Purge (optional):** Appears here if you enable `Top bar` under **Settings → Display → Purge button**. Tap to purge; hold to start Manual brew.
- **Settings (`≡`):** Opens the Settings hub (pins any active machine alarm right at the top).

### Boiler Status Tiles (`Coffee`, `Group`, `Steam`)
Each tile displays the live temperature or steam pressure and a color-coded status bar (Green = ready, Amber = heating or Eco, Red = too hot, Grey = off). **Tap any tile** to adjust it directly, or swipe between **Coffee · Group · Steam**:
- **`Coffee`**: Set coffee boiler temperature (`80.0–100.0 °C` / °F) and toggle **Heaters** ON/OFF (with confirmation before turning off).
- **`Group`**: Adjust **Follow coffee** offset (`-5.0` to `+5.0 °C`) or switch to an independent grouphead target (`80.0–110.0 °C`).
- **`Steam`**: Set target steam pressure (`0.5–2.0 bar`), toggle **Steam boiler** (with confirmation before turning off), tap **Steam wand purge** (also in **Settings → Machine & water** and **Settings Search**) to open the 2-slider **Wand purge** sheet (ON/OFF toggle, `2 s – 15 s` delay slider, and `0.5 s – 1.5 s` burst slider), and scroll down for **Hot water temp** (`50–95 °C`) and **Water mix** (`0–100 %`).

### Choosing Your Home Layout & Picker
Change your Home layout anytime in **Settings → Display → Layout** and **Home picker**:
- **`Pro`** *(default)*: Editorial Hero profile name, thermal status on the left, state-coded Play disc on the right, simulated P/F curve, and **4 Quick slots** (`1–4`), **Profile slide** (swipeable 4-tile pages), or the **Swipe Carousel** below.
- **`Subdued`**: Clean, non-poster native typography across the entire UI, with a crisp rounded **`Brew`** button on the right and a calm digital Standby clock.
- **`Standard Wide`**: 4 full-width stacked profile rows with mini-charts and per-row Play discs (only the loaded row's disc is filled; tap a row to load it, tap its disc to brew).

### Bottom Bar (`Purge` & `Manual`)
- **`Purge`:** Tap for a timed group flush (`2–10 s`, default `3 s`, configurable in **Settings → Brewing → Purge duration**). Tap again to stop early.
- **`Manual`:** **Hold** to start a classic manual shot (prevents accidental bumps). To record a paddle shot as a profile, enable **Record next shot** in **Settings → Machine & water → Paddle settings**.

---

## 4. How to Brew a Shot

### Four Ways to Brew
1. **From Home (`Pro` / `Subdued`):** Tap a Quick Slot (or swipe the Carousel) to load a profile into the Hero, then tap the **Play / Brew** button.
2. **From `Standard Wide`:** Tap any row to load it, or tap its **Play** disc directly to brew.
3. **From the Library:** Open any preset and tap **Try now → Confirm** (within 3 seconds).
4. **Manual or Physical Paddle:** **Hold `Manual`** at the bottom of Home, or move the physical paddle at any time. During manual/paddle shots, an on-screen **`Bloom`** button pauses the pump cleanly for a zero-flow bloom (`End bloom` resumes).

### Preheat, Cooling & 1-Tap Cool Flush
When you start a profile while the coffee boiler or grouphead is outside target temperature (including per-profile brew temperatures when **Profile temperature** is enabled), a full-screen helper opens:
- **`Heating for <Profile>`:** Shows live Coffee & Group temperatures vs. target, progress bars, and an estimated countdown (`About XX s`).
- **`Too hot for <Profile>`:** Passive cooling is slow, so YOUmod gives you a 1-tap **`Cool flush`** button. Remove your portafilter and tap it — water flushes through the group and **automatically stops** right at target temperature (or after 8.0 s max). Cool flush never logs a fake shot or increments your backflush counter.
- **`Ready to brew <Profile>`:** The top bar turns **green**, the machine chirps, and **`Start brew`** lights up.
  - **Safety note:** YOUmod **never auto-starts brewing** on its own. You can also tap **`Brew now`** / **`Brew anyway`** at any time (including when the boiler is off for a cold test brew).

### Reading the Live Shot Screen
As soon as a shot begins, the **Live Shot** screen takes over:
- **Top bar:** Shows **`Brewing`** (or **`Paddle`**) on the left and the profile name on the right.
- **Timer & Stage:** Large `46 px` shot timer (`XX.X s`) on the left; current stage number and name on the right.
- **3 Live Telemetry Columns:** **Pressure (`bar`)** in orange, **Flow (`ml/s`)** in blue, and **Weight (`g`)** (with Bluetooth scale) or **Water (`ml`)** in ink.
- **Live Chart:** Plots live Pressure, Flow, dotted Target, stage markers, and pinned Ghost Curve. The time axis automatically stretches (`60 s → 120 s → 240 s`) for long shots.
  - *Tip:* Prefer floating curve-tip tags? Switch **Settings → Display → Live chart labels** from **Card** to **Line tags**.
- **Stopping:** Tap the full-width **`Stop shot`** button at any time (fires on clean release to prevent stray ghost touches).

---

## 5. After the Shot: Shot Summary, Shot Coach & Shot History

### Shot Summary (`Shot · Coach · Metrics`)
Every shot longer than your **Hide short shots** threshold (`5 s` / `10 s` / `15 s`) opens the 3-page **Shot Summary** — swipe left/right or tap the pivot tabs:
1. **`Shot`:** Leads with `46 px` **Time** and **Yield** (with brew ratio `1:X.X` when dose is set), an interactive scrubbable P/F chart, and **Peak**, **Avg flow**, and **Resistance**.
2. **`Coach`:** Zero-scroll on-device Shot Coach with a clear verdict headline, full **`TRY NEXT`** action card, 2 hydraulic diagnosis bullets, a **Smart Taste Memory** trend strip (auto bean-aging vs. your last `Great`/`Bright` shot, `Sour ↔ Bitter` overshoot detection, 3-in-a-row streak escalation, and repeat channeling alerts), and a compact **1-tap `Great`** + **`Rate taste >`** bar opening a 7-tag sensory sheet (**`Great`**, **`Bright`** *(sweet fruit acidity — keep recipe)*, **`Sour`**, **`Thin`**, **`Sour + Dry`** *(channeling)*, **`Bitter`**, **`Dry`**).
3. **`Metrics`:** Scrollable breakdown of Water, Ratio/Yield, Preinfusion, Peak, Avg flow, Resistance, per-stage timings & exit reasons, Extraction Window stats, and Coach Tuning (Style · Burrs · Roast).

| Verdict | Color | What It Means |
| --- | --- | --- |
| **Well balanced** | Green | Smooth extraction with balanced puck resistance and/or hit target yield. |
| **Grind finer** | Amber | Flow ran fast, puck resistance was low, or shot over-yielded — tighten your grind. |
| **Grind coarser** | Amber | Flow was slow, puck choked, resistance was high, or shot hit max time — coarsen your grind. |
| **Channeling sign** | Amber | Sudden mid-shot flow jump or late puck breakdown while pressure stayed flat/fell. |
| **Ramp overshoot / Pressure high** | Amber | Pressure overshot target — points to **Line pressure** (plumbed) or **Pump calibration** (tank). |
| **High mains line / Set line pressure / Short preinfusion** | Amber | Plumbed mains pressure affected preinfusion or peak — recommends **Line pressure: Auto** and/or a **2.0–2.5 bar** inline regulator. |
| **Slow puck fill / Under target yield** | Amber | Long preinfusion or early stop before reaching target yield. |
| **Airbag rescued / Auto-dial-in active** | Amber | Smart Brew intervened mid-shot to rescue channeling or a loose puck. |
| **High water loss** | Red | Scale weight showed unusually high water loss vs. baseline — check OPV weep or group gasket. |

### `Shot options` (`More` button)
Tap **More** at the bottom-left of Shot Summary for post-shot actions:
- **Adjust profile:** Jump straight to the profile's Overview to edit stages or parameters (returns to Summary on Back).
- **Save profile copy / Save as profile:** Duplicate a profile, or fit a Manual/Paddle shot into a new multi-stage profile.
- **Save as Ghost curve / Clear Ghost curve:** Pin this shot's curves as a reference overlay for future shots on this profile.
- **Sync stop volume** *(with scale)* / **Log actual yield (g)** *(without scale)*: Lock volumetric stop or teach YOUmod your beans' water retention.
- **Compare vs Ghost / prev shot:** Side-by-side curve and delta comparison.
- **Delete shot:** Two-tap armed removal from history.

### Shot History
Tap **History** on Home to browse your recent recorded shots (up to **22–25** newest shots listed on screen, newest first) with sparklines, time, yield, peak pressure, and saved taste notes. Tap any shot to reopen its full Summary.

---

## 6. Using the 47-Preset Library & Managing Profiles

### Your 28 Personal Profile Slots (`Saved`)
Tap **Profiles** on Home to see your **Saved** profiles (with `1–4` superscripts showing which ones are pinned to your Home Quick Slots) and a **`+ New profile`** row at the bottom.
- **Tap** a profile to open its **Overview**.
- **Swipe right** to **Copy** or **Edit**.
- **Swipe left** to **Delete** (or **Hide** / **Unhide**).
- **Long-press & drag** to reorder your list.
- Tap **`...`** in the top-right (or **`+ New profile`** at the bottom) to create a new Flow or Pressure profile from scratch.

### Exploring the 47-Preset Library (`Library`)
Tap **Library** on the top pivot to browse **47 curated espresso & pour-over profiles** built right into the machine across 5 swipeable categories:
1. **`Meticulous`** *(11 presets)* — *Substance*, *Low Contact*, *Damian's LRv3*, *Weis 1:3 Light*, *Gentle Decline*, and more.
2. **`Decent`** *(14 presets)* — *Decent Default*, *Decent Blooming*, *Rao Allonge*, *Gentle & Sweet*, *D-Flow*, *Adaptive 6-Bar*, *Extractamundo!*, and more.
3. **`Antigravity`** *(6 presets)* — YOUmod originals tuned for the Sanremo YOU: *Mizen98 Decent*, *Degassed Rescue*, *Pre-Comp Bloom*, *Flow Concentrate*, *Filter Pour-Over*, and *4:6 Sweet Filter*.
4. **`Lever`** *(10 presets)* — *Londinium*, *Londinium-R*, *Cremina Lever*, *Slayer at Home*, *E61 Classic*, *Modern 6-Bar Lever*, and more.
5. **`Turbo`** *(6 presets)* — *Turbo 6-Bar*, *Turbo Bloom*, *Filter 2.1*, *Italian 9-Bar*, *Turbo 4-Bar Soup*, and more.

**Inside Preset Preview:**
- Drag across the chart to inspect the simulated Pressure + Flow curves.
- Tap **`(i)`** to read tasting notes, style tags, and shot parameters.
- Tap any stage to read a plain-English summary of what it does.
- Tap **`Save`** to add it to your Saved slots, or **`Try now → Confirm`** to brew it right away.
- Tap **`...`** to **`Load on Home`**, **`Save to slot`**, or **`Edit stages`**.

> **Want help picking a preset or downloading more?**
> - Browse and preview all 47 built-in presets plus community-submitted recipes online in the **[Interactive Web Profile Library](https://heytchap.github.io/YOUmod/profiles.html)** — or submit your own!
> - Not sure where to start? Try the unofficial community **[YOUmod Shot Guide](https://hatem3221.github.io/apps/shot-guide/)** (by Hatem Essawi) for a 3-tap Roast × Drink × Grinder preset picker, stage breakdowns, and dose-to-yield calculator.

---

## 7. How to Make or Edit Your Own Profile

Think of a profile as a short playlist of **up to 12 stages** (most great espresso profiles use **2 to 4 stages**).

### How to Start
- **From scratch:** Open **Profiles → Saved** → tap **`+ New profile`** at the bottom (or **`...`** top-right) → choose **Flow profile** or **Pressure profile**.
- **By tweaking an existing one (recommended):** Swipe right on any Saved profile or Library preset → tap **Copy**, open it, and tweak from there.

### Profile Overview Controls
- **Simulated Chart:** Updates live as you edit — drag across it to scrub pressure and flow.
- **Inline Stage List:** Tap any stage to edit it, swipe right to Copy/Edit, swipe left to Delete (confirmed), long-press & drag to reorder, or tap **`+ Add stage`** at the bottom.
- **Brew temp row:** Set a per-profile target temperature (or leave on `Global`).
- **Shot parameters button:** Set **Stop volume** (`Off` or `5–300 ml`), **Max time** (`Off` or `5–180 s`), **Max pressure** (`2.0–12.0 bar`), and **Output weight** (`Off` or `1–120 g`).
- **`...` Menu:** Try now, Duplicate, Rename (up to 19 characters), Toggle Fast fill, Reset to stock (confirmed), or Delete/Hide (confirmed).

### Inside the Stage Editor
1. **Control Mode:** **`Pressure`** (`bar`), **`Flow`** (`ml/s`), or **`Power`** (`%`).
2. **Target (`-` / `+` or slider):** Tap for `0.1` steps; hold for `1.0` jumps.
3. **Transition:** **`Step`** (instant) or **`Linear`** + **`Ramp time`** (`0.5–60.0 s`).
4. **Safety Limiter:** **`Max flow`** on Pressure stages; **`Max pressure`** on Flow/Power stages.
5. **Stage Temperature *(Stage 2+ only)*:** Optional live temperature shift (`80.0–100.0 °C`), automatically restored when the shot ends.
6. **Exit Triggers (up to 3 per stage — first one hit advances):** `Time`, `Stage volume`, `Total volume`, `Pressure above/below`, `Flow above/below`, or `Stage/Total weight` (with scale).
   - Leaving the editor with unsaved edits asks before discarding.

---

## 8. Pro Mode, Smart Brew & Brew-by-Weight

### Pro Mode (`Settings → Brewing → Pro mode`)
Open **Pro mode** to configure your coffee dial-in workspace:
- **Enable Pro mode (`ON` / `OFF`):** Unlocks Global dose, Global output, Volumetric estimation, and ratio readouts.
- **Grinder burrs & Roast level:** Tune Shot Coach's resistance and extraction windows to your grinder geometry and roast style.
- **Global dose (`10.0–25.0 g`) & Global output (`15–120 g`):** Shows live brew ratios (`1:2.0`) and syncs target yield to ScaleRunner.
- **Volumetric (`Off` / `Auto` / `30–250 ml`):** In **`Auto`**, estimates total water needed from `Global output + Water offset` (`~XX ml`).
- **Water offset (`Multiplier` or `Manual ml`), Override profiles & Per-profile learn:** Fine-tune or automatically learn puck water retention.

### Smart Brew (`Settings → Brewing → Smart Brew`)
Six intelligent helpers built into the brew engine — tap any row to read what it does before enabling:
1. **Pump calibration (`Setup` → `Calibrated: C=...`):** Runs a safe ~18-second blind-basket sweep (`2–10 bar`) to measure your exact pump response. Aborts safely if > 25 ml flows. Leave **Use calibration** ON — recommended for everyone.
2. **Auto-dial-in:** Measures puck resistance right after preinfusion and gently trims pressure (`70–95%`) on overly loose pucks to prevent gushing.
3. **Puck airbag:** Watches for mid-shot channeling flow surges and smoothly caps flow to rescue the shot.
4. **Airbag v2 reset *(Experimental)*:** On a channeling surge, briefly cuts pump pressure for 2 s to reseal the puck, then re-ramps ≤ 6 bar (max 1 reset per shot; replaces v1 rescue when enabled).
5. **Equilibrium bloom:** Automatically ends a zero-flow bloom stage once puck pressure flattens out.
6. **Headspace latch & Warm flush:** Headspace latch trims volumetric stop (`±5 ml`) for basket/dose headspace; **Warm flush** offers a closed-loop warm flush on Preheat if the grouphead is > 1.5 °C cool.

### Stepdown & 41 mm LM1 Single Basket Mode (`Settings → Brewing → Basket` & `Stepdown setup`)
Switch between standard `58 mm` baskets, `41 mm` LM1 singles (`6.0–25.0 g` dose, `12–120 g` yield), and `45–57 mm` stepdown baskets (`49 mm`, `51 mm`, `53 mm`, `54 mm`, etc.) without duplicating or editing any profiles:
- **Two Physics Scaling Modes:**
  - **`Hold time`** *(Mode B — default, re-grind)*: scales extraction flow by $k_M = \text{dose}_{\text{sd}} / \text{dose}_{58}$ so shot duration matches your 58 mm double.
  - **`Keep grind`** *(Mode A — zero dial change)*: scales extraction flow by $k_A / k_L = k_A^2 / k_M$ and extraction stage times & linear ramps by $k_L^2$ so you can pull a `7.5 g` 41 mm LM1 single on your exact 58 mm double grind (falls back to Pure Area $D^2/3364$ if dose is `Off`).
  - Stage 0 fill stays unscaled (`1.0×`) for tall LM1 upper chambers (`+13 ml` void @ 41 mm, `+7 ml` @ 49 mm), Stage 1+ volume & weight exits scale by $k_M$, and `Pulse` pour-over profiles are 100% exempt.
- **Stepdown Setup Sheet & Quick Top-Bar Shortcut:** Toggle **`Hold time`** | **`Keep grind`**, set diameter (`41–57 mm`), Stepdown dose (`6.0–25.0 g`), and Stepdown yield (`12–120 g`) with live `Q` & `T` factor readout, `Est loss` / `Learned` water-loss indicator (anchored to your learned 58 mm baseline before Shot #1), and a 1-tap **`Match 58mm ratio`** helper. Tap the center of the top status bar on Home, Overview, or Library anytime — even while in `58 mm` mode (invisible shortcut → `Cancel | Stepdown`) — to switch baskets in one tap, and customize the Stepdown bar color under **Settings → Display → Stepdown bar**.
- **Isolated Water Loss & Normalized Shot Coach:** Stepdown learned water loss is stored separately from your 58 mm per-profile EMA (on both Display and ScaleRunner `v1.3.17`), and Shot Coach, Auto-Dial-In, and Puck Airbag normalize puck resistance ($R_{\text{eq}} = R \cdot q_{\text{pct}} / 100$) and flow thresholds per shot across both modes.

### Brew-by-Weight (Bluetooth Scales & ScaleRunner)
YOUmod supports **zero-hardware-mod Brew-by-Weight** (`±0.5 g` stop accuracy) across **12 BLE scale protocols** (Acaia Open Protocol v1.0 incl. Lunar/Pearl/Pyxis/Cinco/Cosmo/Onyx/Umbra, Bookoo, Felicita, Decent Scale, Timemore, DiFluid, Varia AKU, Eureka, Skale 2, Hiroia Jimmy):
- **Option A — Standalone ScaleRunner (Seeed Studio XIAO ESP32-S3):** Flash in 1 click at **[heytchap.github.io/YOUmod/scalerunner.html](https://heytchap.github.io/YOUmod/scalerunner.html)**, power it from an **external 5 V USB wall adapter** *(recommended — talks 100% over Wi-Fi; keep the YOU's USB-A port strictly for brief USB-stick firmware updates)*, join `YOUmod-OTA-Setup`, and manage scales at `http://youmod-ota.local/`.
- **Option B — Mac / Windows / Linux / Raspberry Pi:** Run `youmod_scalerunner.py` with Python 3 + `bleak`.
- **Option C — Companion Apps:** Works with **Beanconqueror** and the upcoming native **YOUmodApp** (iOS).

---

## 9. Complete Settings Directory (Where Everything Lives)

Tap **`≡` (Settings)** on the Home screen to find everything organized into 7 clear sections:

### 1. Brewing
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Pro mode** | Sub-page | Enable Pro mode, Grinder burrs, Roast level, Global dose, Global output, Volumetric, Water offset, Override profiles, Per-profile learn. |
| **Basket / Stepdown setup** | `58 mm` / `Stepdown (41–57 mm)` | Switch between 58 mm, 41 mm LM1 single, and 45–57 mm stepdown baskets with `Hold time` (Mode B) or `Keep grind` (Mode A) scaling, dose (`6.0–25.0 g`), yield (`12–120 g`), and 1-tap `Match 58mm ratio`. |
| **Smart Brew** | Sub-menu (6 helpers) | Pump calibration, Auto-dial-in, Puck airbag, Airbag v2 reset, Equilibrium bloom, Headspace latch, Warm flush. |
| **Purge duration** | `2–10 s` *(default `3 s`)* | Duration of the manual Purge flush on Home. |
| **Profile temperature** | `ON` / `OFF` | Lets profiles set their own brew temperature (triggers Preheat / Cool flush helper). |
| **Fast fill** | `ON` *(default)* / `OFF` | Quick initial headspace fill boost at the start of a shot. |
| **Hide short shots** | `Off`, `5 s`, `10 s`, `15 s` | Automatically skips saving brief flushes/backflushes to Shot History. |
| **Auto-backflush** | 5-cycle wizard | Shows shots since last clean (highlights at 50+). Insert blind basket and tap **Start** for 5 automated cycles. |

### 2. Display
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Theme** | `Warm Stone`, `Graphite`, `Carbon` *(default)* | Overall color scheme. |
| **Accent** | `Copper`, `Cobalt`, `Deep teal`, `Ink`, `Burgundy`, `Olive` | Highlight color for buttons, toggles, and active indicators. |
| **Stepdown bar** | `Petrol` *(default)*, `Cobalt`, `Forest`, `Burgundy`, `Copper`, `Slate` | Color of the Stepdown top status bar & Live Shot diameter pill (with live preview). |
| **Layout** | `Pro`, `Subdued`, `Standard Wide` | Home screen & system typography style. |
| **Home picker** | `4 Quick slots` / `Profile slide` / `Carousel` | Choose static 2×2 quick slots, swipeable 4-tile pages (`Profile slide`), or single-card profile carousel below the Hero. |
| **Home bar** | `Icons` / `Text` | Switch top Home navigation between icons and plain words. |
| **Purge button** | `Bottom` *(default)* / `Top bar` | Moves Purge to the top navigation bar. |
| **Extraction params** | `Bottom` *(default)* / `Top` / `Exposed` | `Bottom` places the unified **Extraction parameters** bar at the bottom of Profile Overview; `Top` places it directly below the simulated curve above Stage 1; `Exposed` pins 1-tap `BREW TEMP` & `TARGET WEIGHT` above Stage 1 with the footer at the bottom. |
| **Tile text** | `Small`, `Medium` *(default)*, `Large` | Font size on Home Quick Slots. |
| **Live chart labels** | `Card` *(default)* / `Line tags` | Show curve swatches in telemetry columns or floating tags on curve tips. |
| **Shot notifications** | `Bottom` *(default)* / `Top` | Where live Smart Brew / Paddle intervention toasters appear on Live Shot (`Bottom` above `Stop shot`, or `Top` below stage progress). |
| **Naming style** | `Profiles` *(default)* / `Recipes` | Renames "Profiles" to "Recipes" across the entire UI. |
| **Deck LEDs** | `Off`, `Low (25%)`, `Med (50%)`, `High (100%)` | Grouphead / deck lighting brightness. |
| **Brightness** | `100%`, `75%`, `50%`, `30%` | Touchscreen backlight brightness. |
| **Screensaver** | `Off` or `1–60 min` *(default `5 min`)* | Idle time before showing the clock + boiler status screensaver. |
| **Touch duration** | `Short`, `Long`, `Low (filter)` | Touch dwell & moisture ghost-touch filter (`Low (filter)` recommended if steam causes phantom taps). |

### 3. Power & standby
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Time slots** | Master ON/OFF + **Slots 1–6** | Schedule daily/weekly windows (`Full on`, `Low ready`, or `Standby off`). |
| **Standby** | Timer `10–90 min` + **Smart standby** + **Deep standby** ON/OFF | With **Smart standby ON** *(default)*, steps down gently over 3 stages: Low ready (`85 °C` / `95 °C`) → Coffee eco (steam off) → Full standby (all off), showing live next-stage countdowns (or an amber banner when capped by an active Time Slot). Includes **Full-on slot** policy (`Low ready`, `Stay hot`, `Full sleep`) and an opt-in **Deep standby** toggle *(default OFF)* that enters native stock screen-off sleep on the final stage (wake via steam/water tap or brew paddle; no touch or Time-Slot wake). |
| **Low ready now** | `ON` / `OFF` | Drop to eco warm mode (`85 °C` brew / `95 °C` steam) immediately. |
| **Start in low ready** | `ON` / `OFF` | Boot into Low ready automatically and return to Low ready after idle; tap to heat when ready to brew. When **Standby timer** is ON (and outside capping Time Slots), Smart standby still counts down from Low ready → Coffee eco → Full standby (turn **Standby timer** OFF to hold Low ready indefinitely). |
| **Coffee boiler / Steam boiler** | `ON` / `OFF` *(confirmed off)* | Independently enable or turn off either boiler (turning off asks for confirmation). |
| **Turn off machine** | Confirmed action | Put the machine into Standby immediately (asks for confirmation). |

### 4. Machine & water
| Setting | Options / Range | What It Does |
| --- | --- | --- |
| **Temp units** | `Celsius` / `Fahrenheit` | Switches all temperatures across the machine. |
| **Water supply** | `Tank` / `Plumbed` | Selects internal water tank or direct plumb-in line. |
| **Line pressure** | **`Auto (Sensor)`** or **`Manual`** (`Off`–`6.0 bar`) | Measures incoming line pressure automatically (with `Sensor trim` `-0.5` to `+0.2 bar`) or sets a manual pressure. |
| **Paddle settings** | Sub-page | Flip paddle MIN/MAX direction, set max pressure (`6.0–12.0 bar`), and toggle **Record next shot** to save a paddle pull as a profile. |
| **Paddle calibration** | 2-step wizard | Calibrates physical paddle `MIN` and `MAX` endpoints. |
| **Date & time** | Date, Time, `24-hour`/`12-hour`, 6 date formats | Sets machine clock and date format. |

### 5. System & info
- **Wi-Fi & Scale:** Toggle Wi-Fi, view IP address, reset Wi-Fi setup, and check Bluetooth scale status & live weight.
- **System info:** Shows Display & Power firmware versions, Wi-Fi/Scale status, Health (`0 faults`), and live Line pressure.
- **Alarms & Alarms log:** View active alarms or scroll the decoded 32-entry alarm history log (with 2-tap guarded **Reset log**).
- **Partial & Total counters:** View trip and lifetime shot/water counters.

### 6. Technician & 7. USB update
- **Technician:** PIN-protected access to factory/service menus (Languages, Factory reset, I/O tests, and service parameters).
- **USB update:** Restarts the machine to flash `Midi.bin` and `image.bin` from a FAT32 USB drive.

---

## 10. Troubleshooting & FAQ

- **My plumbed-in machine skips Preinfusion immediately!**
  If your house water line is higher than a profile's Preinfusion exit pressure, Preinfusion finishes instantly. Install an inline pressure regulator set to **2.0–2.5 bar**, enable **Settings → Machine & water → Line pressure → Auto (Sensor)**, or raise the profile's Preinfusion pressure exit threshold.
- **The screen stayed at `XPV43 BOOT PROGRESS: 100%` during a USB update.**
  Power-cycle the machine and re-flash using a small (**≤ 32 GB**) freshly formatted **FAT32 / MBR** USB 2.0 flash drive plugged directly into the machine (avoid USB extension cables), then confirm both `YOUmod v0.7.6f` and `P3.10 v2 (12.73)` appear in **Settings → System & info → System info**.
- **The screen registers random taps when steaming or wiping it down.**
  Go to **Settings → Display → Touch duration** and select **`Low (filter)`**.
- **My Bluetooth scale won't connect to ScaleRunner.**
  Bluetooth scales only accept **one active connection at a time**. Close any other phone app (Acaia, Beanconqueror, etc.) connected to your scale, make sure your XIAO ESP32-S3's external U.FL antenna is snapped on, and check **Settings → System & info → Wi-Fi & Scale**.
- **How do I go back to factory Sanremo firmware?**
  Download the official Sanremo `D2.13 / P3.10` firmware ZIP, copy its stock `Midi.bin` and `image.bin` to a FAT32 USB stick, and flash Power then Display just like a normal update.

---

## Optional: Support YOUmod

YOUmod is a free, independent community project maintained by a one-person team. If this firmware makes your morning espresso better, consider grabbing a coffee on Ko-fi to help fund ongoing development, testing hardware, and the upcoming iOS companion app:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/F3G72BQ3S9)
