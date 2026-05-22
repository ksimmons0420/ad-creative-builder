# ad-creative-builder

A Claude Code skill for building production-ready ad creatives (Meta/Instagram social statics, 9:16 + 1:1) with a **two-phase process**: AI product render → precise text overlay. Solves the two things one-shot AI generation can't: spelling on-image text and respecting platform safe zones.

## Install (per teammate)
Clone straight into your Claude skills folder:
```bash
git clone https://github.com/ksimmons0420/ad-creative-builder.git ~/.claude/skills/ad-creative-builder
```
(or download the ZIP from the repo and unzip into `~/.claude/skills/`)

Then:
1. One-time setup — see `references/setup.md` (Python + Pillow; a `GOOGLE_API_KEY` for Phase 1; fonts).
2. Restart Claude Code so it picks up the new skill.
3. Just ask: *"build ad creatives for [product/brand]."* The skill triggers automatically.

**Pull updates later:** `cd ~/.claude/skills/ad-creative-builder && git pull`

## How it works
- **Phase 1** (AI, no text): generate background + product + style with empty space reserved for text. Uses the `product-visual-generator` skill.
- **Phase 2** (this engine): `phase2_overlay.py` bakes crisp, correctly-spelled, safe-zone-positioned text on top.

```
<project>/
├── configs.json          # copied from configs.template.json — text + layout per creative
├── phase1-renders/       # text-free AI renders
└── phase2-final/         # outputs (auto-created)
```
```bash
python3 ~/.claude/skills/ad-creative-builder/phase2_overlay.py --project <project>
python3 ~/.claude/skills/ad-creative-builder/phase2_overlay.py --project <project> --guides --only <id>  # QC
```

## Files
- `SKILL.md` — the full process Claude follows (the standard).
- `phase2_overlay.py` — the text-overlay engine (config-driven, client-agnostic).
- `configs.template.json` — annotated starter showing all 5 element types (headline, subhead, stats, boxes, pills, + shadow override).
- `references/` — `setup.md`, `phase1-prompting.md`, `layout-rules.md`, `delivery.md`.

## Why it's good
Edit copy/spacing → re-run in a second (no re-generation). Spelling guaranteed (literal text). Safe zones provable (`--guides`). Drop shadow auto-tuned to text color. Reusable across every client — only fonts/colors/configs change.
