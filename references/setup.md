# Setup (one-time per machine)

## 1. Python deps
```bash
python3 -m pip install pillow requests google-genai
```
- `pillow` (PIL) — Phase 2 text overlay (required)
- `google-genai` + a `GOOGLE_API_KEY` — Phase 1 image generation (via the product-visual-generator skill)
- `requests` — only for delivery (GitHub/Drive uploads)

## 2. GOOGLE_API_KEY (Phase 1 only)
Phase 1 uses Gemini image generation through the `product-visual-generator` skill, which reads `GOOGLE_API_KEY` from its `.env`. Get a key from Google AI Studio. Phase 2 (this skill's engine) needs NO API key — it's pure local PIL.

## 3. Fonts
The engine's `FONTS` dict (top of `phase2_overlay.py`) maps weights to font files. Defaults are macOS system fonts standing in for premium brand fonts:
- `heavy` → Avenir Next Heavy (`/System/Library/Fonts/Avenir Next.ttc`, index 8) — headlines
- `demibold` → Avenir Next Demi Bold (index 2) — stats / subheads / pills / boxes

**To use a client's licensed fonts:** edit the `FONTS` dict to point at the `.ttf`/`.otf` files (e.g. the brand's PP Object Sans, Founders Grotesk, etc.). For `.ttc` collections, pass the face index; for single `.ttf` files, index `0`.

**Non-macOS:** replace the Avenir paths with any installed geometric/grotesk sans (e.g. download Inter or Montserrat and point the dict at them).

## 4. Verify
```bash
python3 -c "from PIL import Image, ImageFont; print('PIL OK')"
python3 -c "from PIL import ImageFont; ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', 40, index=8); print('font OK')"
```
