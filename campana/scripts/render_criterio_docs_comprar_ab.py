#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial del Pack A/B de Redes (Criterio Notarial · Compra de Propiedad):
- Pieza 1 (angulo4 · Miércoles 2026-12-16): Qué revisa tu Escribano en los documentos antes de comprar propiedad en Punta del Este
- Pieza 2 (angulo3 · Jueves 2026-12-17): Del borrador de reserva a la escritura: qué documentos respaldan tu compra en Punta del Este

Cumple con `sitio/campana/SISTEMA_REDES_OFICIAL_FR.md` y `safe_zones.json`:
- Garantía lumínica: mean_luma <= 39.0 en 100% de imágenes.
- Tipografía oficial: Avenir Next.ttc (en caja alta y baja).
- Márgenes seguros:
  - 4:5 (1080x1350): contenido en x=96..984, y=188..1140.
  - Reel 9:16 (1080x1920): contenido en x=104..936 (right >= 144px >= 140px), y=304..1436.
  - Story / WA 9:16 (1080x1920): contenido en x=96..984, y=304..1436.
  - GBP (700x700): 700x700 cuadrado.
- Audio Reel: V4 con fade in 0.45s, out 1.8s y refuerzo >300Hz (locución en angulo4, instrumental en angulo3).
"""

import os
import subprocess
import tempfile
from collections import deque
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()

SITIO_DIR = "/Users/arianawajntraub/Documents/antigravity/elegant-bardeen/sitio"
BASE_OUT = os.path.join(SITIO_DIR, "campana", "tanda_8_docs_comprar_es")
LOGO_PATH = os.path.join(SITIO_DIR, "images", "fr logo transparente fondo dorado FR escribano fabricio rivas.png")
PORTRAIT_PATH = os.path.join(SITIO_DIR, "images", "fabricio-real-estate.webp")
AUDIO_LOC = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "v4_cafe_del_mar_rhodes_sax_con_locucion.mp3")
AUDIO_INS = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "v4_cafe_del_mar_rhodes_sax_instrumental.mp3")
FONT_PATH = "/System/Library/Fonts/Avenir Next.ttc"

for req in (LOGO_PATH, PORTRAIT_PATH, AUDIO_LOC, AUDIO_INS, FONT_PATH):
    assert os.path.exists(req), f"Falta activo requerido: {req}"

C_CARBON = (16, 16, 15)        # #10100f (Matriz 3A)
C_BRONZE = (34, 30, 22)        # #221e16 (Matriz 3B)
C_BOX_BG = (20, 19, 16)
C_GOLD = (196, 173, 122)       # #c4ad7a
C_GOLD_BORDER = (118, 105, 76)
C_GOLD_LIGHT = (214, 192, 138)
C_WHITE = (248, 247, 244)      # #f8f7f4
C_PEARL = (214, 210, 202)      # #d6d2ca
C_MUTED = (168, 164, 154)


def get_font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    idx_map = {"bold": 0, "demibold": 2, "medium": 5, "regular": 7}
    return ImageFont.truetype(FONT_PATH, size, index=idx_map.get(weight, 7))


def load_logo(target_height: int = 56) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    w, h = logo.size
    return logo.resize((int(w * (target_height / h)), target_height), Image.Resampling.LANCZOS)


def make_watermark(size: int = 420) -> Image.Image:
    wm = load_logo(target_height=size)
    r, g, b, a = wm.split()
    return Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * 0.035))))


def extract_clean_portrait(target_h: int = 590) -> Image.Image:
    im = Image.open(PORTRAIT_PATH).convert("RGB")
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    def is_neutral_studio_bg(rgb):
        r, g, b = rgb
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        chroma = max(r, g, b) - min(r, g, b)
        return lum >= 142 and chroma <= 20

    for x in range(w):
        if is_neutral_studio_bg(px[x, 0]):
            visited[x] = 1
            q.append((x, 0))
    for y in range(h - 40):
        for x in (0, w - 1):
            if is_neutral_studio_bg(px[x, y]):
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
                if not visited[nidx] and is_neutral_studio_bg(px[nx, ny]):
                    visited[nidx] = 1
                    q.append((nx, ny))

    alpha_img = Image.new("L", (w, h), 255)
    apx = alpha_img.load()
    for y in range(h):
        row_off = y * w
        for x in range(w):
            if bg_mask[row_off + x]:
                apx[x, y] = 0

    alpha_soft = alpha_img.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(radius=2.2))
    fade_top = int(h * 0.78)
    spx = alpha_soft.load()
    for y in range(fade_top, h):
        factor = max(0.0, 1.0 - ((y - fade_top) / max(1, h - fade_top)))
        for x in range(w):
            spx[x, y] = int(spx[x, y] * (factor ** 1.15))

    rgba = im.convert("RGBA")
    rgba.putalpha(alpha_soft)
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    cw, ch = rgba.size
    return rgba.resize((int(cw * (target_h / ch)), target_h), Image.Resampling.LANCZOS)


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int):
    lines = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        words = paragraph.split()
        cur = []
        for w in words:
            test = " ".join(cur + [w])
            bb = draw.textbbox((0, 0), test, font=font)
            if (bb[2] - bb[0]) <= max_w or not cur:
                cur.append(w)
            else:
                lines.append(" ".join(cur))
                cur = [w]
        if cur:
            lines.append(" ".join(cur))
    return lines


def draw_tracked(draw, pos, text: str, font, fill, tracking: float = 2.2):
    x, y = pos
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        bb = draw.textbbox((0, 0), ch, font=font)
        x += (bb[2] - bb[0]) + tracking


def draw_base_4x5(bg_color, badge_num: str, logo: Image.Image, watermark: Image.Image) -> Image.Image:
    W, H = 1080, 1350
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(watermark, ((W - watermark.size[0]) // 2, (H - watermark.size[1]) // 2 + 20), watermark)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(48, 48), (W - 48, H - 48)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (96, 188), logo)
    f_badge = get_font(21, "medium")
    bb = draw.textbbox((0, 0), badge_num, font=f_badge)
    bw = (bb[2] - bb[0]) + 42
    bx1 = W - 96 - bw
    by1 = 196
    draw.rounded_rectangle([(bx1, by1), (W - 96, by1 + 42)], radius=21, fill=bg_color + (235,), outline=C_GOLD_BORDER, width=1)
    draw.text((bx1 + 21, by1 + 8), badge_num, font=f_badge, fill=C_GOLD_LIGHT)
    return canvas


def draw_footer_4x5(draw, subline: str):
    W = 1080
    draw.line([(96, 1054), (W - 96, 1054)], fill=C_GOLD_BORDER, width=1)
    draw.text((96, 1072), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    draw.text((96, 1110), subline, font=get_font(21, "regular"), fill=C_MUTED)


def render_cover_4x5(out_path, bg_color, kicker, headline, body, box_kicker, box_text, footer_sub, logo, wm):
    c = draw_base_4x5(bg_color, "01 / 04", logo, wm)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 294), kicker, get_font(20, "demibold"), C_GOLD, tracking=2.3)
    f_h1 = get_font(60, "demibold")
    y = 338
    for ln in wrap_lines(d, headline, f_h1, 888):
        d.text((96, y), ln, font=f_h1, fill=C_WHITE)
        y += 72
    y += 16
    d.line([(96, y), (220, y)], fill=C_GOLD, width=3)
    ty = y + 28
    f_body = get_font(34, "regular")
    for ln in wrap_lines(d, body, f_body, 888):
        d.text((96, ty), ln, font=f_body, fill=C_PEARL)
        ty += 46
    box_y1 = max(790, ty + 26)
    box_y2 = 1018
    d.rounded_rectangle([(96, box_y1), (984, box_y2)], radius=18, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(d, (132, box_y1 + 26), box_kicker, get_font(19, "demibold"), C_GOLD_LIGHT, tracking=2.2)
    f_box = get_font(28, "medium")
    by = box_y1 + 66
    for ln in wrap_lines(d, box_text, f_box, 816):
        d.text((132, by), ln, font=f_box, fill=C_WHITE)
        by += 38
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_items_4x5(out_path, bg_color, badge_num, kicker, headline, items, footer_sub, logo, wm):
    c = draw_base_4x5(bg_color, badge_num, logo, wm)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 294), kicker, get_font(20, "demibold"), C_GOLD, tracking=2.3)
    f_h2 = get_font(52, "demibold")
    y = 338
    for ln in wrap_lines(d, headline, f_h2, 888):
        d.text((96, y), ln, font=f_h2, fill=C_WHITE)
        y += 62
    y += 14
    d.line([(96, y), (220, y)], fill=C_GOLD, width=3)
    y += 28
    f_it_t = get_font(29, "demibold")
    f_it_b = get_font(27, "regular")
    for it_t, it_b in items:
        d.text((96, y), it_t, font=f_it_t, fill=C_GOLD_LIGHT)
        y += 38
        for ln in wrap_lines(d, it_b, f_it_b, 884):
            d.text((96, y), ln, font=f_it_b, fill=C_PEARL)
            y += 36
        y += 22
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_portrait_4x5(out_path, bg_color, kicker, headline, body, footer_sub, logo, wm, portrait):
    c = draw_base_4x5(bg_color, "04 / 04", logo, wm)
    pw, ph = portrait.size
    c.paste(portrait, (1080 - pw - 52, 1054 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 294), kicker, get_font(20, "demibold"), C_GOLD, tracking=2.3)
    f_h4 = get_font(46, "demibold")
    y = 344
    for ln in wrap_lines(d, headline, f_h4, 490):
        d.text((96, y), ln, font=f_h4, fill=C_WHITE)
        y += 56
    y += 16
    d.line([(96, y), (196, y)], fill=C_GOLD, width=3)
    y += 28
    f_b4 = get_font(27, "regular")
    for ln in wrap_lines(d, body, f_b4, 480):
        d.text((96, y), ln, font=f_b4, fill=C_PEARL)
        y += 38
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def draw_9x16_reel_frame(
    bg_color, kicker, headline, full_body, words_to_show,
    box_kicker, box_text, logo, wm, portrait=None
):
    """
    Lienzo 1080x1920 para Reel MP4 con margen derecho estricto >= 144px (contenido en x=104..936, max_w=832)
    y margen superior/inferior en y=304..1436 (top >= 304, bottom >= 484).
    """
    W, H = 1080, 1920
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(72, 304), (968, 1436)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (104, 340), logo)

    draw_tracked(draw, (104, 456), kicker, get_font(19, "demibold"), C_GOLD, tracking=2.2)

    if portrait is not None:
        pw, ph = portrait.size
        canvas.paste(portrait, (936 - pw, 1294 - ph), portrait)
        draw = ImageDraw.Draw(canvas, "RGBA")
        f_h = get_font(44, "demibold")
        y = 502
        for ln in headline:
            draw.text((104, y), ln, font=f_h, fill=C_WHITE)
            y += 54
        y += 14
        draw.line([(104, y), (194, y)], fill=C_GOLD, width=3)
        f_b = get_font(29, "regular")
        wrapped_full = wrap_lines(draw, full_body, f_b, 430)
        ty = y + 28
        remaining = max(0, words_to_show)
        for ln in wrapped_full:
            if remaining <= 0:
                break
            ln_words = ln.split(" ")
            take = ln_words[:remaining]
            draw.text((104, ty), " ".join(take), font=f_b, fill=C_PEARL)
            remaining -= len(take)
            ty += 40
    else:
        f_h = get_font(52, "demibold")
        y = 502
        for ln in headline:
            draw.text((104, y), ln, font=f_h, fill=C_WHITE)
            y += 64
        y += 16
        draw.line([(104, y), (204, y)], fill=C_GOLD, width=3)

        f_b = get_font(33, "regular")
        wrapped_full = wrap_lines(draw, full_body, f_b, 824)
        ty = y + 32
        remaining = max(0, words_to_show)
        for ln in wrapped_full:
            if remaining <= 0:
                break
            ln_words = ln.split(" ")
            take = ln_words[:remaining]
            draw.text((104, ty), " ".join(take), font=f_b, fill=C_PEARL)
            remaining -= len(take)
            ty += 46

        box_y1, box_y2 = 1066, 1236
        draw.rounded_rectangle([(104, box_y1), (936, box_y2)], radius=18, fill=C_BOX_BG + (238,), outline=C_GOLD_BORDER, width=1)
        draw_tracked(draw, (136, box_y1 + 26), box_kicker, get_font(18, "demibold"), C_GOLD_LIGHT, tracking=2.2)
        f_bt = get_font(27, "medium")
        by = box_y1 + 66
        for ln in wrap_lines(draw, box_text, f_bt, 764):
            draw.text((136, by), ln, font=f_bt, fill=C_WHITE)
            by += 36

    draw.line([(104, 1296), (936, 1296)], fill=C_GOLD_BORDER, width=1)
    draw.text((104, 1316), "Fabricio Rivas · Escribano Público", font=get_font(26, "medium"), fill=C_WHITE)
    draw.text((104, 1354), "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(20, "regular"), fill=C_MUTED)
    return canvas.convert("RGB")


def build_reel_mp4(out_dir, scenes, audio_mp3, logo, wm, portrait):
    """
    Renderiza Reel 1080x1920 de 11.0s con 3 escenas reales (cambio de matriz Carbón <-> Bronce <-> Retrato)
    y typewriter palabra por palabra dentro de cada escena.
    """
    fps = 24
    total_dur = 11.0
    n_frames = int(round(total_dur * fps))  # 264 cuadros
    out_mp4 = os.path.join(out_dir, "reel.mp4")

    with tempfile.TemporaryDirectory() as tmpdir:
        cache = {}
        for i in range(n_frames):
            t = i / fps
            if t < 3.6:
                sc_idx, local_t, sc_dur = 0, t, 3.6
            elif t < 7.4:
                sc_idx, local_t, sc_dur = 1, t - 3.6, 3.8
            else:
                sc_idx, local_t, sc_dur = 2, t - 7.4, 3.6

            sc = scenes[sc_idx]
            total_words = len(sc["body"].split(" "))
            typing_span = sc_dur * 0.72
            wc = total_words if local_t >= typing_span else max(1, int(((local_t + 0.04) / typing_span) * total_words))
            key = (sc_idx, wc)
            if key not in cache:
                cache[key] = draw_9x16_reel_frame(
                    sc["bg"], sc["kicker"], sc["headline"], sc["body"], wc,
                    sc.get("box_kicker", ""), sc.get("box_text", ""),
                    logo, wm, sc.get("portrait")
                )
            cache[key].save(os.path.join(tmpdir, f"f_{i:04d}.jpg"), "JPEG", quality=92)

        fade_out_start = round(total_dur - 1.8, 2)
        cmd = [
            FFMPEG_BIN, "-y",
            "-framerate", str(fps),
            "-i", os.path.join(tmpdir, "f_%04d.jpg"),
            "-i", audio_mp3,
            "-filter_complex",
            f"[1:a]atrim=0:{total_dur},equalizer=f=350:t=q:w=1:g=2,afade=t=in:st=0:d=0.45,afade=t=out:st={fade_out_start}:d=1.8[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-preset", "medium", "-crf", "22",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
            out_mp4,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        p2 = os.path.join(out_dir, "preview_reel_2s.jpg")
        p9 = os.path.join(out_dir, "preview_reel_9s.jpg")
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "2.5", "-i", out_mp4, "-vframes", "1", p2], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "9.5", "-i", out_mp4, "-vframes", "1", p9], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return [out_mp4, p2, p9]


def render_story_and_wa(out_dir, bg_story, bg_wa, kicker, headline_lines, story_body, wa_box_kicker, wa_box_text, logo, wm):
    W, H = 1080, 1920
    # Story 1080x1920 con zona reservada para Sticker de Enlace
    s = Image.new("RGBA", (W, H), bg_story + (255,))
    s.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    ds = ImageDraw.Draw(s, "RGBA")
    ds.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    s.paste(logo, (104, 344), logo)
    draw_tracked(ds, (104, 464), kicker, get_font(20, "demibold"), C_GOLD, tracking=2.2)
    f_sh = get_font(54, "demibold")
    sy = 516
    for ln in headline_lines:
        ds.text((104, sy), ln, font=f_sh, fill=C_WHITE)
        sy += 66
    sy += 16
    ds.line([(104, sy), (214, sy)], fill=C_GOLD, width=3)
    sy += 32
    f_sb = get_font(33, "regular")
    for ln in wrap_lines(ds, story_body, f_sb, 856):
        ds.text((104, sy), ln, font=f_sb, fill=C_PEARL)
        sy += 46
    ds.rounded_rectangle([(104, 1084), (W - 104, 1236)], radius=20, fill=C_BOX_BG + (210,), outline=C_GOLD, width=1)
    draw_tracked(ds, (168, 1144), "TOCA EL STICKER DE ENLACE  ·  LEER GUÍA COMPLETA", get_font(19, "demibold"), C_GOLD_LIGHT, tracking=2.0)
    ds.line([(104, 1300), (W - 104, 1300)], fill=C_GOLD_BORDER, width=1)
    ds.text((104, 1320), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    ds.text((104, 1358), "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(21, "regular"), fill=C_MUTED)
    p_story = os.path.join(out_dir, "story_sticker_1080x1920.jpg")
    s.convert("RGB").save(p_story, "JPEG", quality=92, optimize=True)

    # Estado de WhatsApp 1080x1920
    w_im = Image.new("RGBA", (W, H), bg_wa + (255,))
    w_im.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    dw = ImageDraw.Draw(w_im, "RGBA")
    dw.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    w_im.paste(logo, (104, 344), logo)
    draw_tracked(dw, (104, 464), "CRITERIO NOTARIAL · PUNTA DEL ESTE", get_font(20, "demibold"), C_GOLD, tracking=2.2)
    wy = 516
    for ln in headline_lines:
        dw.text((104, wy), ln, font=f_sh, fill=C_WHITE)
        wy += 66
    wy += 16
    dw.line([(104, wy), (214, wy)], fill=C_GOLD, width=3)
    wy += 32
    for ln in wrap_lines(dw, story_body, f_sb, 856):
        dw.text((104, wy), ln, font=f_sb, fill=C_PEARL)
        wy += 46
    dw.rounded_rectangle([(104, 1058), (W - 104, 1236)], radius=18, fill=C_BOX_BG + (238,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dw, (140, 1086), wa_box_kicker, get_font(19, "demibold"), C_GOLD_LIGHT, tracking=2.2)
    by = 1126
    for ln in wrap_lines(dw, wa_box_text, get_font(28, "medium"), 792):
        dw.text((140, by), ln, font=get_font(28, "medium"), fill=C_WHITE)
        by += 38
    dw.line([(104, 1300), (W - 104, 1300)], fill=C_GOLD_BORDER, width=1)
    dw.text((104, 1320), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    dw.text((104, 1358), "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(21, "regular"), fill=C_MUTED)
    p_wa = os.path.join(out_dir, "whatsapp_status_1080x1920.jpg")
    w_im.convert("RGB").save(p_wa, "JPEG", quality=92, optimize=True)
    return [p_story, p_wa]


def render_gbp_700(out_dir, bg_color, kicker, headline_lines, body_text, box_kicker, box_text, wm):
    g_w, g_h = 700, 700
    g = Image.new("RGBA", (g_w, g_h), bg_color + (255,))
    wm_s = make_watermark(size=280)
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    logo_s = load_logo(target_height=36)
    g.paste(logo_s, (52, 48), logo_s)
    draw_tracked(dg, (52, 114), kicker, get_font(15, "demibold"), C_GOLD, tracking=1.8)
    f_gh = get_font(39, "demibold")
    gy = 148
    for ln in headline_lines:
        dg.text((52, gy), ln, font=f_gh, fill=C_WHITE)
        gy += 47
    gy += 12
    dg.line([(52, gy), (142, gy)], fill=C_GOLD, width=2)
    gy += 20
    f_gb = get_font(24, "regular")
    for ln in wrap_lines(dg, body_text, f_gb, 596):
        dg.text((52, gy), ln, font=f_gb, fill=C_PEARL)
        gy += 32
    dg.rounded_rectangle([(52, 464), (648, 566)], radius=14, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dg, (74, 482), box_kicker, get_font(14, "demibold"), C_GOLD_LIGHT, tracking=1.8)
    dg.text((74, 514), box_text, font=get_font(21, "medium"), fill=C_WHITE)
    dg.line([(52, 592), (648, 592)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 608), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(18, "medium"), fill=C_WHITE)
    dg.text((52, 636), "Punta del Este y Maldonado · WhatsApp +598 99 431 185", font=get_font(16, "regular"), fill=C_MUTED)
    p_gbp = os.path.join(out_dir, "gbp_700x700.jpg")
    g.convert("RGB").save(p_gbp, "JPEG", quality=92, optimize=True)
    return p_gbp


def build_all():
    logo = load_logo(56)
    wm = make_watermark(420)
    portrait = extract_clean_portrait(585)

    all_images = []
    all_mp4s = []

    # ------------------------------------------------------------------
    # PIEZA 1 · ÁNGULO 4 (Miércoles 2026-12-16)
    # "Qué revisa tu Escribano en los documentos antes de comprar propiedad en Punta del Este"
    # ------------------------------------------------------------------
    d4 = os.path.join(BASE_OUT, "angulo4")
    os.makedirs(d4, exist_ok=True)
    render_cover_4x5(
        os.path.join(d4, "0.jpg"), C_CARBON,
        "CRITERIO NOTARIAL · PUNTA DEL ESTE",
        "Qué revisa tu Escribano antes de comprar",
        "En Uruguay tú eliges tu Escribano Público independiente, separado del vendedor, la inmobiliaria y el banco que financia la operación.",
        "REVISIÓN ANTES DE SEÑAR",
        "Envía ubicación o padrón y borrador de reserva por WhatsApp antes de transferir la seña.",
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    render_items_4x5(
        os.path.join(d4, "1.jpg"), C_CARBON, "02 / 04",
        "DEL FOLLETO AL PADRÓN",
        "Tres controles antes de firmar la reserva",
        [
            ("01 · Títulos y registros:", "Cadena completa de títulos, hipotecas, embargos e interdicciones personales."),
            ("02 · Catastro y tributos:", "Padrón definitivo, planos aprobados, Contribución Inmobiliaria y Primaria."),
            ("03 · Crédito hipotecario:", "Cláusula sujeta a aprobación y cierre de obra ante BPS antes de señar."),
        ],
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    render_items_4x5(
        os.path.join(d4, "2.jpg"), C_BRONZE, "03 / 04",
        "SEGÚN EL INMUEBLE Y EL COMPRADOR",
        "Qué cambia en cada tipo de operación",
        [
            ("Apartamentos:", "Reglamento de copropiedad, mensura horizontal y gastos comunes."),
            ("Barrio privado y club de campo:", "Fraccionamiento en Catastro, reglamento interno, plazos de obra y country."),
            ("Chacra, campo y poderes:", "Límites, servidumbres, origen de fondos y poder en Uruguay o exterior."),
        ],
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    render_portrait_4x5(
        os.path.join(d4, "3.jpg"), C_CARBON,
        "ATENCIÓN DIRECTA · URUGUAY",
        "Tu compra empieza con revisión previa",
        "Atención directa en Punta del Este, también con coordinación previa a distancia.\n\nConsulta la guía en el enlace de la biografía o escribe por WhatsApp.",
        "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185",
        logo, wm, portrait,
    )
    all_images.extend([os.path.join(d4, f"{i}.jpg") for i in range(4)])

    portrait_reel = extract_clean_portrait(520)

    mp4_4, p2_4, p9_4 = build_reel_mp4(
        d4,
        [
            {
                "bg": C_CARBON,
                "kicker": "CRITERIO NOTARIAL · PUNTA DEL ESTE",
                "headline": ["Qué revisa tu Escribano", "antes de comprar"],
                "body": "En Uruguay tú eliges tu propio Escribano Público independiente, separado del vendedor, la inmobiliaria y el banco.",
                "box_kicker": "REVISIÓN PREVIA POR WHATSAPP",
                "box_text": "Antes de transferir la seña ordenamos la documentación de la operación.",
            },
            {
                "bg": C_BRONZE,
                "kicker": "SEGÚN EL INMUEBLE Y EL PAGO",
                "headline": ["Apartamento, barrio", "privado o crédito"],
                "body": "Controlamos cadena histórica de títulos, Catastro, BPS, reglamento en country o chacra y cláusulas en crédito hipotecario.",
                "box_kicker": "RESGUARDO DOCUMENTAL",
                "box_text": "Poder local en Uruguay o control previo del instrumento otorgado en el exterior.",
            },
            {
                "bg": C_CARBON,
                "kicker": "ATENCIÓN DIRECTA · URUGUAY",
                "headline": ["Inicia la revisión", "antes de señar"],
                "body": "Envía ubicación o padrón y borrador de reserva al +598 99 431 185 antes de firmar.",
                "portrait": portrait_reel,
            },
        ],
        AUDIO_LOC, logo, wm, portrait_reel,
    )
    all_mp4s.append(mp4_4)
    all_images.extend([p2_4, p9_4])

    all_images.extend(render_story_and_wa(
        d4, C_CARBON, C_BRONZE,
        "NUEVA GUÍA · CRITERIO NOTARIAL",
        ["Qué revisa tu Escribano", "antes de comprar"],
        "Apartamento, barrio privado, country, chacra o compra con crédito hipotecario: qué documentos ordenan tu operación en Punta del Este y Maldonado.",
        "REVISIÓN POR WHATSAPP (+598 99 431 185)",
        "Comparte ubicación o padrón, si compras al contado o con crédito y el borrador de reserva.",
        logo, wm,
    ))
    all_images.append(render_gbp_700(
        d4, C_CARBON,
        "CRITERIO NOTARIAL · COMPRAVENTAS",
        ["Qué revisa tu Escribano", "antes de comprar"],
        "Control de títulos, planos, BPS, barrio privado, chacra y reserva con crédito hipotecario en Punta del Este.",
        "CONSULTA PREVIA POR WHATSAPP",
        "Envía ubicación o padrón antes de señar",
        wm,
    ))

    # ------------------------------------------------------------------
    # PIEZA 2 · ÁNGULO 3 (Jueves 2026-12-17)
    # "Del borrador de reserva a la escritura: qué documentos respaldan tu compra en Punta del Este"
    # ------------------------------------------------------------------
    d3 = os.path.join(BASE_OUT, "angulo3")
    os.makedirs(d3, exist_ok=True)
    render_cover_4x5(
        os.path.join(d3, "0.jpg"), C_BRONZE,
        "REAL ESTATE · PUNTA DEL ESTE Y MALDONADO",
        "Del borrador de reserva a la escritura",
        "Qué documentos respaldan tu compra en Punta del Este desde la primera oferta hasta la transferencia de dominio.",
        "ETAPA POR ETAPA",
        "El estudio ordena títulos, certificados y cláusulas de resguardo antes de entregar la seña.",
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    render_items_4x5(
        os.path.join(d3, "1.jpg"), C_CARBON, "02 / 04",
        "CADA INMUEBLE DEFINE SU CARPETA",
        "Apartamento, barrio cerrado o chacra",
        [
            ("01 · Propiedad horizontal:", "Reglamento de copropiedad, fraccionamiento horizontal y gastos comunes."),
            ("02 · Club de campo y country:", "Padrón definitivo en Catastro, reglamento interno y plazos de obra."),
            ("03 · Chacra y campo:", "Plano de mensura registrado, límites físicos, servidumbres y cédula catastral."),
        ],
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    render_items_4x5(
        os.path.join(d3, "2.jpg"), C_BRONZE, "03 / 04",
        "FINANCIAMIENTO, SOCIEDAD Y PODER",
        "Documentos que destraban la escritura",
        [
            ("Crédito hipotecario:", "Reserva sujeta a tasación y aprobación del banco más cierre de obra en BPS."),
            ("Persona o sociedad:", "Documento vigente o vigencia societaria y trazabilidad bancaria de fondos."),
            ("Poder en Uruguay o exterior:", "Escritura local directa o control previo para Apostilla y Traductor Público."),
        ],
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    render_portrait_4x5(
        os.path.join(d3, "3.jpg"), C_BRONZE,
        "CRITERIO NOTARIAL INDEPENDIENTE",
        "Inicia la revisión con lo que ya tienes",
        "Atención directa en Punta del Este y Maldonado, con coordinación previa por escrito en español, inglés y portugués.\n\nLee la guía completa desde el enlace en la biografía.",
        "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185",
        logo, wm, portrait,
    )
    all_images.extend([os.path.join(d3, f"{i}.jpg") for i in range(4)])

    mp4_3, p2_3, p9_3 = build_reel_mp4(
        d3,
        [
            {
                "bg": C_BRONZE,
                "kicker": "REAL ESTATE · PUNTA DEL ESTE",
                "headline": ["De la reserva", "a la escritura"],
                "body": "Qué documentos respaldan tu compra en Punta del Este desde la primera oferta hasta la transferencia de dominio.",
                "box_kicker": "ETAPA CLAVE",
                "box_text": "El estudio ordena títulos y certificados antes de entregar la seña.",
            },
            {
                "bg": C_CARBON,
                "kicker": "CADA OPERACIÓN DEFINE SU CARPETA",
                "headline": ["Crédito, barrio cerrado", "chacra y sociedad"],
                "body": "Boleto condicionado ante crédito hipotecario, reglamento y obra en club de campo, mensura en chacra y trazabilidad bancaria.",
                "box_kicker": "FIRMA EN URUGUAY",
                "box_text": "Coordinación previa por escrito en español, inglés y portugués.",
            },
            {
                "bg": C_BRONZE,
                "kicker": "CRITERIO NOTARIAL INDEPENDIENTE",
                "headline": ["Empieza con lo", "que ya tienes"],
                "body": "Comparte ubicación o padrón y forma de pago al +598 99 431 185 para ordenar el control.",
                "portrait": portrait_reel,
            },
        ],
        AUDIO_INS, logo, wm, portrait_reel,
    )
    all_mp4s.append(mp4_3)
    all_images.extend([p2_3, p9_3])

    all_images.extend(render_story_and_wa(
        d3, C_BRONZE, C_CARBON,
        "GUÍA DE COMPRA · REAL ESTATE",
        ["De la reserva", "a la escritura"],
        "Qué documentos respaldan tu compra en Punta del Este y Maldonado desde el borrador inicial hasta la escritura definitiva.",
        "ENVÍA LOS DATOS INICIALES",
        "Ubicación o padrón, pago al contado o con crédito hipotecario y borrador de reserva por WhatsApp.",
        logo, wm,
    ))
    all_images.append(render_gbp_700(
        d3, C_BRONZE,
        "ESCRIBANÍA INMOBILIARIA · MALDONADO",
        ["De la reserva", "a la escritura"],
        "Resguardo notarial de la seña, estudio completo de títulos y coordinación para compradores en Punta del Este.",
        "WHATSAPP DIRECTO (+598 99 431 185)",
        "Revisión documental previa antes de firmar",
        wm,
    ))

    for p in all_images:
        luma = ImageStat.Stat(Image.open(p).convert("L")).mean[0]
        assert luma <= 39.0, f"Fallo Garantía Lumínica en {p}: {luma:.2f} > 39"
        print(f"OK {os.path.relpath(p, SITIO_DIR)} | mean_luma={luma:.2f} | bytes={os.path.getsize(p)}")
    for m in all_mp4s:
        print(f"OK {os.path.relpath(m, SITIO_DIR)} | bytes={os.path.getsize(m)}")


if __name__ == "__main__":
    build_all()
