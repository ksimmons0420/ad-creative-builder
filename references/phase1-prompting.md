# Phase 1 — text-free render prompts

Generate via the `product-visual-generator` skill. The product/background/style come from AI; the text comes later in Phase 2. Every Phase 1 prompt MUST:

1. Forbid text: *"absolutely NO added text, words, letters, numbers, callout boxes, badges or graphics anywhere — the only text allowed is the product's own printed packaging label."*
2. Place subjects LOW and **reserve a clean empty band** for the text.
3. Match the product exactly: *"Use the attached reference image to match the product packaging exactly — do not alter product colors, label text, typography, or packaging design."*

Generate 3+ variants; pick the one with the cleanest empty text-zone AND best product fidelity.

## Prompt patterns by layout

**Stats / headline-top (Concept A):** product LOWER-CENTER + a beverage/prop; *"keep the entire TOP HALF as clean empty background with generous negative space."* Text band = top ~45%.

**Subhead (Concept B):** action shot (e.g. scoop pouring) + product; *"place ALL subjects in the LOWER 55 percent; keep the TOP 45 percent completely clean empty background."* Headline + subhead need MORE headroom than stats alone — be explicit, especially on 1:1 (square crops push subjects up and they collide with / darken the subhead).

**Floating boxes (Concept C):** product CENTER with a flavor-immersive background; *"generous clean negative space in the top and the four corners where callout boxes will be added later."*

**Split panel / pills (Concept D):** *"clean editorial split layout. LEFT HALF: product in a soft scene. RIGHT HALF: a solid clean [brand neutral] panel that is completely empty and smooth (text added later)."*

## Format notes
- Generate both **9:16** (Story/Reel) and **1:1** (Feed). 9:16 is where safe zones matter most.
- 1:1 compresses vertically — reserve MORE clean headroom than you think; re-gen if the subject creeps into the text band.
- Pick variants where the product label renders cleanly (zoom to verify "wordmark / product name" aren't garbled — using the real product as reference usually keeps these intact).
