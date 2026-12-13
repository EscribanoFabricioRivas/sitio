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
    draw.line([(96, 1054), (W - 96, 1054)], fill=C_GOLD_BORDER, width=1)
    draw.text((96, 1072), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    draw.text((96, 1110), subline, font=get_font(21, "regular"), fill=C_MUTED)


def render_4x5_text_card(out_path, bg_color, badge_num, kicker, headline, body, box_kicker, box_text, footer_sub, logo, wm):
    c = draw_base_4x5(bg_color, badge_num, logo, wm)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 294), kicker, get_font(20, "demibold"), C_GOLD, tracking=2.3)
    f_h = get_font(58, "demibold")
    y = 338
    for ln in wrap_lines(d, headline, f_h, 888):
        d.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += 70
    y += 16
    d.line([(96, y), (220, y)], fill=C_GOLD, width=3)
    ty = y + 30
    f_b = get_font(35, "regular")
    for ln in wrap_lines(d, body, f_b, 888):
        d.text((96, ty), ln, font=f_b, fill=C_PEARL)
        ty += 48
    if box_kicker and box_text:
        box_y1 = max(790, ty + 24)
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


def render_4x5_portrait_card(out_path, bg_color, badge_num, kicker, headline, body, footer_sub, logo, wm, portrait, body_size=27, line_h=38, head_size=46, head_lh=56):
    c = draw_base_4x5(bg_color, badge_num, logo, wm)
    pw, ph = portrait.size
    c.paste(portrait, (1080 - pw - 48, 1054 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")
    draw_tracked(d, (96, 286), kicker, get_font(20, "demibold"), C_GOLD, tracking=2.3)
    f_h = get_font(head_size, "demibold")
    y = 330
    for ln in wrap_lines(d, headline, f_h, 495):
        d.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += head_lh
    y += 14
    d.line([(96, y), (196, y)], fill=C_GOLD, width=3)
    y += 24
    f_b = get_font(body_size, "regular")
    for ln in wrap_lines(d, body, f_b, 495):
        if ln == "":
            y += int(line_h * 0.45)
        else:
            d.text((96, y), ln, font=f_b, fill=C_PEARL)
            y += line_h
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def draw_9x16_reel_frame(bg_color, kicker, headline, full_body, words_to_show, box_kicker, box_text, logo, wm, portrait=None):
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


def build_reel_mp4(out_dir, scenes, audio_mp3, logo, wm):
    fps = 24
    total_dur = 11.0
    n_frames = int(round(total_dur * fps))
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


def render_9x16_card(out_path, bg_color, kicker, headline_lines, body_text, box_kicker, box_text, logo, wm):
    W, H = 1080, 1920
    s = Image.new("RGBA", (W, H), bg_color + (255,))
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
    f_sb = get_font(31, "regular")
    for ln in wrap_lines(ds, body_text, f_sb, 856):
        if ln == "":
            sy += 16
        else:
            ds.text((104, sy), ln, font=f_sb, fill=C_PEARL)
            sy += 44
    ds.rounded_rectangle([(104, 1068), (W - 104, 1236)], radius=18, fill=C_BOX_BG + (238,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(ds, (140, 1094), box_kicker, get_font(19, "demibold"), C_GOLD_LIGHT, tracking=2.2)
    by = 1134
    for ln in wrap_lines(ds, box_text, get_font(27, "medium"), 792):
        ds.text((140, by), ln, font=get_font(27, "medium"), fill=C_WHITE)
        by += 36
    ds.line([(104, 1300), (W - 104, 1300)], fill=C_GOLD_BORDER, width=1)
    ds.text((104, 1320), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    ds.text((104, 1358), "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(21, "regular"), fill=C_MUTED)
    s.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def render_gbp_700(out_path, bg_color, wm):
    g_w, g_h = 700, 700
    g = Image.new("RGBA", (g_w, g_h), bg_color + (255,))
    wm_s = make_watermark(size=280)
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    logo_s = load_logo(target_height=36)
    g.paste(logo_s, (52, 48), logo_s)
    draw_tracked(dg, (52, 114), "CIERRE 2026 · PUNTA DEL ESTE", get_font(15, "demibold"), C_GOLD, tracking=1.8)
    f_gh = get_font(39, "demibold")
    gy = 148
    for ln in ["Gracias por la confianza", "y felices fiestas"]:
        dg.text((52, gy), ln, font=f_gh, fill=C_WHITE)
        gy += 47
    gy += 12
    dg.line([(52, gy), (142, gy)], fill=C_GOLD, width=2)
    gy += 20
    f_gb = get_font(23, "regular")
    for ln in wrap_lines(dg, "Que tengamos nuevos proyectos y buenas decisiones en el futuro. Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.", f_gb, 596):
        dg.text((52, gy), ln, font=f_gb, fill=C_PEARL)
        gy += 31
    dg.rounded_rectangle([(52, 468), (648, 566)], radius=14, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dg, (74, 484), "EXCELENTE COMIENZO DE AÑO", get_font(14, "demibold"), C_GOLD_LIGHT, tracking=1.8)
    dg.text((74, 514), "Atención directa en Punta del Este y Maldonado", font=get_font(21, "medium"), fill=C_WHITE)
    dg.line([(52, 592), (648, 592)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 608), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(18, "medium"), fill=C_WHITE)
    dg.text((52, 636), "Punta del Este y Maldonado · WhatsApp +598 99 431 185", font=get_font(16, "regular"), fill=C_MUTED)
    g.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def main():
    logo = load_logo(56)
    wm = make_watermark(420)
    portrait_4x5 = extract_clean_portrait(585)
    portrait_reel = extract_clean_portrait(520)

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
        "Gracias por la confianza · Felices fiestas",
        "Detrás de cada firma y cada consulta de este año hubo una inversión, un cambio de etapa o un proyecto que requería claridad.\n\nCon quienes he trabajado durante este año: ¡gracias! Que tengamos nuevos proyectos y buenas decisiones en el futuro. Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.\n\nMuy felices fiestas y excelente comienzo de año.",
        "Matrícula SCJ 17058/5 · Punta del Este y Maldonado · WhatsApp +598 99 431 185",
        logo, wm, portrait_4x5, body_size=22, line_h=30, head_size=39, head_lh=48,
    )
    images.append(p_wa_card)

    # Reel 9:16 (3 escenas + typewriter + Audio V4 instrumental)
    mp4, pr2, pr9 = build_reel_mp4(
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
    images.extend([pr2, pr9])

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
