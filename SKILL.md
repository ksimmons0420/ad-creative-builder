---
name: ad-creative-builder
description: Build production-ready ad creatives (social statics for Meta/Instagram, both 9:16 Story/Reel and 1:1 Feed) using a two-phase process — AI product render + precise text overlay. Use when the user wants to make ad creatives, social ad images, ad statics, branded ad mockups, or turn a product into platform-ready ads with headlines, subheads, and callouts. Solves AI text-garble and safe-zone problems that one-shot image generation cannot.
---

# Ad Creative Builder — two-phase process

Build polished, platform-ready ad creatives by **separating the image from the text**. One-shot AI image generation reliably nails product/background/style but garbles on-image text and ignores platform safe zones. This skill splits the job so you get both right.

## The two phases

**Phase 1 — AI render (no text).** Generate the background + product + style ONLY, with empty space reserved where text will go. Use the `product-visual-generator` skill (Gemini image gen) for this, or any text-free product render.

**Phase 2 — text overlay (this skill's engine).** `phase2_overlay.py` bakes literal, correctly-spelled, safe-zone-positioned text onto the render with real fonts. Spelling is guaranteed (it's literal strings); positions are fractions of W/H; a `--guides` flag proves safe-zone compliance.

> Golden rule: **never bake text into the AI render.** It will misspell ("6g+"→"2g+") and ignore safe zones. The render is the canvas; the text is a controlled layer — exactly how a human designer works in Figma.

## Setup (one-time per machine)

See `references/setup.md`. Need: `GOOGLE_API_KEY` (Phase 1 image gen), Python 3 + Pillow, and fonts (Avenir Next on macOS by default; swap brand fonts in the `FONTS` dict). Confirm before first run.

## Workflow

### 1. Set up a project folder for the client/campaign
```
<project>/
├── configs.json          # text + layout per creative (copy from configs.template.json)
├── phase1-renders/       # text-free AI renders go here
└── phase2-final/         # outputs (auto-created)
```

### 2. Phase 1 — generate text-free renders
Use the `product-visual-generator` skill. The prompt MUST:
- say "absolutely NO added text/words/letters/numbers/callout boxes/badges — only the product's printed label"
- place the product/subjects LOW (lower ~55%)
- **reserve a clean empty band** where text will sit (top 40-50% for headline+stats, or a clean side panel for split layouts)

Generate 3+ variants, pick the one with the cleanest empty text-zone + best product fidelity. Drop chosen renders in `phase1-renders/`. See `references/phase1-prompting.md` for prompt patterns by layout.

### 3. Phase 2 — write configs and render
Copy `configs.template.json` to the project as `configs.json`. Add one block per creative. Then:
```bash
python3 /path/to/ad-creative-builder/phase2_overlay.py --project <project>
python3 .../phase2_overlay.py --project <project> --guides --only <id>   # QC one creative
```
Outputs land in `phase2-final/`. Iterate copy/spacing instantly by editing `configs.json` — no re-generation. Only re-run Phase 1 for a different composition.

### 4. QC every 9:16 with `--guides`
Read the `.guides.png` output: confirm all text sits in the green safe band, spelling is correct, columns are balanced, shadow behaves. Fix and re-run (instant).

### 5. Deliver
See `references/delivery.md`. GitHub (private repo + README gallery + release zip) is the reliable remote path; Google Drive needs an at-machine OAuth consent click.

## Element types (in configs.json)

- **headline** — multi-line auto-wrap, centered on `center_x`
- **subhead** — optional `color`; spacing via `gap_below` (gap beneath the *measured* headline bottom)
- **stats** — checkmark row/grid; per-column width, block-centered, vector checkmarks
- **boxes** — filled rounded-rect callouts at fractional x/y centers (floating-stat / Kachava style)
- **pills** — outlined labels stacked, each centered on the panel axis (ingredient-list / IM8 style)
- **drop shadow** — auto-applied, derived from all foreground

## The standard rules (baked into the engine — do not violate)

1. **Spacing anchors to the headline.** Subhead + stats use `gap_below`, never a fixed Y. Keeps spacing identical across creatives.
2. **Balanced centered columns.** Stats size per-column and center the block (no left-hugging).
3. **Pills center on the panel axis** with the headline.
4. **Phase 1 reserves clean headroom.** If text collides with the product or lands on a dark/busy area (common on 1:1), re-gen Phase 1 with subjects lower + a bigger clean band.
5. **Drop shadow only on light text** — the engine auto-gates by text-color luminance. Light text (cream/white) gets the shadow for pop on busy backgrounds; dark/colored text gets none (a shadow muddies it). Override with a `shadow` block if needed.
6. **Safe zones (IG Reels/Stories):** top 13%, bottom 20%. Keep `headline.y >= 0.14` on 9:16 and all text/boxes in the central band. 1:1 feed has no chrome bands — headlines can sit higher.

Full detail in `references/layout-rules.md`.

## Adapting per client

- **Fonts:** edit the `FONTS` dict in `phase2_overlay.py` (point at the client's licensed fonts).
- **Colors:** set `text_color` / `accent_color` per creative in `configs.json`.
- **Compliance:** check the client's compliance rules before writing any copy (e.g. regulated categories — no banned claims, drug names, etc.). The text is literal, so what you type is what ships.
