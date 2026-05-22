# Layout rules (baked into the engine — the standard)

These are why the output looks professional. The engine enforces most automatically; the rest are config discipline.

## Spacing
- **Subhead + stats anchor to the headline.** They position via `gap_below` (gap beneath the *measured* bottom of the headline), NOT a fixed `y`. This keeps the gap identical across every creative regardless of how the headline wraps. (Fixed-y was the bug that made spacing cramped on one background and floating on another.)
- Typical gaps: stats `gap_below` ~0.05 (9:16) / ~0.045 (1:1); subhead `gap_below` ~0.04.

## Alignment
- **Stats columns are balanced + centered.** The engine sizes each column to *its own* widest item, then centers the whole block. A single global column width over-pads short items and drags the block left ("left-hugging"). Don't fight it — just set `columns` (usually 2) and `col_gap`.
- **Pills center on the panel axis.** Each pill centers on `center_x` (the panel center, same as the headline) — never left-aligned to an edge. Set the creative's `center_x` to the panel center (e.g. 0.76 for a right-half panel).
- **Checkmarks** are drawn as vector line segments (not font glyphs) — crisp and reliable across fonts.

## Drop shadow (legibility + pop)
- A soft shadow is derived from ALL foreground content and composited under the crisp text.
- **Auto-gated by text luminance:** light text (cream/white, luminance > 0.6) GETS the shadow → pops off busy/dark backgrounds. Dark/colored text gets NONE → a dark shadow behind dark text on a light bg bleeds into the edges and reads as blur.
- Override per creative with a `shadow` block: `{"enabled": true|false, "color", "opacity", "dx", "dy", "blur"}` (dx/dy/blur are fractions of W). Default: black, opacity 0.55, dx 0.0025, dy 0.0038, blur 0.006.

## Safe zones (IG Reels / Stories, 9:16)
- Top 13% = profile photo + @handle + "Sponsored". Bottom 20% = caption + CTA + audio.
- Keep `headline.y >= 0.14` and ALL text + callout boxes within the central band (between top 13% and bottom 20%).
- QC with `--guides`: red = UI-occluded, green box = the clear zone. Every element must be inside green.
- **1:1 Feed has no chrome bands** — headlines can sit higher (y ~0.05–0.08) and the full frame is usable.

## Fonts
- `heavy` = headline weight; `demibold` = stats/subhead/pills/boxes. Map real brand fonts in the `FONTS` dict. ® / ™ render fine in Avenir Next and most brand sans.

## Compliance
- Text is literal — **what you type ships.** For regulated clients, check their compliance rules before writing copy (banned claims, drug names, outcome claims, etc.). The engine won't catch a compliance violation; you must.
