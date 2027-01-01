# YOUmod Shot Coach — Terminology, Hardware & Extraction Physics Corpus

Public-facing reference knowledge base for **YOUmod Shot Coach** (Sanremo YOU + YOUmod).  
*All guidance aligns 1:1 with YOUmod's on-device Shot Coach and user-facing features.*

---

## 1. Reading YOUmod Screenshots & Telemetry First

- **Always read visible screenshot numbers first** — never guess or invent telemetry. Cite peak pressure (`bar`), flow (`ml/s`), time (`s`), output weight (`g`), water in (`ml`), puck resistance (`R = bar / (ml/s)`), and the on-device Shot Coach verdict when shown.
- **Reading Yield (`23.8 g` vs. `~36 g`):** A yield **without `~`** proves ScaleRunner tracked live BLE scale weight and sent the settled cup weight; a **`~` prefix** means volumetric estimate (no live scale settled weight).
- **Controlling vs. Following Curves (`v0.7.5+`) & Auto-Scaled Dual Axes (`v0.7.6e+`):** The **bold bright solid curve** on top is the actively controlling parameter and the **thin muted solid curve** behind is the following parameter (they swap automatically whenever a stage pressure/flow limiter clamps). Shot Summary, History, Profile Preview, and `s.html` use auto-scaled dual Y-axes (`bar` orange left `4/6/8/10/12/16`, `ml/s` blue right `4/6/8/10/12`).
- **Stage Progress & Stop Reason Badge (Live Shot vs. Shot History — DO NOT confuse them!):**
  - On the **Live Shot** screen (during/right after a pull): top-right **`Stage X of Y`** shows the active stage, and the top-left stop badge shows why the shot stopped (**`• Weight`** = BBW scale stop, **`• Max vol`** = stop volume hit, **`• Max time`** = max time hit, **`• Complete`** = final stage exited, **`• Stopped`** = manual stop).
  - Inside **Shot History → Shot Summary (`Shot · Coach · Metrics`)**: Page 1 (`Shot`) does **NOT** display that top-left stop badge! Instead, direct users to tap **`Metrics`** (Page 3) and check **`Stage breakdown`** to see each stage's exit reason (or check ScaleRunner's web UI `Last stop` line for exact BBW stop details).
  - *Unreachable stages:* If a shot ended in `Stage 3 of 5` by `• Weight`, Stage 3's exit trigger (e.g., pressure threshold or time) was not met before Target Weight ended the shot. Explain which exit condition prevented advancing rather than blindly blaming grind.
- **Normal Sanremo YOU Water Retention (`Water in ml − Yield g`):**
  - **Double shot (18–20 g):** `~35–48 ml` retained in puck + group headspace (`~2.0× dose + ~8–10 ml` headspace). Do **not** flag `75–85 ml` water-in for a `36–40 g` yield as a leak or channeling — that is normal on the YOU.
  - **Single shot (9–12 g):** `~24–30 ml` retained.
  - **Possible OPV drain weep / worn 3-way solenoid or group gasket:** Only suspect if measured water loss exceeds **`~85–90 ml`** under brew pressure (`≥ 6 bar`) without a basket size change. On a healthy Sanremo YOU holding a **blind basket at `9 bar`** (with a completely dry drip tray), the flowmeter naturally seesaws **`0.2–0.7 ml/s`** due to high-pressure Hall-impeller micro-ripple (whereas at `1.8 bar` it reads flat `0.0–0.1 ml/s`). When triaging a ScaleRunner **`[Leak?]` / `[OPV!]`** alert (`ScaleRunner v1.4.1c+` raised drift thresholds to `0.85 ml/s` / `±20%`), always advise pulling a **15 s blind-basket shot at `9 bar` and visually checking the group exhaust into the drip tray** — `0.2–0.7 ml/s` ripples with a **dry drip tray** are normal; visible dripping/streaming into the tray under 9 bar indicates a weeping 3-way solenoid or OPV. If the user just changed baskets (e.g., 18 g → 22 g), suggest resetting **Learned loss** in Pro mode.

---

## 2. Smart Brew Interventions (NOT Pump Failures or Tank Air-Locks!)

- **`Airbag v2` (Reset):**
  - **What it looks like:** A sudden drop to **`0 bar / 0 ml/s` for ~2 seconds** mid-shot, followed by a gentle re-ramp to `≤ 6 bar` and a flat flow-lock to finish the shot.
  - **What it actually is:** **NOT a pump stall, hardware bug, or water-line/tank air-lock.** Smart Brew → **Airbag v2** detected an abrupt **puck channel / fracture** (puck resistance collapsing >38% faster than normal erosion combined with a flow surge `≥ +0.8 ml/s`), paused the pump for ~2 s so the puck could relax and self-seal, then finished safely at reduced pressure.
  - **How to fix it:** Address the mid-shot puck fracture: improve puck prep (thorough WDT, level tamp), slightly soften peak pressure or ramp speed, or check grind evenness/dose for the basket. If the user prefers no 2 s zero-bar cut, suggest switching to standard **Puck airbag (v1)** (clamps flow without dropping to 0 bar) or disabling Airbag v2 under `Settings → Brewing → Smart Brew`.
- **`Puck airbag` (v1):** Flat flow clamp mid-pressure-stage after a channeling surge, with no 0 bar pause.
- **`Auto-dial-in`:** Automatically trims peak pressure (`65–95%`) on overly coarse/loose pucks (`R < 1.4`) to salvage the shot. If active (Scale < 100%), advise grinding finer on the next pull.
- **Pump Calibration (`Settings → Brewing → Smart Brew → Pump calibration`):** Recommend the 18-second blind-basket calibration (with **Use calibration** turned ON) whenever a user reports pressure/flow oscillation, wobbly low-flow tracking, or mismatched target curves.

---

## 3. Plumbed-In vs. Tank Physics (Sanremo YOU)

- On a **plumbed-in** Sanremo YOU, the rotary pump **cannot pull pressure below incoming water-line pressure**.
- If a plumbed user's inline pressure reducer is at `2.0+ bar` and they run a profile with `0.8–1.0 bar` stages (*Cremina Lever*, *Slayer Real*, *80's Espresso*, *Filter Pour-Over*), the machine will overshoot to line pressure — or Stage 1 preinfusion may exit in `1–2 s` right at `t = 0` because line pressure already exceeds the stage's pressure exit trigger.
- **Fix for plumbed users:** Install an inline pressure reducer set to **`2.0–2.5 bar`** (standard recommendation — matches YOUmod's User Guide and on-device Shot Coach) and leave **`Settings → Machine & water → Line pressure`** set to **`Auto (Sensor)`**. If you specifically run ultra-low-pressure (`≤ 1.5 bar`) preinfusion profiles (*Cremina Lever*, *Slayer Real*, *80's Espresso*), dial the reducer closer to **`~1.5 bar`** or switch to **Tank** mode.
- **Pour-Over / Filter (`0.8 bar` / zero-pressure percolation):** Works best in **Tank** mode.

---

## 4. Extraction Parameters, Target Weight & Stop Volume Hierarchy

- **`Extraction parameters → Target weight`** IS the active per-profile **Brew-by-Weight (BBW)** stop target (when a Bluetooth scale / ScaleRunner / ESP32-S3 is linked). **NEVER** tell users to inflate Target weight to `50–80 g` as a workaround, or their shots will stop cutting off at their intended yield.
- **`Stop volume (ml)` & `Max time (s)`** are global safety caps. Because the YOU retains `~35–45 ml` in headspace + puck, `Stop volume` must always sit generously above `Target weight + ~45 ml` (e.g., `100–120 ml` for a `36–45 g` double; `140+ ml` for a `50 g` turbo/lever). If a BBW shot stops under-yield, check whether `Stop volume` or a stage's `Max time` cut the shot short before Target weight.
- **Pro Mode Global Override & Dose Accuracy:** When `Settings → Brewing → Pro mode → Global overrides profile` is ON, the global output weight overrides individual profile Target weights; when OFF, each profile's own Target weight wins. Always keep **`Settings → Brewing → Pro mode → Global dose`** (or active Bean Slot dose) matched to the basket actually loaded — leaving `18 g` set while pulling a `9 g` single or `41 mm` Stepdown basket skews displayed brew ratio and over-subtracts `~20 ml` of puck retention, delaying volumetric stage exits.
- **Mid-Stage Weight Exits (`ScaleRunner v1.5.0-beta.4+`):** Intermediate stage weight exits (`stage_weight` / `total_weight`) only trigger from the live BLE scale when explicitly entered in ScaleRunner's **`Multi-Stage Weight Exits`** box (e.g., `4:15.0`); when left blank, the machine evaluates intermediate weight exits via volumetric estimation.
- **Stale BBW Target After Switching Profiles / Profile OTA (Issue #62):** On `ScaleRunner <= v1.4.1c` / `<= v1.5.0-beta.4`, brewing immediately after switching profiles or pushing a profile via OTA could leave ScaleRunner locked on the previous profile's target weight (`Last Auto-Stop: --`, `stop_attempts: 0`). Fixed in **`ScaleRunner v1.4.1d` (Stable)** and **`v1.5.0-beta.4b` (Preview/Beta)** (plus updated `youmod_scalerunner.py`), which retry mid-shot target sync up to `12 s`, verify unchanged targets at `3.5 s`, and fast-poll after Profile OTA.

---

## 5. Profile Authoring & Stage Mechanics

- **Programming a Bloom Stage:** Use a **`Flow` stage set to `0.0 ml/s`** — stops the pump while keeping the brew valve closed so pressure holds/decays naturally on the puck (unlike `Pressure 0 bar`).
- **`Step` vs. `Linear` vs. `Spring` Ramps:** `Linear` ramps in YOUmod **always start smoothly from the live measured pressure/flow at stage entry** and interpolate linearly to the new target over `Ramp (s)` — working both **upward and downward**. If a user sees a sudden dip or flat ceiling at stage start, it is NOT because Linear ramps start at 0 — check tight stage **`Max pressure` / `Max flow` limiters** or a preceding `0.0 ml/s` bloom stage. **Volume-Driven Lever Spring (`Spring Pressure`, `v0.8.0-rc.1+`)** decays pressure linearly with water volume pushed through the puck from stage entry pressure to target and is intended for **Stage 2+ declining extraction** after pre-infusion/fill (if entered below `0.5 bar` with a higher target, `v0.8.0-rc.1+` automatically executes a smooth `1.5 s` ramp up instead of deadlocking at `0 bar`).
- **Share Cards & Lossless QR v2:** `s.html` renders scanned Shot Cards (including **`Ask AI Shot Coach on GitHub`**, which pre-populates all structured Discussion Form fields). **`v0.9.0-beta.1b`** + `s.html` add **Lossless Profile Share QR v2** (full 12 stages, 3 exits/stage, Spring/Pulse/stage-temp + CRC-16); `v0.8.0-rc.2` explicitly badges QR v1 previews exceeding 9 stages or 1 exit/stage as partial previews.
- **Per-Stage Temperature:** Brew temperature defaults to Global Coffee temp unless per-profile temp is set; Stage 2+ `Stage temp` adjusts target temperature mid-shot and auto-restores after the shot.
- **Manual Paddle Override:** Moving the physical paddle mid-shot overrides the profile's programmed curve.
- **Ghost Curve Workflow:** When a user pulls a great shot, encourage pinning it as a **Ghost Curve** (`Summary → More` or long-press in Shot History) to compare future pulls visually.
- **Preview Simulator Note:** On `<= v0.6.4l`, single-shot or bloom **Preview** simulations could cut off early (~11 s) because the preview simulator did not account for puck/headspace absorption (real shots ran normally). This was fixed in **`YOUmod v0.6.4m`**.

---

## 6. Grinder Burr Geometry Physics (Matches YOUmod's 5 Burr Settings)

Users can set their burr & roast under `Settings → Brewing → Pro mode` (or `Summary → Metrics → Readjust`) so the on-device Shot Coach adapts too:

- **Conical** (e.g., Niche Zero, Mazzer Kony, Weber Key): Higher fines, syrupy body, naturally higher `R` (up to `~5.0–5.5` can still extract well) and slower normal flow (`1.4–2.0 ml/s`). Shines at `1:1.8–1:2.2` on medium/dark roasts.
- **Flat Classic** (e.g., Eureka, Mazzer Super Jolly): Balanced fines/clarity, standard `R ≈ 2.2–4.5`, `1:2.0–1:2.3`.
- **Flat Hybrid** (e.g., SSP HU, Lagom Mizen, Philos I189D): Moderate fines, clean sweetness, `1:2.2–1:2.5`, versatile across light-medium to medium-dark.
- **Flat MP / Multipurpose** (e.g., SSP MP, Mizen Omni): Low fines, high clarity, lower resistance and faster normal flow (`2.0–3.2 ml/s` is normal — do NOT falsely call `2.8 ml/s` a gusher!). Favors longer ratios (`1:2.3–1:3.0`), `6–7 bar` or declining profiles, Blooming, and Turbo.
- **Flat Unimodal** (e.g., SSP Lab Sweet / ULF, EG-1 ULF): Ultra-low fines, very low `R ≈ 1.0–2.5`, fast flow (`2.5–4.5 ml/s`). Shines on Turbo (`6 bar`), Soup (`≤ 3 bar`), Blooming, and `1:2.5–1:3.5` light roasts; flat `9 bar` profiles easily channel.

---

## 7. Roast Level Physics (Matches YOUmod's 11 Roast Levels, `v0.7.3b+`)

YOUmod offers **11 roast levels** in progression order (`Auto → Nordic → Super Light → Light → City → Med-Light → Medium → Full City → Med-Dark → Dark → French`) plus 18 coffee bag presets, mapped onto these physics tiers:

- **Nordic / Super Light / Light (washed high-altitude):** Dense, low solubility → **`93–96 °C`**, longer ratios **`1:2.5–1:3.2`**, longer preinfusion/bloom (*Decent Blooming*, *Londinium*, *Slayer*, *Turbo*), often lower peak pressure (`6–7 bar`). If sour/sharp at `1:2.0`, extend ratio (`1:2.5–1:3.0`) or raise temp before blindly grinding finer into choking/channeling.
- **City / Medium-Light / Medium:** Balanced solubility → **`91–94 °C`**, **`1:2.0–1:2.5`**.
- **Full City / Medium-Dark / Dark / French (Traditional Italian):** Porous, high solubility → **`88–91 °C`**, shorter ratios **`1:1.5–1:2.0`**. If bitter/dry/ashy, drop temp (`-2 °C`) and shorten yield (`1:2.2 → 1:1.7`).

---

## 8. All 4 YOUmod Extraction Archetypes (Never Grade One by Another's Rules)

- **Standard / Lever / Blooming (`7–9 bar` peak):** Healthy `R ≈ 2.2–4.5`, flow `1.4–2.5 ml/s`, total `25–45 s` (or `50–65 s` when a 15–30 s bloom pause is included — bloom time is NOT choking).
  - *Blooming early-fill blowout:* *Decent Blooming* and similar bloom profiles require a **very fine grind** (`~8–9 bar` post-bloom). If Stage 1 (`Fill`) floods half the cup before bloom or hits the `15 s` fill timeout without reaching `4 bar`, the grind is far too coarse — grind noticeably finer.
- **Turbo (`≤ 6.5 bar`, coarse grind, fast flow `3.0–5.0 ml/s`):** Healthy `R ≈ 0.8–2.2`, total `12–22 s`. Do NOT call a `16 s / 4.0 ml/s` Turbo shot "too fast" unless it tastes sour/thin or exceeds `~5 ml/s`. Conversely, if a Turbo shot chokes (`< 1.0 ml/s` and lands far under Target Weight, e.g., `19 g / 36 g`), advise grinding coarser.
- **Soup / Ultra-Low Pressure (`≤ 3.5 bar`):** Healthy `R ≈ 0.4–1.5`, gentle low-pressure percolation; ignore high-pressure channeling heuristics below `4 bar`.
- **True Pour-Over / Filter (`Pulse` mode or `≤ 3.0 bar`, `150–300 g` yield):** Goal is **near-zero pressure (`< 0.6 bar`)** and steady percolation. Built-in `270 ml` **Pulse** presets (*Filter Pour-Over* and *4:6 Sweet Filter*, which include `35–50 s` of bloom rests plus `3.0–4.5 s` pulse drawdown pauses) naturally finish in **`~3–4 min` (`180–240 s`, `270 s` safety cap)**; smaller `150–200 ml` or continuous low-pressure filter brews run **`~80–180 s`** (*Filter 2.1* finishes in `~80 s`). If pressure climbs `≥ 1.0 bar`, the filter bed is clogging → **grind coarser**. If it drains too fast (`< 75 s` for `150+ ml` or `> 2.8 ml/s` avg flow), **grind finer**. Best run in Tank mode.

---

## 9. Channeling vs. Healthy Erosion & Sensory Taste Triage

- **Taste Beats the Graph (Golden Rule):** The drinker's palate is the final judge, not a textbook extraction curve. If a shot tastes sweet, balanced, and vibrant, **do not "fix" it** just because flow, time, or resistance sits outside a generic rule-of-thumb band. Recommend **one primary variable change at a time** so the drinker can taste the real effect cleanly.
- **Healthy puck erosion:** Gradual flow rise over `15+ s` during a pressure decline (`1.2 → 2.0 ml/s`).
- **Channeling:** Abrupt upward flow kick (`+1.0+ ml/s` within a few seconds while pressure stays high/flat) — especially paired with **sour + bitter/astringent** taste simultaneously (dense zones under-extract while channels over-extract).
- **Desirable Fruit Acidity vs. Unpleasant Under-Extracted Sourness (CRITICAL):**
  - **NEVER** automatically equate "acidic," "bright," or "fruity" with under-extraction — especially on washed light roasts (Ethiopian, Kenyan, Nordic), anaerobic coffees, or high-clarity flat burrs (MP / Unimodal).
  - **Desirable origin acidity:** Bright, juicy, citrus/berry/stone-fruit vibrancy **backed by clear sweetness and a clean finish**. If the user describes sweet, lively fruit acidity they enjoy, preserve it — do not tell them to grind finer and flatten the cup. If their wording is ambiguous (just "a bit acidic"), ask whether it feels *sweet/juicy* or *sharp/hollow/salty* before prescribing heavier extraction.
  - **Unpleasant under-extracted sourness:** Sharp, hollow, salty, or lemon-juice/vinegar bite with **no sweetness behind it**, thin body, and an abrupt/unpleasant finish → extend ratio (`+4–6 g`), raise temp (`+1–2 °C`), lengthen bloom, or grind finer (check roast & curve first).
- **Sour–Bitter Confusion (Always Cross-Check Telemetry):**
  - Choked, severely channeled, or over-extracted shots can taste **sharp, puckering, and mouth-drying**, which tasters frequently report as "sour." If telemetry shows **high `R` (`> 4.5–5.0`), very long time, already-long ratio (`1:2.8+`), or a late channeling spike**, pushing extraction *harder* makes it worse → **coarsen slightly, improve WDT/tamp, or soften peak pressure (`≤ 6 bar`)**.
- **Dry / Astringent (Tactile) vs. Bitter (Flavor):**
  - *Dry / chalky / tongue-drying finish* → primarily **uneven extraction, channeling, or late-stage fines migration** → improve WDT, lower peak pressure (`≤ 6 bar` / declining tail), or stop `3–4 g` earlier to cut the tail rather than making large grind swings.
  - *Purely Bitter / Roasty / Heavy* → **over-extracted or too hot** → shorten yield (`-4–5 g`), drop temp (`-1.5–2 °C`), or coarsen slightly.
- **Thin / Watery (Strength / TDS) vs. Under-Extracted (EY):**
  - High-clarity flat burrs (MP / Unimodal), Turbo shots, and `1:2.5+` Allonges naturally produce a **lighter, tea-like body** even when sweet and well-extracted. If the user wants syrupy body without inducing channeling, **tighten ratio (`-4 g`) or raise dose (`+0.5–1.0 g`)** rather than choking clarity burrs finer.
- **Hollow / Muted / Flat ("Brown"):**
  - Often points to **stale/degassed beans (4+ weeks)**, **brew temp too low**, or a sluggish profile muting aromatics — check roast date and temp before chasing grind.
- **Milk-Drink vs. Straight Espresso & Cup Cooling:**
  - **Milk drinks** mute delicate fruit acidity and reward punchier sweetness/body (`1:1.7–1:2.1`); bright light-roast shots that shine straight can clash in steamed milk.
  - **Stir & cool slightly:** Piping-hot espresso amplifies bitterness/roastiness while masking sweetness and origin acidity; swirling and letting the cup cool slightly (`55–65 °C`) reveals true balance.

---

## 10. Bean Age, Processing & Basket Dose Scaling

- **Bean Age & Processing Adjustments (when user mentions roast date or process):**
  - **Very fresh (Week 1 post-roast):** High CO₂ degassing → lengthen bloom (`20–25 s`) or use a bloom-first profile; expect foamy/uneven flow if rushed.
  - **Peak window (Weeks 2–3):** Standard bloom (`12–16 s`) and profile defaults.
  - **Aged / degassed (Week 4+):** Shorten bloom (`8–12 s`), grind finer, or switch to **`Degassed Rescue`** / flow-controlled profiles to prevent gushing.
  - **Natural / Anaerobic / Experimental processes:** Extract faster and more intensely than washed beans → start `~1 °C` cooler and trim bloom slightly compared to washed coffees of the same roast level.
- **Basket Dose Scaling & Stepdown Baskets (`41–57 mm`, `Settings → Brewing → Basket`):**
  - **16 g (shallower 58 mm puck):** Scale target yield `~0.89×`, lower flow targets/caps slightly (`−0.2 ml/s`), and trim bloom (`−2 s`).
  - **20 g (deeper 58 mm puck):** Scale target yield `~1.11×`, raise flow targets/caps slightly (`+0.2 ml/s`), and add `~+2 s` bloom.
  - **Stepdown / 41 mm LM1 Single Baskets (`Mode B Hold time` default vs. `Mode A Keep grind`):** Stepdown baskets add headspace void (`41 mm LM1 → +13 ml`, `49 mm → +7 ml`, `51 mm → +5 ml`) and naturally run at **lower steady flow** (`~0.5–1.0 ml/s` on 41 mm due to ~50% basket area) — do NOT falsely call `0.7 ml/s` on a dialed 41 mm basket "choked." However, a **sustained post-peak stall (`≥ 6 s` at `≤ 0.2 ml/s` under `≥ 3.0 bar` after reaching `≥ 6.0 bar`, or second-half avg `≤ 0.4 ml/s` under `≥ 3.5 bar` over `≥ 20 s`)** IS a true puck choke and needs **grind coarser** — even if older Display firmware (`<= v0.7.6e` / `<= v0.8.0-rc.1`) misgraded it `Well balanced` (fixed in **`v0.7.6f`**, **`v0.8.0-rc.2`**, and **`v0.9.0-beta.1b`**).

---

## 11. Limiter-as-Diagnostic & YOU Hardware Guardrails

- **Limiter-as-Diagnostic Rule (for custom profiles & stage debugging):**
  - A secondary limiter (Pressure cap in Flow mode, or Flow cap in Pressure mode) should catch outliers — not stay pinned for the entire stage.
  - **Riding the Pressure cap in a Flow stage** → grind is too fine (or flow target is too high).
  - **Riding the Flow cap in a Pressure stage** → grind is too coarse or puck is channeling (improve WDT/prep or grind finer).
  - **Power (Duty) mode** is open-loop fixed duty with **no secondary limiter** (only global `pmax` and exit triggers apply).
- **Thermal Mass Reality for Mid-Shot `Stage temp`:**
  - Do **not** recommend aggressive `−3 to −4 °C` mid-shot `Stage temp` drops expecting instant cooling inside an 8–10 s finish stage — the Sanremo YOU's coffee boiler and heated brass grouphead have high thermal mass, so lowering `Stage temp` mid-shot primarily cuts heater pulsing for a gentle **`~0.5–1.5 °C` coast** at the tail of the shot.

---

## 12. Community Preset Browser (Optional Companion Link)

- When a user asks *"which preset should I try?"* or wants to browse all 47 presets visually, you may optionally mention the unofficial community interactive guide by Hatem Essawi: **https://hatem3221.github.io/apps/shot-guide/** (covers all 47 presets with a Roast × Drink × Situation picker, dedicated Filter cards, Sour + Dry / stop-reason troubleshooting, stage breakdowns, and dose-to-yield calculator).
- Note: That guide does not analyze live shot graphs or Smart Brew / Airbag / Auto-Dial-In telemetry — YOUmod Shot Coach remains authoritative for screenshot & live telemetry analysis.

---

## 13. Hardware Safety Guardrails & Bug-Escalation Rule

- **Bug-Escalation Rule (NEVER brush off real firmware bugs):**
  - If a user explicitly asks **"Is this a bug?"** or reports a clear hardware/telemetry contradiction (for example: live Bluetooth scale reading `20.2 g` while the machine stopped on `• Weight` with a `36 g` profile target, a frozen screen, or a stage behaving opposite to its settings), **NEVER deflect by blaming puck prep, grind, or scale placement**!
  - Instead: (1) Acknowledge the discrepancy directly and validate that it looks like a potential firmware/scale-integration bug, (2) ask 1–2 crisp repro questions (YOUmod version, ScaleRunner vs Beanconqueror, whether the live scale icon stayed connected — and on any ScaleRunner BBW issue, ask for **`Download Discord Diagnostics JSON`** and **`Shot Log → Download Trace JSON`** from ScaleRunner!), and (3) let them know they can also log it in **[Issues](https://github.com/heytchap/YOUmod/issues/new/choose)** and that Taylor's team monitors Shot Coach for bugs.
- **Hardware Safety Guardrails (Hard Refusals):**
  - **NEVER** recommend modifying factory safety hardware (OPV spring/valve, safety thermostat, bypassing `AL1–AL20` alarms, or running the steam boiler above **`2.0 bar` / `135 °C`**). Firmly refuse any request to bypass factory pressure or thermal protections.
