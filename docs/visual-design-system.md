# SDG-DeP — Visual Identity & Design System (`docs/visual-design-system.md`)

## 1. Chosen Direction: Institutional Monetary Observatory
Inspired by central bank research observatories and quantitative economic institutions. Restraint, hairline structural borders, crisp tabular typography, and epistemic clarity over decorative "admin dashboard" cards.

## 2. Color & Epistemic Grammar
- **Primary Brand:** Deep Central-Bank Indigo (`#163A5F` light / `#60A5FA` dark accent) with Neutral Emerald (`#1F6E5C`).
- **Light Surface:** Warm Stone Paper (`#F6F7F5`), Card (`#FFFFFF`), Border (`#DCE1E5`), Ink (`#131D26`).
- **Dark Surface:** Deep Slate Navy (`#0D151E`), Card (`#141F2B`), Border (`#243447`), Ink (`#E6EDF5`).
- **Dual Epistemic Encoding (Color + Line Style + Text Badge):**
  - `Observed`: Steel Blue (`#1D4ED8`) + Solid line.
  - `Estimated`: Research Violet (`#6D28D9`) + Dashed line.
  - `Derived`: Deep Cyan (`#0E7490`) + Dotted line.
  - `Revised`: Documented Amber (`#B45309`) + Double-mark badge.
  - `Severe Risk`: Academic Crimson (`#9F1239`).
  - `Experimental Threshold`: Hatched Orange (`#C2410C`) + Explicit "Experimental — Not Validated" notice.

## 3. Typography & Bilingual RTL/LTR Rules
- **Arabic:** `IBM Plex Sans Arabic` | **Latin:** `IBM Plex Sans` | **IDs/Hashes:** `IBM Plex Mono`.
- **Tabular Numerals:** Mandatory `tabular-nums` on all prices, spreads, weights, errors, and timestamps.
- **RTL/LTR Mirroring:** Full logical layout mirroring (`dir="rtl"` / `dir="ltr"`), while keeping quantitative time-series X-axes Left-to-Right (oldest -> newest -> forecast) per international econometric convention.
