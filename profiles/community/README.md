# Community Profile Library

Welcome! This folder holds community-contributed espresso profiles for **YOUmod** on the Sanremo YOU.

## How to Submit Your Profile

### Option 1 — No Git Required (Quickest)
1. Open a **[Submit a Profile](../../issues/new?template=submit_profile.yml)** issue.
2. Fill in the profile name, roast level, tasting notes, and paste your profile JSON (or describe your stages).
3. Once reviewed, it will be added here and automatically appear on the [Web Profile Library](https://heytchap.github.io/YOUmod/profiles.html).

### Option 2 — Pull Request
1. Create a new `.json` file in `profiles/community/` (e.g., `profiles/community/your-profile-name.json`).
2. Follow the `youmod.profile.v1` schema below (up to **12 stages**, up to **3 exit triggers** per stage).
3. Open a Pull Request — our GitHub Action will automatically validate your JSON schema and rebuild the catalog index.

## Profile JSON Format (`youmod.profile.v1`)

```json
{
  "schema": "youmod.profile.v1",
  "id": "community/my-sweet-bloom",
  "name": "My Sweet Bloom",
  "category": "Community",
  "source": "community",
  "author": "@yourhandle",
  "roast": "Light / Medium-Light",
  "dose_g": 18.0,
  "yield_g": 45.0,
  "temp_c": 93.0,
  "pmax_bar": 9.0,
  "max_vol_ml": 120,
  "max_time_s": 60.0,
  "notes": "Gentle 3.5 ml/s fill, 10s bloom, then 6.5 -> 3.0 bar decline for bright florals.",
  "stages": [
    {
      "mode": "flow",
      "target": 3.5,
      "ramp_s": 0.0,
      "limit": 3.0,
      "shape": "step",
      "exits": [
        { "kind": "pressure_over", "value": 2.5 },
        { "kind": "time", "value": 12.0 }
      ]
    },
    {
      "mode": "duty",
      "target": 0,
      "ramp_s": 0.0,
      "limit": 0.0,
      "shape": "step",
      "exits": [
        { "kind": "time", "value": 10.0 }
      ]
    },
    {
      "mode": "pressure",
      "target": 6.5,
      "ramp_s": 3.0,
      "limit": 3.0,
      "shape": "linear",
      "exits": [
        { "kind": "time", "value": 8.0 }
      ]
    },
    {
      "mode": "pressure",
      "target": 3.0,
      "ramp_s": 22.0,
      "limit": 3.0,
      "shape": "linear",
      "exits": [
        { "kind": "time", "value": 25.0 },
        { "kind": "total_volume", "value": 120.0 }
      ]
    }
  ]
}
```

### Supported Stage Fields
- `mode`: `"pressure"` (bar), `"flow"` (ml/s), or `"duty"` (`0–100` %)
- `target`: target value (`0–12.0` bar, `0–10.0` ml/s, or `0–100` %)
- `ramp_s`: ramp duration in seconds (`0.0` for immediate step)
- `limit`: optional limiter (`bar` cap when `mode == "flow"`, `ml/s` cap when `mode == "pressure"`, `0.0` = off)
- `shape`: `"step"` or `"linear"`
- `temp_c` *(optional, Stage 2+)*: per-stage target temperature in °C (`80.0–100.0`)
- `exits`: 1–3 exit triggers (stage exits when **any** condition is true):
  - `time` (s), `volume` (ml), `total_volume` (ml), `pressure_over` (bar), `pressure_under` (bar), `flow_over` (ml/s), `flow_under` (ml/s), `weight` (g), `total_weight` (g)
