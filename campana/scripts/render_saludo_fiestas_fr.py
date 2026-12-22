#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial del Pack Saludo de Fiestas y Fin de Año (2026 -> 2027) · Fabricio Rivas
Destino: sitio/campana/tanda_9_saludo_fiestas_es/
- Carrusel 4:5 (0.jpg .. 3.jpg): matrices 3A -> 3B -> 3A -> 2 (Retrato)
- Reel 9:16 (reel.mp4, 11.0s, 3 escenas Carbón <-> Bronce <-> Retrato + Audio V4 instrumental)
- Story 9:16 (story_sticker_1080x1920.jpg)
- Estado de WhatsApp 9:16 (whatsapp_status_1080x1920.jpg)
- Placa única 4:5 para reenvío 1 a 1 por WhatsApp (whatsapp_saludo_1080x1350.jpg)
- Placa Google Business Profile 700x700 (gbp_700x700.jpg)
"""

import os
import subprocess
import tempfile
from collections import deque
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()

SITIO_DIR = "/Users/arianawajntraub/Documents/antigravity/elegant-bardeen/sitio"
OUT_DIR = os.path.join(SITIO_DIR, "campana", "tanda_9_saludo_fiestas_es")
LOGO_PATH = os.path.join(SITIO_DIR, "images", "fr logo transparente fondo dorado FR escribano fabricio rivas.png")
PORTRAIT_PATH = os.path.join(SITIO_DIR, "images", "fabricio-real-estate.webp")
AUDIO_INS = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "v4_cafe_del_mar_rhodes_sax_instrumental.mp3")
FONT_PATH = "/System/Library/Fonts/Avenir Next.ttc"

for req in (LOGO_PATH, PORTRAIT_PATH, AUDIO_INS, FONT_PATH):
    assert os.path.exists(req), f"Falta activo requerido: {req}"

os.makedirs(OUT_DIR, exist_ok=True)

C_CARBON = (16, 16, 15)        # #10100f (Matriz 3A)
C_BRONZE = (31, 27, 20)        # Bronce oscuro (Matriz 3B, headroom luma <= 39 con letra grande)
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


def extract_clean_portrait(target_h: int = 585) -> Image.Image:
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


def draw_base_4x5(bg_color, badge_num: str | None, logo: Image.Image, watermark: Image.Image) -> Image.Image:
    W, H = 1080, 1350
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(watermark, ((W - watermark.size[0]) // 2, (H - watermark.size[1]) // 2 + 20), watermark)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(48, 48), (W - 48, H - 48)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (96, 188), logo)
    if badge_num:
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
    draw.line([(96, 1052), (W - 96, 1052)], fill=C_GOLD_BORDER, width=1)
    draw.text((96, 1066), "Fabricio Rivas · Escribano Público", font=get_font(31, "medium"), fill=C_WHITE)
    draw.text((96, 1108), subline, font=get_font(23, "regular"), fill=C_MUTED)


def render_4x5_text_card(out_path, bg_color, badge_num, kicker, headline, body, box_kicker, box_text, footer_sub, logo, wm):
    c = draw_base_4x5(bg_color, badge_num, logo, wm)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 272), kicker, get_font(24, "demibold"), C_GOLD, tracking=2.1)
    h_size, h_lh = 68, 80
    f_h = get_font(h_size, "demibold")
    h_lines = wrap_lines(d, headline, f_h, 888)
    if len(h_lines) >= 3:
        h_size, h_lh = 56, 66
        f_h = get_font(h_size, "demibold")
        h_lines = wrap_lines(d, headline, f_h, 888)
    y = 316
    for ln in h_lines:
        d.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += h_lh
    y += 14
    d.line([(96, y), (224, y)], fill=C_GOLD, width=3)
    ty = y + 26
    f_b = get_font(42, "regular")
    for ln in wrap_lines(d, body, f_b, 888):
        d.text((96, ty), ln, font=f_b, fill=C_PEARL)
        ty += 54
    assert ty <= 796, f"Body overflow in {os.path.basename(out_path)}: ty={ty}"
    if box_kicker and box_text:
        box_y1 = max(810, ty + 20)
        box_y2 = 1024
        d.rounded_rectangle([(96, box_y1), (984, box_y2)], radius=18, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
        draw_tracked(d, (132, box_y1 + 24), box_kicker, get_font(22, "demibold"), C_GOLD_LIGHT, tracking=2.0)
        f_box = get_font(35, "medium")
        by = box_y1 + 64
        for ln in wrap_lines(d, box_text, f_box, 816):
            d.text((132, by), ln, font=f_box, fill=C_WHITE)
            by += 45
        assert by <= 1012, f"Box overflow in {os.path.basename(out_path)}: by={by}"
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_4x5_portrait_card(out_path, bg_color, badge_num, kicker, headline, body, footer_sub, logo, wm, portrait, body_size=35, line_h=46, head_size=58, head_lh=68, max_col_w=505, right_pad=48):
    c = draw_base_4x5(bg_color, badge_num, logo, wm)
    pw, ph = portrait.size
    c.paste(portrait, (1080 - pw - right_pad, 1052 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 268), kicker, get_font(24, "demibold"), C_GOLD, tracking=2.0)
    f_h = get_font(head_size, "demibold")
    y = 312
    for ln in wrap_lines(d, headline, f_h, max_col_w):
        d.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += head_lh
    y += 12
    d.line([(96, y), (200, y)], fill=C_GOLD, width=3)
    y += 22
    f_b = get_font(body_size, "regular")
    for ln in wrap_lines(d, body, f_b, max_col_w):
        if ln == "":
            y += int(line_h * 0.42)
        else:
            d.text((96, y), ln, font=f_b, fill=C_PEARL)
            y += line_h
    assert y <= 1040, f"Portrait card overflow in {os.path.basename(out_path)}: y={y}"
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def draw_9x16_reel_frame(bg_color, kicker, headline, full_body, words_to_show, box_kicker, box_text, logo, wm, portrait=None):
    W, H = 1080, 1920
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (92, 330), logo)
    draw_tracked(draw, (92, 420), kicker, get_font(24, "demibold"), C_GOLD, tracking=2.0)

    if portrait is not None:
        pw, ph = portrait.size
        canvas.paste(portrait, (912 - pw, 1280 - ph), portrait)
        draw = ImageDraw.Draw(canvas, "RGBA")
        f_h = get_font(58, "demibold")
        y = 466
        for ln in wrap_lines(draw, "\n".join(headline), f_h, 480):
            draw.text((92, y), ln, font=f_h, fill=C_WHITE)
            y += 68
        y += 14
        draw.line([(92, y), (192, y)], fill=C_GOLD, width=3)
        f_b = get_font(38, "regular")
        wrapped_full = wrap_lines(draw, full_body, f_b, 450)
        ty = y + 28
        remaining = max(0, words_to_show)
        for ln in wrapped_full:
            if remaining <= 0:
                break
            ln_words = ln.split(" ")
            take = ln_words[:remaining]
            draw.text((92, ty), " ".join(take), font=f_b, fill=C_PEARL)
            remaining -= len(take)
            ty += 50
        assert ty <= 1250, f"Reel portrait overflow: ty={ty}"
    else:
        f_h = get_font(68, "demibold")
        y = 460
        for ln in wrap_lines(draw, "\n".join(headline), f_h, 812):
            draw.text((92, y), ln, font=f_h, fill=C_WHITE)
            y += 78
        y += 14
        draw.line([(92, y), (208, y)], fill=C_GOLD, width=3)
        f_b = get_font(42, "regular")
        wrapped_full = wrap_lines(draw, full_body, f_b, 808)
        ty = y + 28
        full_end_y = ty + len(wrapped_full) * 54
        assert full_end_y <= 1020, f"Reel body overflow: full_end_y={full_end_y}"
        remaining = max(0, words_to_show)
        for ln in wrapped_full:
            if remaining <= 0:
                break
            ln_words = ln.split(" ")
            take = ln_words[:remaining]
            draw.text((92, ty), " ".join(take), font=f_b, fill=C_PEARL)
            remaining -= len(take)
            ty += 54
        box_y1, box_y2 = 1036, 1252
        draw.rounded_rectangle([(92, box_y1), (904, box_y2)], radius=18, fill=C_BOX_BG + (238,), outline=C_GOLD_BORDER, width=1)
        draw_tracked(draw, (124, box_y1 + 24), box_kicker, get_font(22, "demibold"), C_GOLD_LIGHT, tracking=2.0)
        f_bt = get_font(34, "medium")
        by = box_y1 + 66
        for ln in wrap_lines(draw, box_text, f_bt, 752):
            draw.text((124, by), ln, font=f_bt, fill=C_WHITE)
            by += 44
        assert by <= 1236, f"Reel box overflow: by={by}"

    draw.line([(92, 1288), (904, 1288)], fill=C_GOLD_BORDER, width=1)
    draw.text((92, 1306), "Fabricio Rivas · Escribano Público", font=get_font(31, "medium"), fill=C_WHITE)
    f_sub = get_font(22, "regular")
    sub_txt = "SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185"
    assert 92 + draw.textlength(sub_txt, font=f_sub) <= 912, "Reel footer sub overflow"
    draw.text((92, 1350), sub_txt, font=f_sub, fill=C_MUTED)
    return canvas.convert("RGB")


def build_reel_mp4(out_dir, scenes, audio_mp3, logo, wm):
    fps = 24
    total_dur = 19.5
    n_frames = int(round(total_dur * fps))
    out_mp4 = os.path.join(out_dir, "reel.mp4")

    with tempfile.TemporaryDirectory() as tmpdir:
        cache = {}
        for i in range(n_frames):
            t = i / fps
            if t < 6.5:
                sc_idx, local_t, sc_dur, typing_span = 0, t, 6.5, 0.0  # D1: portada cerrada desde frame 0
            elif t < 13.3:
                sc_idx, local_t, sc_dur, typing_span = 1, t - 6.5, 6.8, 2.0
            else:
                sc_idx, local_t, sc_dur, typing_span = 2, t - 13.3, 6.2, 1.5
            sc = scenes[sc_idx]
            total_words = len(sc["body"].split(" "))
            if typing_span <= 0 or local_t >= typing_span:
                wc = total_words
            else:
                wc = max(1, int(((local_t + 0.04) / typing_span) * total_words))
            key = (sc_idx, wc)
            if key not in cache:
                cache[key] = draw_9x16_reel_frame(
                    sc["bg"], sc["kicker"], sc["headline"], sc["body"], wc,
                    sc.get("box_kicker", ""), sc.get("box_text", ""),
                    logo, wm, sc.get("portrait")
                )
            cache[key].save(os.path.join(tmpdir, f"f_{i:04d}.jpg"), "JPEG", quality=92)

        fade_out_start = round(total_dur - 2.0, 2)
        cmd = [
            FFMPEG_BIN, "-y",
            "-framerate", str(fps),
            "-i", os.path.join(tmpdir, "f_%04d.jpg"),
            "-i", audio_mp3,
            "-filter_complex",
            f"[1:a]atrim=0:{total_dur},equalizer=f=350:t=q:w=1:g=2,afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_start}:d=2.0[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-preset", "medium", "-crf", "22",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
            out_mp4,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        p0 = os.path.join(out_dir, "preview_reel_0s.jpg")
        p2 = os.path.join(out_dir, "preview_reel_2s.jpg")
        p9 = os.path.join(out_dir, "preview_reel_9s.jpg")
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "0.2", "-i", out_mp4, "-vframes", "1", p0], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "10.0", "-i", out_mp4, "-vframes", "1", p2], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "16.5", "-i", out_mp4, "-vframes", "1", p9], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return [out_mp4, p0, p2, p9]


def render_9x16_card(out_path, bg_color, kicker, headline_lines, body_text, box_kicker, box_text, logo, wm):
    W, H = 1080, 1920
    s = Image.new("RGBA", (W, H), bg_color + (255,))
    s.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    ds = ImageDraw.Draw(s, "RGBA")
    ds.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    s.paste(logo, (104, 336), logo)
    draw_tracked(ds, (104, 434), kicker, get_font(25, "demibold"), C_GOLD, tracking=2.0)
    f_sh = get_font(66, "demibold")
    sy = 480
    for ln in headline_lines:
        ds.text((104, sy), ln, font=f_sh, fill=C_WHITE)
        sy += 76
    sy += 12
    ds.line([(104, sy), (218, sy)], fill=C_GOLD, width=3)
    sy += 24
    f_sb = get_font(38, "regular")
    for ln in wrap_lines(ds, body_text, f_sb, 856):
        if ln == "":
            sy += 16
        else:
            ds.text((104, sy), ln, font=f_sb, fill=C_PEARL)
            sy += 50
    assert sy <= 1010, f"9x16 card body overflow in {os.path.basename(out_path)}: sy={sy}"
    ds.rounded_rectangle([(104, 1024), (W - 104, 1250)], radius=18, fill=C_BOX_BG + (238,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(ds, (140, 1048), box_kicker, get_font(22, "demibold"), C_GOLD_LIGHT, tracking=2.0)
    by = 1090
    f_bt = get_font(33, "medium")
    for ln in wrap_lines(ds, box_text, f_bt, 792):
        ds.text((140, by), ln, font=f_bt, fill=C_WHITE)
        by += 43
    assert by <= 1236, f"9x16 card box overflow in {os.path.basename(out_path)}: by={by}"
    ds.line([(104, 1288), (W - 104, 1288)], fill=C_GOLD_BORDER, width=1)
    ds.text((104, 1306), "Fabricio Rivas · Escribano Público", font=get_font(31, "medium"), fill=C_WHITE)
    ds.text((104, 1350), "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(23, "regular"), fill=C_MUTED)
    s.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def render_gbp_700(out_path, bg_color, wm):
    g_w, g_h = 700, 700
    g = Image.new("RGBA", (g_w, g_h), bg_color + (255,))
    wm_s = make_watermark(size=280)
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    logo_s = load_logo(target_height=38)
    g.paste(logo_s, (52, 46), logo_s)
    draw_tracked(dg, (52, 108), "CIERRE 2026 · PUNTA DEL ESTE", get_font(17, "demibold"), C_GOLD, tracking=1.8)
    f_gh = get_font(44, "demibold")
    gy = 140
    for ln in ["Gracias por la confianza", "y felices fiestas"]:
        dg.text((52, gy), ln, font=f_gh, fill=C_WHITE)
        gy += 52
    gy += 10
    dg.line([(52, gy), (148, gy)], fill=C_GOLD, width=2)
    gy += 18
    f_gb = get_font(26, "regular")
    for ln in wrap_lines(dg, "Que tengamos nuevos proyectos y buenas decisiones en el futuro. Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.", f_gb, 596):
        dg.text((52, gy), ln, font=f_gb, fill=C_PEARL)
        gy += 35
    assert gy <= 454, f"GBP overflow: gy={gy}"
    dg.rounded_rectangle([(52, 464), (648, 570)], radius=14, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dg, (74, 482), "EXCELENTE COMIENZO DE AÑO", get_font(16, "demibold"), C_GOLD_LIGHT, tracking=1.8)
    dg.text((74, 514), "Atención directa en Punta del Este y Maldonado", font=get_font(23, "medium"), fill=C_WHITE)
    dg.line([(52, 590), (648, 590)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 606), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(20, "medium"), fill=C_WHITE)
    dg.text((52, 636), "Punta del Este y Maldonado · WhatsApp +598 99 431 185", font=get_font(17, "regular"), fill=C_MUTED)
    g.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def main():
    logo = load_logo(60)
    wm = make_watermark(420)
    portrait_4x5 = extract_clean_portrait(585)
    portrait_wa = extract_clean_portrait(520)
    portrait_reel = extract_clean_portrait(500)

    images = []

    # Carrusel 4:5 (0.jpg .. 3.jpg)
    p0 = os.path.join(OUT_DIR, "0.jpg")
    render_4x5_text_card(
        p0, C_CARBON, "01 / 04",
        "SALUDO DE FIN DE AÑO · PUNTA DEL ESTE",
        "Gracias por la confianza · Felices fiestas",
        "Detrás de cada firma y cada consulta de este año hubo una inversión, un cambio de etapa o un proyecto que requería claridad.",
        "CIERRE DE 2026",
        "Muy felices fiestas y excelente comienzo de año para cada proyecto por venir.",
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    images.append(p0)

    p1 = os.path.join(OUT_DIR, "1.jpg")
    render_4x5_text_card(
        p1, C_BRONZE, "02 / 04",
        "CLIENTES Y CORREDORES INMOBILIARIOS",
        "Con quienes he trabajado durante este año: ¡gracias!",
        "Que tengamos nuevos proyectos y buenas decisiones en el futuro.",
        "COMPROMISO COMPARTIDO",
        "Cada operación merece rigor jurídico y trato cercano en cada etapa.",
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    images.append(p1)

    p2 = os.path.join(OUT_DIR, "2.jpg")
    render_4x5_text_card(
        p2, C_CARBON, "03 / 04",
        "RESPALDO NOTARIAL EN URUGUAY",
        "Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.",
        "Atención directa del Escribano Público en cada estudio de títulos, contrato y escritura definitiva.",
        "CONTINUIDAD DIRECTA",
        "Acompañamiento notarial claro durante todo el próximo año.",
        "Matrícula SCJ 17058/5 · Punta del Este · Desliza para ver más",
        logo, wm,
    )
    images.append(p2)

    p3 = os.path.join(OUT_DIR, "3.jpg")
    render_4x5_portrait_card(
        p3, C_BRONZE, "04 / 04",
        "EXCELENTE COMIENZO DE AÑO",
        "Muy felices fiestas y excelente comienzo de año.",
        "Gracias por haber confiado tus decisiones e inversiones a mi estudio durante este año.\n\nSeguimos en contacto directo por WhatsApp para los proyectos que vienen.",
        "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185",
        logo, wm, portrait_4x5,
    )
    images.append(p3)

    # Placa única 4:5 completa para reenvío 1 a 1 por WhatsApp
    p_wa_card = os.path.join(OUT_DIR, "whatsapp_saludo_1080x1350.jpg")
    render_4x5_portrait_card(
        p_wa_card, C_CARBON, None,
        "SALUDO DE FIESTAS · PUNTA DEL ESTE",
        "Gracias por la confianza\nFelices fiestas",
        "Detrás de cada firma y cada consulta de este año hubo una inversión, un cambio de etapa o un proyecto que requería claridad.\n\nCon quienes he trabajado durante este año: ¡gracias! Que tengamos nuevos proyectos y buenas decisiones en el futuro. Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.\n\nMuy felices fiestas y excelente comienzo de año.",
        "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · WhatsApp +598 99 431 185",
        logo, wm, portrait_wa, body_size=27, line_h=36, head_size=46, head_lh=54, max_col_w=490, right_pad=36,
    )
    images.append(p_wa_card)

    # Reel 9:16 (3 escenas + portada cerrada 0:00 + Audio V4 instrumental · 19.5s)
    mp4, pr0, pr2, pr9 = build_reel_mp4(
        OUT_DIR,
        [
            {
                "bg": C_CARBON,
                "kicker": "SALUDO DE FIESTAS · PUNTA DEL ESTE",
                "headline": ["Gracias por la confianza", "y felices fiestas"],
                "body": "Detrás de cada firma y cada consulta de este año hubo una inversión, un cambio de etapa o un proyecto que requería claridad.",
                "box_kicker": "CIERRE DE 2026",
                "box_text": "Con quienes he trabajado durante este año: ¡gracias!",
            },
            {
                "bg": C_BRONZE,
                "kicker": "LO QUE VIENE EN EL FUTURO",
                "headline": ["Nuevos proyectos", "y buenas decisiones"],
                "body": "Que tengamos nuevos proyectos y buenas decisiones en el futuro. Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.",
                "box_kicker": "ATENCIÓN DIRECTA",
                "box_text": "Criterio notarial y trato cercano en Punta del Este y Maldonado.",
            },
            {
                "bg": C_CARBON,
                "kicker": "FABRICIO RIVAS · ESCRIBANO PÚBLICO",
                "headline": ["Muy felices fiestas", "y buen comienzo"],
                "body": "Muy felices fiestas y excelente comienzo de año para ti y los tuyos.",
                "portrait": portrait_reel,
            },
        ],
        AUDIO_INS, logo, wm,
    )
    images.extend([pr0, pr2, pr9])

    # Story 9:16 + Estado de WhatsApp 9:16 + GBP 700x700
    full_greeting = (
        "Detrás de cada firma y cada consulta de este año hubo una inversión, un cambio de etapa o un proyecto que requería claridad.\n\n"
        "Con quienes he trabajado durante este año: ¡gracias! Que tengamos nuevos proyectos y buenas decisiones en el futuro."
    )
    images.append(render_9x16_card(
        os.path.join(OUT_DIR, "story_sticker_1080x1920.jpg"), C_CARBON,
        "SALUDO DE FIESTAS · PUNTA DEL ESTE",
        ["Gracias por la confianza", "y felices fiestas"],
        full_greeting,
        "RESPALDO NOTARIAL DIRECTO",
        "Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal. Muy felices fiestas.",
        logo, wm,
    ))
    images.append(render_9x16_card(
        os.path.join(OUT_DIR, "whatsapp_status_1080x1920.jpg"), C_BRONZE,
        "CIERRE DE AÑO · ESCRIBANO PÚBLICO",
        ["Felices fiestas", "y buen comienzo"],
        full_greeting,
        "COMPROMISO PERSONAL",
        "Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal. Excelente comienzo de año.",
        logo, wm,
    ))
    images.append(render_gbp_700(os.path.join(OUT_DIR, "gbp_700x700.jpg"), C_CARBON, wm))

    for p in images:
        im = Image.open(p)
        luma = ImageStat.Stat(im.convert("L")).mean[0]
        assert luma <= 39.0, f"Fallo Garantía Lumínica en {p}: {luma:.2f} > 39"
        print(f"OK {os.path.basename(p)} | size={im.size} | mean_luma={luma:.2f} | bytes={os.path.getsize(p)}")
    print(f"OK {os.path.basename(mp4)} | bytes={os.path.getsize(mp4)}")


if __name__ == "__main__":
    main()
