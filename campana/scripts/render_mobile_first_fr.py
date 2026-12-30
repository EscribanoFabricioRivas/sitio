#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Renderizador oficial mobile-first · Fabricio Rivas · Escribano Público
Estándar obligatorio (fijo para todas las tandas futuras desde 30/12/2026):
- 4:5 (1080x1350): x=82..998, y=90..1240 (110 px libres abajo)
- 9:16 (1080x1920): x=92..940, y=225..1500 (420 px libres abajo, 140 px libres derecha)
- 1:1 (1080x1080): x=80..1000, y=80..1000 (80 px libres en los 4 lados)
- Presupuesto de texto recortado (~50%), cero numeración 01/04, cero párrafos redundantes
- Tipografía mínima estricta en lienzo base 1080 px (Avenir Next)
- Garantía lumínica mean_luma <= 39
- Video MP4 nítido desde PNG sin pérdida (30 fps, libx264, -crf 18, yuv420p, bt709, tv, +faststart)
- Cuadro 0:00 siempre completo, cerrado y legible
"""

import json
import math
import os
import re
import subprocess
import sys
from collections import deque

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()

SITIO_DIR = "/Users/arianawajntraub/Documents/antigravity/elegant-bardeen/sitio"
LOGO_PATH = os.path.join(SITIO_DIR, "images", "fr logo transparente fondo dorado FR escribano fabricio rivas.png")
PORTRAIT_PATH = os.path.join(SITIO_DIR, "images", "fabricio-real-estate.webp")
AUDIO_INS = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "v4_cafe_del_mar_rhodes_sax_instrumental.mp3")
FONT_PATH = "/System/Library/Fonts/Avenir Next.ttc"

PUB_BASE_DIR = os.path.join(SITIO_DIR, "campana", "mobile_first_dic2026")
SCRATCH_BASE_DIR = "/Users/arianawajntraub/.gemini/antigravity/brain/5ec00e20-f0e9-4012-b279-3d38fe4e9254/scratch/mobile_first_dic2026"

# Paleta oficial oscura editorial (mean_luma <= 39)
C_CARBON = (16, 16, 15)         # #10100f
C_BRONZE = (24, 21, 16)         # Bronce oscuro controlado
C_CARD_CARBON = (25, 24, 21)    # Tarjeta sobre carbón
C_CARD_BRONZE = (33, 29, 21)    # Tarjeta sobre bronce
C_GOLD = (196, 173, 122)        # #c4ad7a
C_GOLD_LIGHT = (218, 198, 148)
C_GOLD_LINE = (118, 102, 68)
C_GOLD_HAIR = (78, 69, 49)
C_WHITE = (248, 247, 244)       # #f8f7f4
C_PEARL = (229, 226, 219)       # #e5e2db
C_MUTED = (182, 177, 166)

_LOGO_CACHE = {}
_PORTRAIT_CACHE = {}


def font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    idx_map = {"bold": 0, "demibold": 2, "medium": 5, "regular": 7}
    return ImageFont.truetype(FONT_PATH, size, index=idx_map.get(weight, 7))


def load_logo(target_h: int) -> Image.Image:
    if target_h in _LOGO_CACHE:
        return _LOGO_CACHE[target_h]
    im = Image.open(LOGO_PATH).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    out = im.resize((max(1, int(w * (target_h / h))), target_h), Image.Resampling.LANCZOS)
    _LOGO_CACHE[target_h] = out
    return out


def extract_clean_portrait(target_h: int) -> Image.Image:
    if target_h in _PORTRAIT_CACHE:
        return _PORTRAIT_CACHE[target_h]
    im = Image.open(PORTRAIT_PATH).convert("RGB")
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def is_studio_bg(rgb):
        r, g, b = rgb
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        chroma = max(r, g, b) - min(r, g, b)
        return lum >= 142 and chroma <= 20

    for x in range(w):
        if is_studio_bg(px[x, 0]):
            visited[x] = 1
            q.append((x, 0))
    for y in range(h - 40):
        for x in (0, w - 1):
            if is_studio_bg(px[x, y]):
                idx = y * w + x
                if not visited[idx]:
                    visited[idx] = 1
                    q.append((x, y))

    while q:
        cx, cy = q.popleft()
        bg_mask[cy * w + cx] = 255
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx] and is_studio_bg(px[nx, ny]):
                    visited[nidx] = 1
                    q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            if bg_mask[row + x]:
                apx[x, y] = 0

    alpha_soft = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(radius=2.0))
    fade_top = int(h * 0.76)
    spx = alpha_soft.load()
    for y in range(fade_top, h):
        f = max(0.0, 1.0 - ((y - fade_top) / max(1, h - fade_top)))
        for x in range(w):
            spx[x, y] = int(spx[x, y] * (f ** 1.15))

    rgba = im.convert("RGBA")
    rgba.putalpha(alpha_soft)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    cw, ch = rgba.size
    out = rgba.resize((int(cw * (target_h / ch)), target_h), Image.Resampling.LANCZOS)
    _PORTRAIT_CACHE[target_h] = out
    return out


def make_bg(w: int, h: int, base_rgb: tuple, glow_rgb: tuple, cx_frac: float = 0.5, cy_frac: float = 0.36) -> Image.Image:
    grad = Image.new("L", (w // 4, h // 4), 0)
    gw, gh = grad.size
    gpx = grad.load()
    cx, cy = gw * cx_frac, gh * cy_frac
    max_d = math.hypot(gw * 0.78, gh * 0.78)
    for y in range(gh):
        dy = y - cy
        for x in range(gw):
            d = math.hypot(x - cx, dy) / max_d
            val = max(0.0, min(1.0, 1.0 - d))
            gpx[x, y] = int((val ** 1.4) * 255)
    mask = grad.resize((w, h), Image.Resampling.BILINEAR)
    base = Image.new("RGB", (w, h), base_rgb)
    glow = Image.new("RGB", (w, h), glow_rgb)
    img = Image.composite(glow, base, mask).convert("RGBA")

    wm_h = int(min(w, h) * 0.48)
    wm = load_logo(wm_h)
    r, g, b, a = wm.split()
    wm = Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * 0.032))))
    wx = (w - wm.width) // 2
    wy = (h - wm.height) // 2
    img.alpha_composite(wm, (wx, wy))
    return img


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = []
        for word in words:
            test = " ".join(cur + [word])
            bb = draw.textbbox((0, 0), test, font=fnt)
            if (bb[2] - bb[0]) <= max_w or not cur:
                cur.append(word)
            else:
                lines.append(" ".join(cur))
                cur = [word]
        if cur:
            lines.append(" ".join(cur))
    return lines


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont):
    bb = draw.textbbox((0, 0), text, font=fnt)
    return bb[2] - bb[0], bb[3] - bb[1], bb[0], bb[1]


def draw_tracked(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, fnt: ImageFont.FreeTypeFont, fill, tracking: float = 2.0):
    cur_x = float(x)
    min_x, max_x = cur_x, cur_x
    min_y, max_y = y + 999, y
    for i, ch in enumerate(text):
        bb = draw.textbbox((cur_x, y), ch, font=fnt)
        draw.text((cur_x, y), ch, font=fnt, fill=fill)
        min_x = min(min_x, bb[0])
        max_x = max(max_x, bb[2])
        min_y = min(min_y, bb[1])
        max_y = max(max_y, bb[3])
        adv = draw.textlength(ch, font=fnt)
        cur_x += adv + (tracking if i < len(text) - 1 else 0)
    return (int(min_x), int(min_y), int(max_x), int(max_y))


def tracked_width(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, tracking: float = 2.0) -> float:
    if not text:
        return 0.0
    total = sum(draw.textlength(ch, font=fnt) for ch in text)
    return total + tracking * max(0, len(text) - 1)


def check_box(label: str, box, safe):
    x1, y1, x2, y2 = box
    sx1, sy1, sx2, sy2 = safe
    if x1 < sx1 - 1 or y1 < sy1 - 1 or x2 > sx2 + 1 or y2 > sy2 + 1:
        raise AssertionError(f"SAFE ZONE VIOLATION [{label}]: box={box} outside safe={safe}")


def mean_luma(img: Image.Image) -> float:
    return ImageStat.Stat(img.convert("L")).mean[0]


def lint_piece_texts(piece: dict):
    """Chequeo lingüístico estricto antes de renderizar."""
    lang = piece.get("lang", "ES")
    texts = []
    for k in ("slide1", "slide2", "slide3", "slide4"):
        d = piece[k]
        for fk, fv in d.items():
            if fk == "cards":
                for ct, cb in fv:
                    texts.append((f"{k}.card.t", ct))
                    texts.append((f"{k}.card.b", cb))
            elif isinstance(fv, str):
                texts.append((f"{k}.{fk}", fv))

    forbidden_common = [
        (r"—", "raya em-dash prohibida"),
        (r"\bescrow\b", "escrow prohibido"),
        (r"\barancel(?:es)?\b", "arancel prohibido"),
        (r"\bpdf\b", "PDF prohibido"),
        (r"\bcontador(?:a|es)?\b", "contador prohibido"),
        (r"\bbiling[üu]e\b", "bilingüe prohibido"),
        (r"\benglish[- ]speaking\b", "english speaking prohibido"),
        (r"\burgente\b", "urgente prohibido"),
        (r"\btrabas?\b|\btrabar\b|\bdestrabar\b", "traba/destrabar prohibido"),
        (r"\bextrav[ií]o\b", "extravío prohibido"),
        (r"\bsucesi[oó]n(?:es)?\b", "sucesiones prohibido"),
        (r"mailto:", "mailto prohibido"),
        (r"\b30\s+a[ñn]os\b", "30 años prohibido"),
        (r"\bartower\b", "ARTOWER prohibido en copy promocional"),
        (r"\bs[aá]banas?\b|\btoallas?\b", "sábanas/toallas prohibido"),
        (r"\b(?:0[1-4]\s*/\s*0[1-4]|[1-4]\s*/\s*4)\b", "numeración interna visible prohibida"),
    ]
    forbidden_es = [
        (r"\b(?:ten[eé]s|pod[eé]s|quer[eé]s|escribinos|consultanos|mirá|contactanos|revisá|fijate)\b", "voseo prohibido"),
        (r"\bantes\s+de\s+viajar\b|\bantes\s+del\s+viaje\b", "antes de viajar prohibido"),
        (r"\bsi\s+est[aá]s\s+en\s+otro\s+pa[ií]s\b", "si estás en otro país prohibido"),
        (r"\bqu[eé]\s+(?:llevar|traer|tener\s+a\s+mano)\b|\bten\s+a\s+mano\b", "latiguillo qué llevar/ten a mano prohibido"),
        (r"\bfrena(?:r|s)?\b", "frena prohibido"),
        (r"\bsolo\s+ante\s+ti\b", "solo ante ti prohibido"),
        (r"\b[a-záéíóúñ]{4,}mente\b", "adverbio en -mente prohibido"),
    ]
    forbidden_pt = [
        (r"\b[a-záéíóúãõç]{4,}mente\b", "adverbio en -mente prohibido"),
        (r"\bantes\s+de\s+viajar\b", "antes de viajar prohibido"),
    ]

    for field, txt in texts:
        # Escribano capitalization
        if re.search(r"\bescribano\b", txt):
            raise AssertionError(f"LINT [{piece['short_id']} {field}]: 'escribano' en minúscula en: {txt}")
        for pat, msg in forbidden_common:
            if re.search(pat, txt, flags=re.I):
                raise AssertionError(f"LINT [{piece['short_id']} {field}]: {msg} en: {txt}")
        checks = forbidden_es if lang == "ES" else forbidden_pt
        for pat, msg in checks:
            if re.search(pat, txt, flags=re.I):
                raise AssertionError(f"LINT [{piece['short_id']} {field}]: {msg} en: {txt}")


def get_spec(fmt: str):
    if fmt == "4:5":
        return {
            "w": 1080, "h": 1350,
            "safe": (82, 90, 998, 1240),
            "eyebrow_sz": 27, "eyebrow_track": 3.0,
            "hero_sz": 96, "title_sz": 64, "title_inner_sz": 64,
            "sub_sz": 36,
            "card_h": 240, "card_gap": 44, "card_pad_x": 46,
            "card_title_sz": 42, "card_body_sz": 34,
            "cta_sz": 44, "pill_sz": 42, "pill_h": 96, "pill_w": 710,
            "foot_sz": 27, "subfoot_sz": 26,
            "logo_cover": 66, "logo_inner": 48, "logo_close": 58,
            "portrait_h": 685,
            "head_pad_top": 18, "foot_pad_bottom": 18,
            "bar_w": 110,
        }
    elif fmt == "9:16":
        return {
            "w": 1080, "h": 1920,
            "safe": (92, 225, 940, 1500),
            "eyebrow_sz": 30, "eyebrow_track": 2.4,
            "hero_sz": 106, "title_sz": 72, "title_inner_sz": 70,
            "sub_sz": 40,
            "card_h": 272, "card_gap": 52, "card_pad_x": 44,
            "card_title_sz": 46, "card_body_sz": 36,
            "cta_sz": 48, "pill_sz": 44, "pill_h": 102, "pill_w": 740,
            "foot_sz": 28, "subfoot_sz": 26,
            "logo_cover": 70, "logo_inner": 50, "logo_close": 62,
            "portrait_h": 760,
            "head_pad_top": 20, "foot_pad_bottom": 20,
            "bar_w": 116,
        }
    else:  # 1:1
        return {
            "w": 1080, "h": 1080,
            "safe": (80, 80, 1000, 1000),
            "eyebrow_sz": 26, "eyebrow_track": 2.5,
            "hero_sz": 82, "title_sz": 60, "title_inner_sz": 58,
            "sub_sz": 34,
            "card_h": 212, "card_gap": 32, "card_pad_x": 40,
            "card_title_sz": 38, "card_body_sz": 32,
            "cta_sz": 38, "pill_sz": 36, "pill_h": 84, "pill_w": 660,
            "foot_sz": 24, "subfoot_sz": 23,
            "logo_cover": 58, "logo_inner": 44, "logo_close": 52,
            "portrait_h": 430,
            "head_pad_top": 12, "foot_pad_bottom": 12,
            "bar_w": 96,
        }


def render_cover(fmt: str, data: dict) -> Image.Image:
    s = get_spec(fmt)
    sx1, sy1, sx2, sy2 = s["safe"]
    sw = sx2 - sx1
    img = make_bg(s["w"], s["h"], C_CARBON, (26, 23, 18), cx_frac=0.45, cy_frac=0.38)
    d = ImageDraw.Draw(img)

    logo = load_logo(s["logo_cover"])
    ly = sy1 + s["head_pad_top"]
    img.alpha_composite(logo, (sx1, ly))
    check_box("cover.logo", (sx1, ly, sx1 + logo.width, ly + logo.height), s["safe"])

    div_x = sx1 + logo.width + 26
    d.line([(div_x, ly + 8), (div_x, ly + logo.height - 8)], fill=C_GOLD_LINE, width=2)

    eb_fnt = font(s["eyebrow_sz"], "demibold")
    eb_text = data["eyebrow"].upper()
    eb_w = tracked_width(d, eb_text, eb_fnt, s["eyebrow_track"])
    eb_track = s["eyebrow_track"]
    if div_x + 24 + eb_w > sx2:
        eb_track = 1.0
    _, eb_h, _, eb_top = text_size(d, eb_text, eb_fnt)
    eb_y = ly + (logo.height - eb_h) // 2 - eb_top
    eb_box = draw_tracked(d, div_x + 24, eb_y, eb_text, eb_fnt, C_GOLD, tracking=eb_track)
    check_box("cover.eyebrow", eb_box, s["safe"])

    top_rule_y = ly + logo.height + 28
    d.line([(sx1, top_rule_y), (sx2, top_rule_y)], fill=C_GOLD_HAIR, width=2)

    foot_fnt = font(s["foot_sz"], "medium")
    foot_text = data["footer_full"]
    fw, fh, fx0, fy0 = text_size(d, foot_text, foot_fnt)
    foot_y = sy2 - s["foot_pad_bottom"] - fh - fy0
    foot_rule_y = sy2 - s["foot_pad_bottom"] - fh - 30
    d.line([(sx1, foot_rule_y), (sx2, foot_rule_y)], fill=C_GOLD_HAIR, width=2)
    fbox = d.textbbox((sx1, foot_y), foot_text, font=foot_fnt)
    d.text((sx1, foot_y), foot_text, font=foot_fnt, fill=C_PEARL)
    check_box("cover.footer", fbox, s["safe"])

    hero_fnt = font(s["hero_sz"], "bold")
    title_fnt = font(s["title_sz"], "demibold")
    sub_fnt = font(s["sub_sz"], "regular")

    hero_text = data["hero"]
    title_lines = wrap_lines(d, data["title"], title_fnt, sw - 12)
    sub_lines = wrap_lines(d, data["subtitle"], sub_fnt, sw - 20)

    _, hh, _, htop = text_size(d, hero_text, hero_fnt)
    t_lh = int(s["title_sz"] * 1.18)
    s_lh = int(s["sub_sz"] * 1.32)

    gap_hb = 34
    gap_bt = 40
    gap_ts = 36
    total_h = hh + gap_hb + 4 + gap_bt + len(title_lines) * t_lh + gap_ts + len(sub_lines) * s_lh
    avail_top = top_rule_y + 24
    avail_bot = foot_rule_y - 24
    cur_y = avail_top + (avail_bot - avail_top - total_h) // 2

    hb = d.textbbox((sx1, cur_y - htop), hero_text, font=hero_fnt)
    d.text((sx1, cur_y - htop), hero_text, font=hero_fnt, fill=C_GOLD)
    check_box("cover.hero", hb, s["safe"])
    cur_y += hh + gap_hb

    d.rectangle([sx1, cur_y, sx1 + s["bar_w"], cur_y + 4], fill=C_GOLD)
    cur_y += 4 + gap_bt

    for i, ln in enumerate(title_lines):
        lb0 = d.textbbox((sx1, cur_y), ln, font=title_fnt)
        dx = sx1 + (sx1 - lb0[0]) if lb0[0] < sx1 else sx1
        lb = d.textbbox((dx, cur_y), ln, font=title_fnt)
        d.text((dx, cur_y), ln, font=title_fnt, fill=C_WHITE)
        check_box(f"cover.title.{i}", lb, s["safe"])
        cur_y += t_lh
    cur_y += gap_ts

    for i, ln in enumerate(sub_lines):
        lb0 = d.textbbox((sx1, cur_y), ln, font=sub_fnt)
        dx = sx1 + (sx1 - lb0[0]) if lb0[0] < sx1 else sx1
        lb = d.textbbox((dx, cur_y), ln, font=sub_fnt)
        d.text((dx, cur_y), ln, font=sub_fnt, fill=C_PEARL)
        check_box(f"cover.sub.{i}", lb, s["safe"])
        cur_y += s_lh

    return img.convert("RGB")


def render_cards_slide(fmt: str, data: dict, use_bronze: bool) -> Image.Image:
    s = get_spec(fmt)
    sx1, sy1, sx2, sy2 = s["safe"]
    sw = sx2 - sx1
    base = C_BRONZE if use_bronze else C_CARBON
    glow = (36, 31, 22) if use_bronze else (26, 23, 18)
    card_fill = C_CARD_BRONZE if use_bronze else C_CARD_CARBON
    img = make_bg(s["w"], s["h"], base, glow, cx_frac=0.52, cy_frac=0.55)
    d = ImageDraw.Draw(img)

    logo = load_logo(s["logo_inner"])
    ly = sy1 + s["head_pad_top"]
    img.alpha_composite(logo, (sx1, ly))
    check_box("inner.logo", (sx1, ly, sx1 + logo.width, ly + logo.height), s["safe"])

    div_x = sx1 + logo.width + 22
    d.line([(div_x, ly + 8), (div_x, ly + logo.height - 8)], fill=C_GOLD_LINE, width=2)

    eb_fnt = font(s["eyebrow_sz"], "demibold")
    eb_text = data["eyebrow"].upper()
    eb_track = s["eyebrow_track"]
    if div_x + 22 + tracked_width(d, eb_text, eb_fnt, eb_track) > sx2:
        eb_track = 1.0
    _, eb_h, _, eb_top = text_size(d, eb_text, eb_fnt)
    eb_y = ly + (logo.height - eb_h) // 2 - eb_top
    eb_box = draw_tracked(d, div_x + 22, eb_y, eb_text, eb_fnt, C_GOLD, tracking=eb_track)
    check_box("inner.eyebrow", eb_box, s["safe"])

    top_rule_y = ly + logo.height + 24
    d.line([(sx1, top_rule_y), (sx2, top_rule_y)], fill=C_GOLD_HAIR, width=2)

    foot_fnt = font(s["foot_sz"], "regular")
    foot_text = data["footer_short"]
    _, fh, _, fy0 = text_size(d, foot_text, foot_fnt)
    foot_y = sy2 - s["foot_pad_bottom"] - fh - fy0
    foot_rule_y = sy2 - s["foot_pad_bottom"] - fh - 28
    d.line([(sx1, foot_rule_y), (sx2, foot_rule_y)], fill=C_GOLD_HAIR, width=2)
    fbox = d.textbbox((sx1, foot_y), foot_text, font=foot_fnt)
    d.text((sx1, foot_y), foot_text, font=foot_fnt, fill=C_MUTED)
    check_box("inner.footer", fbox, s["safe"])

    title_fnt = font(s["title_inner_sz"], "demibold")
    title_lines = wrap_lines(d, data["title"], title_fnt, sw - 10)
    t_lh = int(s["title_inner_sz"] * 1.16)
    ct_fnt = font(s["card_title_sz"], "demibold")
    cb_fnt = font(s["card_body_sz"], "regular")

    gap_tb = 28
    gap_bc = 54
    total_h = len(title_lines) * t_lh + gap_tb + 4 + gap_bc + 2 * s["card_h"] + s["card_gap"]
    avail_top = top_rule_y + 24
    avail_bot = foot_rule_y - 24
    cur_y = avail_top + (avail_bot - avail_top - total_h) // 2

    for i, ln in enumerate(title_lines):
        lb0 = d.textbbox((sx1, cur_y), ln, font=title_fnt)
        dx = sx1 + (sx1 - lb0[0]) if lb0[0] < sx1 else sx1
        lb = d.textbbox((dx, cur_y), ln, font=title_fnt)
        d.text((dx, cur_y), ln, font=title_fnt, fill=C_WHITE)
        check_box(f"inner.title.{i}", lb, s["safe"])
        cur_y += t_lh
    cur_y += gap_tb

    d.rectangle([sx1, cur_y, sx1 + s["bar_w"], cur_y + 4], fill=C_GOLD)
    cur_y += 4 + gap_bc

    for idx, (c_title, c_body) in enumerate(data["cards"]):
        cy1 = cur_y
        cy2 = cur_y + s["card_h"]
        check_box(f"inner.card.{idx}", (sx1, cy1, sx2, cy2), s["safe"])

        d.rounded_rectangle([sx1, cy1, sx2, cy2], radius=14, fill=card_fill, outline=C_GOLD_LINE, width=2)

        tx1 = sx1 + s["card_pad_x"] + 20
        inner_w = sx2 - tx1 - s["card_pad_x"]

        ct_lines = wrap_lines(d, c_title, ct_fnt, inner_w)
        cb_lines = wrap_lines(d, c_body, cb_fnt, inner_w)
        ct_lh = int(s["card_title_sz"] * 1.18)
        cb_lh = int(s["card_body_sz"] * 1.28)
        gap_tb_card = 16
        block_h = len(ct_lines) * ct_lh + gap_tb_card + len(cb_lines) * cb_lh
        ty = cy1 + (s["card_h"] - block_h) // 2

        bar_x = sx1 + 32
        d.rectangle([bar_x, ty + 4, bar_x + 5, ty + block_h - 6], fill=C_GOLD)

        for j, ln in enumerate(ct_lines):
            bb = d.textbbox((tx1, ty), ln, font=ct_fnt)
            d.text((tx1, ty), ln, font=ct_fnt, fill=C_GOLD_LIGHT)
            check_box(f"inner.card.{idx}.t.{j}", bb, (sx1, cy1, sx2, cy2))
            ty += ct_lh
        ty += gap_tb_card
        for j, ln in enumerate(cb_lines):
            bb = d.textbbox((tx1, ty), ln, font=cb_fnt)
            d.text((tx1, ty), ln, font=cb_fnt, fill=C_WHITE)
            check_box(f"inner.card.{idx}.b.{j}", bb, (sx1, cy1, sx2, cy2))
            ty += cb_lh

        cur_y = cy2 + s["card_gap"]

    return img.convert("RGB")


def render_close(fmt: str, data: dict) -> Image.Image:
    s = get_spec(fmt)
    sx1, sy1, sx2, sy2 = s["safe"]
    cx = (sx1 + sx2) // 2
    sw = sx2 - sx1
    img = make_bg(s["w"], s["h"], C_BRONZE, (33, 28, 20), cx_frac=cx / s["w"], cy_frac=0.36)
    d = ImageDraw.Draw(img)

    logo = load_logo(s["logo_close"])
    ly = sy1 + s["head_pad_top"]
    lx = cx - logo.width // 2
    img.alpha_composite(logo, (lx, ly))
    check_box("close.logo", (lx, ly, lx + logo.width, ly + logo.height), s["safe"])

    sig_fnt = font(s["foot_sz"], "medium")
    sub_fnt = font(s["subfoot_sz"], "regular")
    sig_text = data["footer_full"]
    sub_text = data["sub_footer"]

    sig_w, sig_h, _, sig_top = text_size(d, sig_text, sig_fnt)
    sub_w, sub_h, _, sub_top = text_size(d, sub_text, sub_fnt)

    sub_y = sy2 - s["foot_pad_bottom"] - sub_h - sub_top
    sig_y = sub_y + sub_top - 12 - sig_h - sig_top
    foot_rule_y = sig_y + sig_top - 24

    d.line([(sx1, foot_rule_y), (sx2, foot_rule_y)], fill=C_GOLD_HAIR, width=2)
    b1 = d.textbbox((cx - sig_w // 2, sig_y), sig_text, font=sig_fnt)
    d.text((cx - sig_w // 2, sig_y), sig_text, font=sig_fnt, fill=C_PEARL)
    check_box("close.sig", b1, s["safe"])

    b2 = d.textbbox((cx - sub_w // 2, sub_y), sub_text, font=sub_fnt)
    d.text((cx - sub_w // 2, sub_y), sub_text, font=sub_fnt, fill=C_MUTED)
    check_box("close.subfoot", b2, s["safe"])

    pill_fnt = font(s["pill_sz"], "demibold")
    cta_fnt = font(s["cta_sz"], "demibold")
    pill_text = data["cta_pill"]
    pw_txt, ph_txt, _, p_top = text_size(d, pill_text, pill_fnt)
    pill_w = min(sw, max(s["pill_w"], pw_txt + 78))
    pill_h = s["pill_h"]
    pill_y2 = foot_rule_y - 38
    pill_y1 = pill_y2 - pill_h
    pill_x1 = cx - pill_w // 2
    pill_x2 = pill_x1 + pill_w

    d.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=pill_h // 2, fill=(38, 32, 22), outline=C_GOLD, width=3)
    check_box("close.pill", (pill_x1, pill_y1, pill_x2, pill_y2), s["safe"])
    ptx = cx - pw_txt // 2
    pty = pill_y1 + (pill_h - ph_txt) // 2 - p_top
    d.text((ptx, pty), pill_text, font=pill_fnt, fill=C_GOLD_LIGHT)

    cta_lines = wrap_lines(d, data["cta_title"], cta_fnt, sw - 20)
    cta_lh = int(s["cta_sz"] * 1.18)
    cta_y = pill_y1 - 30 - len(cta_lines) * cta_lh
    for i, ln in enumerate(cta_lines):
        lw, _, _, _ = text_size(d, ln, cta_fnt)
        bb = d.textbbox((cx - lw // 2, cta_y), ln, font=cta_fnt)
        d.text((cx - lw // 2, cta_y), ln, font=cta_fnt, fill=C_WHITE)
        check_box(f"close.cta.{i}", bb, s["safe"])
        cta_y += cta_lh

    avail_p_top = ly + logo.height + 16
    avail_p_bot = (pill_y1 - 30 - len(cta_lines) * cta_lh) - 18
    max_ph = min(s["portrait_h"], avail_p_bot - avail_p_top)
    portrait = extract_clean_portrait(target_h=max(260, max_ph))
    px = cx - portrait.width // 2
    py = avail_p_bot - portrait.height
    img.alpha_composite(portrait, (px, py))
    d.line([(cx - 48, avail_p_bot + 2), (cx + 48, avail_p_bot + 2)], fill=C_GOLD, width=3)

    return img.convert("RGB")


def encode_mp4_from_pngs(png_paths, out_mp4: str, audio_path: str, hold_sec: float = 4.25, fade_sec: float = 0.35):
    n = len(png_paths)
    total_dur = n * hold_sec - (n - 1) * fade_sec

    inputs = []
    for p in png_paths:
        inputs += ["-loop", "1", "-t", f"{hold_sec:.3f}", "-framerate", "30", "-i", p]
    inputs += ["-i", audio_path]

    fc_parts = []
    for i in range(n):
        fc_parts.append(f"[{i}:v]scale=1080:1920,setsar=1,format=yuv420p[v{i}]")

    prev = "v0"
    offset = hold_sec - fade_sec
    for i in range(1, n):
        nxt = f"vx{i}" if i < n - 1 else "vout"
        fc_parts.append(f"[{prev}][v{i}]xfade=transition=fade:duration={fade_sec:.3f}:offset={offset:.3f}[{nxt}]")
        prev = nxt
        offset += (hold_sec - fade_sec)

    fade_out_st = max(0.5, total_dur - 1.8)
    fc_parts.append(
        f"[{n}:a]atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.45,afade=t=out:st={fade_out_st:.3f}:d=1.8[aout]"
    )
    filter_complex = ";".join(fc_parts)

    cmd = [
        FFMPEG_BIN, "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[vout]", "-map", "[aout]",
        "-r", "30",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-maxrate", "6M", "-bufsize", "12M",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        "-t", f"{total_dur:.3f}",
        out_mp4,
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg falló:\n{res.stderr}")
    return total_dur


def extract_frame(mp4_path: str, ts: float, out_png: str):
    cmd = [FFMPEG_BIN, "-y", "-ss", f"{ts:.2f}", "-i", mp4_path, "-frames:v", "1", out_png]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Error extrayendo frame {ts}s:\n{res.stderr}")


PIECES = [
    {
        "id": "b6dd896e-c348-4547-84d9-566f68c70ad4",
        "short_id": "b6dd896e",
        "fecha": "2026-12-30",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 1 · Compraventa Inmobiliaria en Uruguay × Due Diligence de Títulos",
        "carteles": [
            "Antes de comprar, tu Escribano cuida tu inversión.",
            "Títulos, registros, planos, BPS, impuestos y gastos al día.",
            "Coordinación a distancia por WhatsApp y Escribano independiente.",
            "Consulta antes de entregar fondos: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Real Estate · PDE",
            "hero": "Tu seña",
            "title": "Antes de comprar,\ntu Escribano cuida\ntu inversión",
            "subtitle": "Respaldo notarial independiente\nen Punta del Este y Maldonado.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Control previo",
            "title": "Lo que se verifica",
            "cards": [
                ("Títulos y registros", "Titularidad real y situación libre de embargos."),
                ("Obras y tributos", "Planos, BPS, impuestos y gastos al día."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Atención directa",
            "title": "Cómo coordinas tu compra",
            "cards": [
                ("Coordinación a distancia", "Revisamos todo por WhatsApp antes de firmar."),
                ("Tu Escribano independiente", "Tus intereses resguardados en cada paso."),
            ],
            "footer_short": "Emisión en Uruguay · ES / EN / PT",
        },
        "slide4": {
            "cta_title": "Consulta antes de entregar fondos",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "1a1a3e97-6831-4faf-a799-33f2c436beac",
        "short_id": "1a1a3e97",
        "fecha": "2026-12-31",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 4 · Certificados Notariales de Ingresos, Migraciones, Automotores (SUCIVE) y Sociedades (SAS)",
        "carteles": [
            "Declaración jurada con certificación notarial en Uruguay.",
            "Tú declaras bajo tu responsabilidad; el Escribano verifica identidad y firma.",
            "Revisamos el texto exigido y tu documentación antes de firmar.",
            "Revisa tu requisito por WhatsApp: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Firma certificada",
            "hero": "Tu firma",
            "title": "Declaración jurada\ncon certificación\nnotarial en Uruguay",
            "subtitle": "Qué declaras tú y qué certifica\ntu Escribano Público en Punta del Este.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Alcance claro",
            "title": "Dos partes en un acto",
            "cards": [
                ("Tu declaración", "Afirmas hechos y datos bajo tu responsabilidad."),
                ("La certificación", "El Escribano verifica tu identidad y firma."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Revisión previa",
            "title": "Antes de coordinar la firma",
            "cards": [
                ("Texto exigido", "Revisamos por WhatsApp qué solicita la entidad."),
                ("Respaldo listo", "Confirmamos tu documentación antes de firmar."),
            ],
            "footer_short": "Atención directa · Coordinación a distancia",
        },
        "slide4": {
            "cta_title": "Revisa tu requisito por WhatsApp",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "860aae86-d940-4ac7-ba99-b6da8d83b25a",
        "short_id": "860aae86",
        "fecha": "2027-01-01",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 1 · Compraventa Inmobiliaria en Uruguay × Due Diligence de Títulos",
        "carteles": [
            "Tu compra empieza antes de firmar el boleto de reserva.",
            "Custodia de tu seña, precio y plazos claros para llegar a escritura.",
            "Revisión del borrador y antecedentes del bien antes de firmar.",
            "Envía tu borrador antes de firmar: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Real Estate · PDE",
            "hero": "Tu reserva",
            "title": "Tu compra empieza\nantes de firmar el\nboleto de reserva",
            "subtitle": "El primer documento define tu seña,\nel precio y tus plazos en Uruguay.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Qué está en juego",
            "title": "Lo que define ese acuerdo",
            "cards": [
                ("Custodia de tu seña", "Dónde queda resguardada hasta escriturar."),
                ("Precio y plazos", "Fechas claras para llegar seguro a la escritura."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Resguardo previo",
            "title": "Antes de asumir compromiso",
            "cards": [
                ("Revisión del borrador", "Analizamos cada cláusula antes de tu firma."),
                ("Antecedentes del bien", "Tu Escribano independiente cuida tu compra."),
            ],
            "footer_short": "Atención directa · Coordinación a distancia",
        },
        "slide4": {
            "cta_title": "Envía tu borrador antes de firmar",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "2051f7e7-4e94-414b-9bcd-3d7483f5f87d",
        "short_id": "2051f7e7",
        "fecha": "2027-01-02",
        "lang": "PT",
        "has_story": True,
        "categoria_tema": "Rubro 2 · Inversión Extranjera y Operatoria a Distancia × Poderes y Apostilla",
        "carteles": [
            "Precisa de Cartório em Punta del Este na sua viagem?",
            "Firma no mesmo dia, autorização de menor, procurações e locação.",
            "Certidão notarial de renda para DNM, bancos e veículos no Uruguai.",
            "Envie seu documento pelo WhatsApp: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Brasileiros · PDE",
            "hero": "No mesmo dia",
            "title": "Precisa de Cartório\nem Punta del Este\nna sua viagem?",
            "subtitle": "No Uruguai, o Escribano Público atua como\nTabelião. Atendimento em português.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Atos frequentes",
            "title": "Documentos e família",
            "cards": [
                ("Firma no mesmo dia", "Conferência prévia e retorno pelo WhatsApp."),
                ("Viagem e locação", "Autorização de menor, procuração e aluguel."),
            ],
            "footer_short": "Atendimento em português · WhatsApp",
        },
        "slide3": {
            "eyebrow": "Residência e bens",
            "title": "Migração, bancos e veículos",
            "cards": [
                ("Renda e Migração", "Certidão notarial de renda para DNM e bancos."),
                ("Veículos no Uruguai", "Carta poder e transferência veicular segura."),
            ],
            "footer_short": "Punta del Este e Maldonado · Uruguai",
        },
        "slide4": {
            "cta_title": "Envie seu documento pelo WhatsApp",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Link na bio · Punta del Este",
        },
    },
    {
        "id": "939a70cb-3751-47c4-b99b-1db65193b8d5",
        "short_id": "939a70cb",
        "fecha": "2027-01-04",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 4 · Certificados Notariales de Ingresos, Migraciones, Automotores (SUCIVE) y Sociedades (SAS)",
        "carteles": [
            "¿Tu banco pide justificar el origen de tus fondos?",
            "Cuentas, giros del exterior y normas del BCU sin demoras.",
            "Confirmamos el pedido del banco y validamos tu respaldo documental.",
            "Envía la solicitud de tu banco: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Bancos · Uruguay",
            "hero": "Tus fondos",
            "title": "¿Tu banco pide\njustificar el origen\nde tus fondos?",
            "subtitle": "Certificación notarial de ingresos\npara cuentas, transferencias e inversiones.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Respaldo bancario",
            "title": "Cuándo la exige el banco",
            "cards": [
                ("Cuentas y giros", "Al abrir cuenta o recibir transferencias del exterior."),
                ("Normas del BCU", "Debida diligencia para evitar demoras."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Cómo avanzas",
            "title": "Qué revisamos por WhatsApp",
            "cards": [
                ("Requisito del banco", "Confirmamos el pedido exacto de tu entidad."),
                ("Respaldo documental", "Validamos contratos, extractos y dividendos."),
            ],
            "footer_short": "Atención directa · Coordinación a distancia",
        },
        "slide4": {
            "cta_title": "Envía la solicitud de tu banco",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "122ab8b4-840f-4671-9cd6-b28072dc802d",
        "short_id": "122ab8b4",
        "fecha": "2027-01-06",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 4 · Certificados Notariales de Ingresos, Migraciones, Automotores (SUCIVE) y Sociedades (SAS)",
        "carteles": [
            "¿Carta poder o poder amplio para tu vehículo?",
            "Carta poder para circular y SUCIVE; poder con facultades para vender.",
            "Envía foto de libreta DIV, cédula vigente y datos del autorizado.",
            "Consulta tu trámite vehicular: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Automotores · Maldonado",
            "hero": "Tu vehículo",
            "title": "¿Carta poder o\npoder amplio para\ntu vehículo?",
            "subtitle": "Cada trámite vehicular exige un\ninstrumento notarial específico en Uruguay.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Alcance exacto",
            "title": "Qué habilita cada documento",
            "cards": [
                ("Carta poder", "Habilita para circular y gestionar ante SUCIVE."),
                ("Poder con facultades", "Requerido para vender o transferir el vehículo."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Coordinación ágil",
            "title": "Qué enviarnos por WhatsApp",
            "cards": [
                ("Datos del vehículo", "Foto de la libreta DIV y cédula vigente."),
                ("Persona autorizada", "Confirmamos el alcance exacto antes de firmar."),
            ],
            "footer_short": "Atención directa · Firma a coordinar",
        },
        "slide4": {
            "cta_title": "Consulta tu trámite vehicular",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "a153c4d7-d6ef-4e47-a1db-d9a3ee065d25",
        "short_id": "a153c4d7",
        "fecha": "2027-01-07",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 4 · Certificados Notariales de Ingresos, Migraciones, Automotores (SUCIVE) y Sociedades (SAS)",
        "carteles": [
            "¿Tramitas tu residencia legal en Uruguay?",
            "Certificado notarial de ingresos para Migración y apertura bancaria.",
            "Revisamos contratos, balances y comprobantes con emisión en Uruguay.",
            "Coordina tus requisitos por WhatsApp: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Residencia · Uruguay",
            "hero": "Tu turno",
            "title": "¿Tramitas tu\nresidencia legal\nen Uruguay?",
            "subtitle": "Certificado notarial de ingresos para\nMigración y apertura bancaria.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Ante Migración",
            "title": "Lo que acredita tu certificado",
            "cards": [
                ("Medios de vida", "Origen y monto real de tus ingresos."),
                ("Validez oficial", "Instrumento oficial para tu expediente."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Revisión previa",
            "title": "Cómo preparamos tu expediente",
            "cards": [
                ("Respaldo en orden", "Revisamos contratos, balances y comprobantes."),
                ("Entrega acordada", "Emisión local y coordinación por WhatsApp."),
            ],
            "footer_short": "Atención directa · ES / EN / PT",
        },
        "slide4": {
            "cta_title": "Coordina tus requisitos por WhatsApp",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "03ba9569-238a-4b6e-aead-232a6e0635a2",
        "short_id": "03ba9569",
        "fecha": "2027-01-08",
        "lang": "ES",
        "has_story": False,
        "categoria_tema": "Rubro 4 · Certificados Notariales de Ingresos, Migraciones, Automotores (SUCIVE) y Sociedades (SAS)",
        "carteles": [
            "¿Habilitación o renovación ante INAC en Maldonado?",
            "Vigencia de tu sociedad y contrato o título del local.",
            "Confirmamos formularios y declaraciones antes de coordinar firma.",
            "Envía tu consulta por WhatsApp: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Comercios · Maldonado",
            "hero": "Tu comercio",
            "title": "¿Habilitación o\nrenovación ante\nINAC en Maldonado?",
            "subtitle": "Certificación notarial para carnicerías,\nfiambrerías y comercios del rubro.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Expediente al día",
            "title": "Qué constata el Escribano",
            "cards": [
                ("Sociedad vigente", "Personería jurídica y vigencia de tu empresa."),
                ("Uso del local", "Contrato certificado o título vigente."),
            ],
            "footer_short": "Punta del Este y Maldonado",
        },
        "slide3": {
            "eyebrow": "Sin demoras",
            "title": "Primero el requisito oficial",
            "cards": [
                ("Revisión previa", "Confirmamos recaudos antes de coordinar firma."),
                ("Atención directa", "Coordinamos fecha y firma por WhatsApp."),
            ],
            "footer_short": "Emisión en Uruguay · Maldonado",
        },
        "slide4": {
            "cta_title": "Envía tu consulta por WhatsApp",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Enlace en bio · Punta del Este",
        },
    },
    {
        "id": "cbe7eceb-87e1-4870-a583-5045a6e5d792",
        "short_id": "cbe7eceb",
        "fecha": "2027-01-09",
        "lang": "PT",
        "has_story": True,
        "categoria_tema": "Rubro 1 · Compraventa Inmobiliaria en Uruguay × Due Diligence de Títulos",
        "carteles": [
            "Comprando imóvel em Punta del Este? Proteja seu sinal.",
            "Custódia notarial do sinal e estudo completo de títulos.",
            "Procuração assinada no Uruguai dispensa Apostila de Haia e tradução.",
            "Revise sua reserva pelo WhatsApp: +598 99 431 185.",
        ],
        "slide1": {
            "eyebrow": "Imóveis · Uruguai",
            "hero": "Seu sinal",
            "title": "Comprando imóvel\nem Punta del Este?\nProteja seu sinal",
            "subtitle": "O Escribano Público atua pelo comprador\ndesde a reserva até a escritura.",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
        },
        "slide2": {
            "eyebrow": "Antes de assinar",
            "title": "Segurança em cada etapa",
            "cards": [
                ("Custódia do sinal", "Revisão da reserva e guarda notarial do valor."),
                ("Estudo de títulos", "Registros, impostos em Maldonado e regularidade."),
            ],
            "footer_short": "Atendimento em português · WhatsApp",
        },
        "slide3": {
            "eyebrow": "Volta ao Brasil",
            "title": "Procuração assinada no Uruguai",
            "cards": [
                ("Menos burocracia", "Dispensa cartório brasileiro e Apostila de Haia."),
                ("Já em espanhol", "Sem tradução pública para fechar a escritura."),
            ],
            "footer_short": "Punta del Este e Maldonado · Uruguai",
        },
        "slide4": {
            "cta_title": "Revise sua reserva pelo WhatsApp",
            "cta_pill": "WhatsApp +598 99 431 185",
            "footer_full": "Fabricio Rivas · Escribano Público · SCJ 17058/5",
            "sub_footer": "Link na bio · Punta del Este",
        },
    },
]


def render_piece(piece: dict):
    lint_piece_texts(piece)
    sid = piece["short_id"]
    pub_dir = os.path.join(PUB_BASE_DIR, sid)
    scr_dir = os.path.join(SCRATCH_BASE_DIR, sid)
    os.makedirs(pub_dir, exist_ok=True)
    os.makedirs(scr_dir, exist_ok=True)

    report = {
        "id": piece["id"],
        "short_id": sid,
        "fecha": piece["fecha"],
        "lang": piece["lang"],
        "has_story": piece["has_story"],
        "luma": {},
        "files": {},
    }

    # 1. Render 4:5 Feed (lossless PNG in scratch, JPG q=94 in pub_dir)
    for idx, fn in enumerate([
        lambda: render_cover("4:5", piece["slide1"]),
        lambda: render_cards_slide("4:5", piece["slide2"], use_bronze=True),
        lambda: render_cards_slide("4:5", piece["slide3"], use_bronze=False),
        lambda: render_close("4:5", piece["slide4"]),
    ]):
        im = fn()
        lum = mean_luma(im)
        assert lum <= 39.0, f"[{sid}] feed_{idx} mean_luma {lum:.2f} > 39"
        png_p = os.path.join(scr_dir, f"feed_{idx}.png")
        jpg_p = os.path.join(pub_dir, f"{idx}.jpg")
        im.save(png_p, "PNG")
        im.save(jpg_p, "JPEG", quality=94, optimize=True)
        report["luma"][f"feed_{idx}"] = round(lum, 2)
        report["files"][f"feed_{idx}"] = jpg_p

    # 2. Render 9:16 Reel lossless PNGs in scratch
    reel_pngs = []
    for idx, fn in enumerate([
        lambda: render_cover("9:16", piece["slide1"]),
        lambda: render_cards_slide("9:16", piece["slide2"], use_bronze=True),
        lambda: render_cards_slide("9:16", piece["slide3"], use_bronze=False),
        lambda: render_close("9:16", piece["slide4"]),
    ]):
        im = fn()
        lum = mean_luma(im)
        assert lum <= 39.0, f"[{sid}] reel_{idx} mean_luma {lum:.2f} > 39"
        png_p = os.path.join(scr_dir, f"reel_{idx}.png")
        im.save(png_p, "PNG")
        reel_pngs.append(png_p)
        report["luma"][f"reel_{idx}"] = round(lum, 2)
        report["files"][f"reel_{idx}"] = png_p
        if idx == 0 and piece["has_story"]:
            story_p = os.path.join(pub_dir, "story.jpg")
            im.save(story_p, "JPEG", quality=94, optimize=True)
            report["files"]["story"] = story_p

    # 3. Encode crisp MP4 strictly from lossless PNGs (AUDIO_INS 100% instrumental for ES & PT)
    out_mp4 = os.path.join(pub_dir, "reel.mp4")
    dur = encode_mp4_from_pngs(reel_pngs, out_mp4, AUDIO_INS, hold_sec=4.25, fade_sec=0.35)
    sz = os.path.getsize(out_mp4)
    report["mp4"] = {"path": out_mp4, "duration": round(dur, 2), "bytes": sz}

    # 4. Extract real verification frames from encoded MP4
    for label, ts in [("mp4_frame_0s.png", 0.0), ("mp4_frame_mid.png", 6.0)]:
        extract_frame(out_mp4, ts, os.path.join(scr_dir, label))

    with open(os.path.join(scr_dir, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    max_lum = max(report["luma"].values())
    print(f"[OK] {piece['fecha']} | {sid} ({piece['lang']}) | max_luma={max_lum:.2f} | mp4={dur:.2f}s ({sz:,} B) | story={piece['has_story']}")
    return report


def main():
    targets = set(sys.argv[1:])
    selected = [p for p in PIECES if not targets or p["short_id"] in targets]
    if not selected:
        print("Ninguna pieza coincide con los IDs indicados.", file=sys.stderr)
        sys.exit(1)

    os.makedirs(PUB_BASE_DIR, exist_ok=True)
    os.makedirs(SCRATCH_BASE_DIR, exist_ok=True)

    summary = []
    for p in selected:
        summary.append(render_piece(p))

    sum_path = os.path.join(SCRATCH_BASE_DIR, "batch_summary.json")
    with open(sum_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\nTOTAL RENDERIZADAS: {len(summary)} piezas. Resumen en {sum_path}")


if __name__ == "__main__":
    main()
