#!/usr/bin/env python3
"""
Phase 2 — Text Overlay engine (ad-creative-builder skill).

Two-phase creative process:
  Phase 1 = AI render (Gemini, via product-visual-generator skill): background +
            product + style ONLY, no baked text.
  Phase 2 = THIS script: bake crisp, correctly-spelled, safe-zone-positioned text
            onto the Phase 1 render using real fonts. Pixel-perfect every time.

Why: AI image gen reliably nails product/background/style but garbles text and
ignores safe-zone margins. Separating the two gives the best of both — beautiful
renders + perfect typography that respects IG/Meta safe zones.

Usage (run from a project dir containing configs.json + phase1-renders/, or pass --project):
  python3 phase2_overlay.py --project /path/to/project
  python3 phase2_overlay.py --guides                  # + safe-zone guides (QC)
  python3 phase2_overlay.py --only wine_9x16           # render one creative by id

Config-driven: edit configs.json to change copy, layout, colors, or add creatives.
All positions/sizes are FRACTIONS of width/height -> resolution-independent.
Client-agnostic: swap fonts (FONTS dict) + colors/configs per brand.
"""
import argparse
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))

# Default soft drop shadow applied to all text/shape elements for legibility +
# pop against photographic backgrounds. Override per-creative with a "shadow"
# block in configs.json (set "enabled": false to turn off). dx/dy/blur are
# fractions of width so they scale with resolution.
DEFAULT_SHADOW = {"enabled": True, "color": "#000000", "opacity": 0.55,
                  "dx": 0.0025, "dy": 0.0038, "blur": 0.006}

# Font registry — macOS system fonts standing in for the brand fonts.
# Avenir Next ≈ PP Object Sans (geometric grotesk). Swap paths here if the
# real brand fonts get installed.
FONTS = {
    "heavy":    ("/System/Library/Fonts/Avenir Next.ttc", 8),   # headline
    "demibold": ("/System/Library/Fonts/Avenir Next.ttc", 2),   # stats / subhead
    "medium":   ("/System/Library/Fonts/Avenir Next.ttc", 5),
    "bold":     ("/System/Library/Fonts/Avenir Next.ttc", 0),
}

# IG/Meta Reels+Stories safe-zone fractions
SAFE_TOP = 0.13      # profile + @handle + Sponsored
SAFE_BOTTOM = 0.20   # caption + CTA + audio


def load_font(weight, px):
    path, idx = FONTS[weight]
    return ImageFont.truetype(path, px, index=idx)


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def make_drop_shadow(layer, W, cfg):
    """Derive a soft drop shadow from ALL foreground content on `layer`
    (text, checkmarks, boxes, pills) so every element gets a consistent lift."""
    r, g, b, _ = hex_rgba(cfg.get("color", "#000000"))
    op = cfg.get("opacity", 0.55)
    dx, dy = int(W * cfg.get("dx", 0.0025)), int(W * cfg.get("dy", 0.0038))
    blur = W * cfg.get("blur", 0.006)
    alpha = layer.getchannel("A").point(lambda v: int(v * op))
    tint = Image.new("RGBA", layer.size, (r, g, b, 0))
    tint.putalpha(alpha)
    off = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    off.paste(tint, (dx, dy))
    return off.filter(ImageFilter.GaussianBlur(blur))


def text_w(draw, s, font):
    b = draw.textbbox((0, 0), s, font=font)
    return b[2] - b[0]


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(draw, t, font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_check(draw, cx, cy, size, color, width):
    """Draw a crisp checkmark centered near (cx, cy)."""
    s = size
    pts = [(cx - s * 0.45, cy + s * 0.02),
           (cx - s * 0.12, cy + s * 0.32),
           (cx + s * 0.5, cy - s * 0.36)]
    draw.line(pts, fill=color, width=max(2, int(width)), joint="curve")


def draw_boxes(d, cfg_b, W, H):
    """Filled rounded-rect callout boxes at fractional centers (Concept C)."""
    f = load_font(cfg_b.get("weight", "demibold"), int(W * cfg_b["size"]))
    fill = hex_rgba(cfg_b.get("fill", "#FCFAF0"))
    tc = hex_rgba(cfg_b.get("text_color", "#6F0A07"))
    pad_x, pad_y = W * cfg_b.get("pad_x", 0.025), W * cfg_b.get("pad_y", 0.016)
    for it in cfg_b["items"]:
        bb = d.textbbox((0, 0), it["text"], font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bw, bh = tw + 2 * pad_x, th + 2 * pad_y
        cx, cy = W * it["x"], H * it["y"]
        x0, y0 = cx - bw / 2, cy - bh / 2
        r = bh * cfg_b.get("radius", 0.5)
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=r, fill=fill)
        d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), it["text"], font=f, fill=tc)


def draw_pills(d, cfg_p, W, H, panel_cx):
    """Outlined rounded-rect labels stacked vertically, each CENTERED on the
    panel axis (panel_cx) so the stack lines up with the centered headline
    (Concept D ingredient pills)."""
    f = load_font(cfg_p.get("weight", "demibold"), int(W * cfg_p["size"]))
    outline = hex_rgba(cfg_p.get("outline", "#6F0A07"))
    tc = hex_rgba(cfg_p.get("text_color", "#340202"))
    pad_x, pad_y = W * cfg_p.get("pad_x", 0.02), W * cfg_p.get("pad_y", 0.014)
    ow = max(2, int(W * cfg_p.get("outline_w", 0.004)))
    cx = W * cfg_p["center_x"] if "center_x" in cfg_p else panel_cx
    y = H * cfg_p["y"]
    gap = H * cfg_p.get("gap", 0.018)
    for it in cfg_p["items"]:
        bb = d.textbbox((0, 0), it, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bh = th + 2 * pad_y
        bw = tw + 2 * pad_x
        x = cx - bw / 2          # center each pill on the panel axis
        r = bh * 0.5
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=r, outline=outline, width=ow)
        d.text((x + pad_x - bb[0], y + pad_y - bb[1]), it, font=f, fill=tc)
        y += bh + gap


def render(cfg, project, draw_guides=False):
    base_path = os.path.join(project, "phase1-renders", cfg["base"])
    im = Image.open(base_path).convert("RGBA")
    W, H = im.size
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    text_rgba = hex_rgba(cfg.get("text_color", "#FCFAF0"))
    accent_rgba = hex_rgba(cfg.get("accent_color", cfg.get("text_color", "#FCFAF0")))
    cx = W * cfg.get("center_x", 0.5)

    # ---- Headline ----
    h = cfg["headline"]
    hl_font = load_font(h.get("weight", "heavy"), int(W * h["size"]))
    max_w = W * h.get("max_width", 0.86)
    lines = wrap(d, h["text"], hl_font, max_w)
    line_h = (d.textbbox((0, 0), "Ag", font=hl_font)[3]) * h.get("line_spacing", 1.08)
    y = H * h["y"]
    for ln in lines:
        w = text_w(d, ln, hl_font)
        d.text((cx - w / 2, y), ln, font=hl_font, fill=text_rgba)
        y += line_h
    headline_bottom = y  # actual bottom of the headline block — anchor everything below to this

    # ---- Subhead (optional) ----
    # Positioned a consistent gap BELOW the real headline bottom (gap_below),
    # falling back to an absolute y only if gap_below is not given.
    if "subhead" in cfg:
        s = cfg["subhead"]
        sf = load_font(s.get("weight", "medium"), int(W * s["size"]))
        sub_rgba = hex_rgba(s["color"]) if "color" in s else text_rgba
        sl = wrap(d, s["text"], sf, W * s.get("max_width", 0.8))
        sy = headline_bottom + H * s["gap_below"] if "gap_below" in s else H * s["y"]
        slh = d.textbbox((0, 0), "Ag", font=sf)[3] * 1.18
        for ln in sl:
            w = text_w(d, ln, sf)
            d.text((cx - w / 2, sy), ln, font=sf, fill=sub_rgba)
            sy += slh

    # ---- Stats (checkmarks, balanced centered columns) ----
    if "stats" in cfg:
        sc = cfg["stats"]
        sf = load_font(sc.get("weight", "demibold"), int(W * sc["size"]))
        items = sc["items"]
        cols = sc.get("columns", 2)
        col_gap = W * sc.get("col_gap", 0.06)
        row_gap = H * sc.get("row_gap", 0.045)
        check_sz = W * sc.get("check_size", 0.03)
        check_pad = W * sc.get("check_pad", 0.018)
        glyph_h = d.textbbox((0, 0), "Ag", font=sf)[3]

        rows = [items[i:i + cols] for i in range(0, len(items), cols)]
        # per-COLUMN width (widest item in that column) so short items don't
        # over-pad and drag the block off-center. Then center the whole block.
        col_items = [[] for _ in range(cols)]
        for row in rows:
            for c, it in enumerate(row):
                col_items[c].append(it)
        cell = check_sz + check_pad
        col_w = [max((text_w(d, it, sf) for it in ci), default=0) + cell for ci in col_items]
        block_w = sum(col_w) + col_gap * (cols - 1)
        col_x, acc = [], cx - block_w / 2
        for w in col_w:
            col_x.append(acc)
            acc += w + col_gap
        sy = headline_bottom + H * sc["gap_below"] if "gap_below" in sc else H * sc["y"]
        for r, row in enumerate(rows):
            ry = sy + r * (glyph_h + row_gap)
            for c, it in enumerate(row):
                bx = col_x[c]
                draw_check(d, bx + check_sz * 0.45, ry + glyph_h * 0.5,
                           check_sz, accent_rgba, W * 0.006)
                d.text((bx + cell, ry), it, font=sf, fill=text_rgba)

    # ---- Boxes (Concept C filled callouts) ----
    if "boxes" in cfg:
        draw_boxes(d, cfg["boxes"], W, H)

    # ---- Pills (Concept D outlined ingredient labels) ----
    if "pills" in cfg:
        draw_pills(d, cfg["pills"], W, H, cx)

    # ---- drop shadow: base -> blurred shadow (from all fg) -> crisp fg ----
    # A dark shadow lifts LIGHT text off busy/dark backgrounds (great pop).
    # Behind DARK/colored text on a light background it bleeds into the edges
    # and reads as blur — so auto-skip it there based on text luminance.
    # A creative can force it with an explicit shadow.enabled.
    sh_cfg = {**DEFAULT_SHADOW, **cfg.get("shadow", {})}
    if not ("shadow" in cfg and "enabled" in cfg["shadow"]):
        r0, g0, b0, _ = hex_rgba(cfg.get("text_color", "#FCFAF0"))
        lum = (0.299 * r0 + 0.587 * g0 + 0.114 * b0) / 255
        sh_cfg["enabled"] = lum > 0.6  # only shadow light text
    if sh_cfg.get("enabled", True):
        shadow = make_drop_shadow(layer, W, sh_cfg)
        composed = Image.alpha_composite(im, shadow)
        composed = Image.alpha_composite(composed, layer)
    else:
        composed = Image.alpha_composite(im, layer)

    # ---- optional safe-zone guides (drawn on top so they don't cast shadow) ----
    if draw_guides:
        g = ImageDraw.Draw(composed)
        g.rectangle([0, 0, W, int(SAFE_TOP * H)], fill=(220, 30, 30, 70))
        g.rectangle([0, int((1 - SAFE_BOTTOM) * H), W, H], fill=(220, 30, 30, 70))
        g.rectangle([4, int(SAFE_TOP * H), W - 4, int((1 - SAFE_BOTTOM) * H)],
                    outline=(40, 200, 90, 255), width=4)

    out = composed.convert("RGB")
    out_dir = os.path.join(project, "phase2-final")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, cfg["id"] + (".guides" if draw_guides else "") + ".png")
    out.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Phase 2 text overlay — bakes safe-zone, correctly-spelled text onto text-free product renders.")
    ap.add_argument("--project", default=".", help="project working dir containing configs.json + phase1-renders/ (default: current dir)")
    ap.add_argument("--guides", action="store_true", help="overlay safe-zone guides for QC")
    ap.add_argument("--only", default=None, help="render a single creative id")
    args = ap.parse_args()
    project = os.path.abspath(args.project)
    cfg_path = os.path.join(project, "configs.json")
    if not os.path.exists(cfg_path):
        sys.exit(f"No configs.json in {project}. Run from a project dir (configs.json + phase1-renders/) or pass --project.")
    cfgs = json.load(open(cfg_path))["creatives"]
    for cfg in cfgs:
        if args.only and cfg["id"] != args.only:
            continue
        p = render(cfg, project, draw_guides=args.guides)
        print("✓", os.path.basename(p))


if __name__ == "__main__":
    main()
