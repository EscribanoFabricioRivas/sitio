#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial del Pack Saludo de Fiestas y Fin de Año (2026 -> 2027) · Fabricio Rivas
Destino: sitio/campana/tanda_9_saludo_fiestas_es/
- Carrusel 4:5 (0.jpg .. 3.jpg): matrices 3A -> 3B -> 3A -> 2 (Retrato)
- Reel 9:16 (reel.mp4, 28.0s, 4 escenas con crossfade, tipeo vivo + cursor dorado, rostro centrado + Audio V4 + locución oficial)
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
AUDIO_VO = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "locucion_tomas_ar.mp3")
FONT_PATH = "/System/Library/Fonts/Avenir Next.ttc"

for req in (LOGO_PATH, PORTRAIT_PATH, AUDIO_INS, AUDIO_VO, FONT_PATH):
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


def draw_typed_lines(
    draw: ImageDraw.ImageDraw,
    wrapped_lines: list[str],
    chars_to_show: int,
    start_x: int,
    start_y: int,
    font: ImageFont.FreeTypeFont,
    fill,
    line_h: int,
    show_cursor: bool = False,
    align: str = "left",
    center_x: int = 500,
):
    """Dibuja texto pre-envuelto caracter por caracter sin saltos de línea + cursor vertical dorado."""
    if chars_to_show <= 0 and not show_cursor:
        return
    remaining = max(0, chars_to_show)
    cursor_x, cursor_y = start_x, start_y
    if align == "center":
        cursor_x = center_x

    last_drawn_y = start_y
    for idx, ln in enumerate(wrapped_lines):
        y = start_y + idx * line_h
        full_w = draw.textlength(ln, font=font) if align == "center" else 0
        line_x = int(round(center_x - full_w / 2)) if align == "center" else start_x
        if remaining <= 0:
            break
        if remaining >= len(ln):
            shown = ln
            remaining -= len(ln)
            # Consume logical space/newline separator between wrapped lines
            if remaining > 0:
                remaining -= 1
        else:
            shown = ln[:remaining]
            remaining = 0
        if shown:
            draw.text((line_x, y), shown, font=font, fill=fill)
            shown_w = draw.textlength(shown, font=font)
            cursor_x = int(round(line_x + shown_w + 4))
            cursor_y = y
            last_drawn_y = y
        else:
            cursor_x = line_x
            cursor_y = y
            last_drawn_y = y

    if show_cursor:
        cur_h = int(font.size * 0.92)
        cur_y1 = cursor_y + int(font.size * 0.14)
        cur_y2 = cur_y1 + cur_h
        draw.rectangle([(cursor_x, cur_y1), (cursor_x + 3, cur_y2)], fill=C_GOLD_LIGHT)
    return last_drawn_y


def draw_9x16_scene_base(bg_color, kicker, headline, box_kicker, box_text, logo, wm):
    """Base estática de escenas 1..3 (Carbón/Bronce) dentro de zona segura x=64..936, y=304..1436."""
    W, H = 1080, 1920
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (92, 330), logo)
    draw_tracked(draw, (92, 420), kicker, get_font(24, "demibold"), C_GOLD, tracking=2.0)

    f_h = get_font(64, "demibold") if len(headline) <= 2 else get_font(58, "demibold")
    h_lh = 76 if len(headline) <= 2 else 68
    y = 462
    for ln in wrap_lines(draw, "\n".join(headline), f_h, 812):
        draw.text((92, y), ln, font=f_h, fill=C_WHITE)
        y += h_lh
    y += 14
    draw.line([(92, y), (208, y)], fill=C_GOLD, width=3)
    body_start_y = y + 32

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
    return canvas.convert("RGB"), body_start_y


def draw_9x16_closing_base(bg_color, kicker, portrait, logo_small, wm):
    """Base simétrica de Escena 4: rostro protagonista de Fabricio centrado en el eje seguro cx=500."""
    W, H = 1080, 1920
    cx = 500
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(wm, (cx - wm.size[0] // 2, 620), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)

    # Logo centrado
    lw, lh = logo_small.size
    canvas.paste(logo_small, (cx - lw // 2, 324), logo_small)

    # Kicker centrado con tracking
    f_k = get_font(22, "demibold")
    tracking = 2.0
    k_w = sum((draw.textbbox((0, 0), ch, font=f_k)[2] - draw.textbbox((0, 0), ch, font=f_k)[0]) + tracking for ch in kicker) - tracking
    draw_tracked(draw, (int(round(cx - k_w / 2)), 386), kicker, f_k, C_GOLD, tracking=tracking)

    # Retrato protagonista grande y centrado (y=426..966)
    pw, ph = portrait.size
    canvas.paste(portrait, (cx - pw // 2, 966 - ph), portrait)
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Filete dorado centrado
    draw.line([(430, 984), (570, 984)], fill=C_GOLD, width=3)

    # Footer institucional centrado
    draw.line([(92, 1244), (904, 1244)], fill=C_GOLD_BORDER, width=1)
    f_n = get_font(31, "medium")
    t_n = "Fabricio Rivas · Escribano Público"
    draw.text((int(round(cx - draw.textlength(t_n, font=f_n) / 2)), 1266), t_n, font=f_n, fill=C_WHITE)

    f_m = get_font(23, "regular")
    t_m = "Matrícula SCJ 17058/5 · Punta del Este y Maldonado"
    draw.text((int(round(cx - draw.textlength(t_m, font=f_m) / 2)), 1312), t_m, font=f_m, fill=C_PEARL)

    f_w = get_font(23, "medium")
    t_w = "WhatsApp +598 99 431 185"
    draw.text((int(round(cx - draw.textlength(t_w, font=f_w) / 2)), 1350), t_w, font=f_w, fill=C_GOLD)
    return canvas.convert("RGB")


def _total_typed_len(wrapped_lines: list[str]) -> int:
    if not wrapped_lines:
        return 0
    return sum(len(ln) for ln in wrapped_lines) + (len(wrapped_lines) - 1)


def _render_scene_frame(base_img, wrapped_lines, chars, start_x, start_y, font, fill, line_h, show_cursor, align="left", center_x=500):
    img = base_img.copy()
    d = ImageDraw.Draw(img, "RGBA")
    draw_typed_lines(d, wrapped_lines, chars, start_x, start_y, font, fill, line_h, show_cursor=show_cursor, align=align, center_x=center_x)
    return img


def build_reel_mp4(out_dir, scenes, closing_scene, audio_ins_mp3, audio_vo_mp3, logo, wm):
    fps = 24
    total_dur = 28.0
    n_frames = int(round(total_dur * fps))  # 672 cuadros
    out_mp4 = os.path.join(out_dir, "reel.mp4")

    # Pre-render 4 bases estáticas y pre-envolver textos para tipeo estable sin saltos de línea
    probe_draw = ImageDraw.Draw(Image.new("RGB", (1080, 1920), C_CARBON))
    f_body = get_font(42, "regular")
    f_close = get_font(48, "demibold")

    scene_data = []
    for sc in scenes:
        base_img, body_y = draw_9x16_scene_base(
            sc["bg"], sc["kicker"], sc["headline"],
            sc["box_kicker"], sc["box_text"], logo, wm
        )
        wrapped = wrap_lines(probe_draw, sc["body"], f_body, 808)
        end_y = body_y + len(wrapped) * 54
        assert end_y <= 1020, f"Reel body overflow: end_y={end_y}"
        scene_data.append({
            "base": base_img,
            "wrapped": wrapped,
            "total_chars": _total_typed_len(wrapped),
            "body_y": body_y,
            "start": sc["start"],
            "end": sc["end"],
            "type_start": sc["type_start"],
            "type_end": sc["type_end"],
            "font": f_body,
            "fill": C_PEARL,
            "line_h": 54,
            "align": "left",
            "start_x": 92,
            "center_x": 500,
        })

    logo_small = load_logo(48)
    close_base = draw_9x16_closing_base(
        closing_scene["bg"], closing_scene["kicker"],
        closing_scene["portrait"], logo_small, wm
    )
    close_wrapped = wrap_lines(probe_draw, closing_scene["body"], f_close, 780)
    close_end_y = 1006 + len(close_wrapped) * 58
    assert close_end_y <= 1228, f"Reel closing text overflow: close_end_y={close_end_y}"
    close_data = {
        "base": close_base,
        "wrapped": close_wrapped,
        "total_chars": _total_typed_len(close_wrapped),
        "body_y": 1006,
        "start": closing_scene["start"],
        "end": closing_scene["end"],
        "type_start": closing_scene["type_start"],
        "type_end": closing_scene["type_end"],
        "font": f_close,
        "fill": C_WHITE,
        "line_h": 58,
        "align": "center",
        "start_x": 92,
        "center_x": 500,
    }
    all_scenes = scene_data + [close_data]
    carbon_end_img = Image.new("RGB", (1080, 1920), C_CARBON)

    # Ventanas de crossfade suave entre escenas
    transitions = [
        (0, 1, 6.15, 6.60),
        (1, 2, 12.55, 13.00),
        (2, 3, 18.85, 19.45),
    ]

    def frame_for_scene(s_idx: int, t: float, frame_i: int):
        sd = all_scenes[s_idx]
        if t < sd["type_start"]:
            chars = 0
            show_cur = False
        elif t <= sd["type_end"]:
            p = (t - sd["type_start"]) / max(0.01, sd["type_end"] - sd["type_start"])
            chars = max(1, int(round(p * sd["total_chars"])))
            show_cur = True
        else:
            chars = sd["total_chars"]
            # En pausa final de la última escena, ocultar cursor antes del fade-out
            if s_idx == 3 and t >= 25.4:
                show_cur = False
            else:
                show_cur = ((frame_i // 10) % 2) == 0
        key = (s_idx, chars, show_cur)
        if key not in cache:
            cache[key] = _render_scene_frame(
                sd["base"], sd["wrapped"], chars, sd["start_x"], sd["body_y"],
                sd["font"], sd["fill"], sd["line_h"], show_cur,
                align=sd["align"], center_x=sd["center_x"],
            )
        return cache[key]

    with tempfile.TemporaryDirectory() as tmpdir:
        cache = {}
        for i in range(n_frames):
            t = i / fps
            img = None
            for idx_a, idx_b, xf_s, xf_e in transitions:
                if xf_s <= t < xf_e:
                    alpha = (t - xf_s) / (xf_e - xf_s)
                    alpha_smooth = alpha * alpha * (3.0 - 2.0 * alpha)
                    img_a = frame_for_scene(idx_a, t, i)
                    img_b = frame_for_scene(idx_b, t, i)
                    img = Image.blend(img_a, img_b, alpha_smooth)
                    break

            if img is None:
                if t < 6.60:
                    s_idx = 0
                elif t < 13.00:
                    s_idx = 1
                elif t < 19.45:
                    s_idx = 2
                else:
                    s_idx = 3
                img = frame_for_scene(s_idx, t, i)

            # Cierre visual suave hacia carbón sólido (26.10s -> 27.70s), hold 27.70..28.00s
            if t >= 26.10:
                if t >= 27.70:
                    img = carbon_end_img
                else:
                    p = (t - 26.10) / (27.70 - 26.10)
                    p_smooth = p * p * (3.0 - 2.0 * p)
                    img = Image.blend(img, carbon_end_img, p_smooth)

            img.save(os.path.join(tmpdir, f"f_{i:04d}.jpg"), "JPEG", quality=92)

        cmd = [
            FFMPEG_BIN, "-y",
            "-framerate", str(fps),
            "-i", os.path.join(tmpdir, "f_%04d.jpg"),
            "-i", audio_ins_mp3,
            "-i", audio_vo_mp3,
            "-filter_complex",
            (
                "[1:a]atrim=0:28.0,asetpts=PTS-STARTPTS,equalizer=f=350:t=q:w=1:g=1.8,"
                "volume='if(between(t,19.0,19.55), 0.92-(t-19.0)*0.91, "
                "if(between(t,19.55,25.05), 0.42, "
                "if(between(t,25.05,25.8), 0.42+(t-25.05)*0.56, 0.92)))':eval=frame,"
                "afade=t=in:st=0:d=0.6,afade=t=out:st=25.2:d=2.8[music];"
                "[2:a]adelay=19600|19600,volume=1.35[vo];"
                "[music][vo]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
                "alimiter=limit=0.93:level=disabled[aout]"
            ),
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-preset", "medium", "-crf", "22",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
            out_mp4,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        preview_specs = [
            ("preview_reel_0s.jpg", "0.15"),
            ("preview_reel_2s.jpg", "2.1"),
            ("preview_reel_9s.jpg", "8.3"),
            ("preview_reel_16s.jpg", "14.8"),
            ("preview_reel_22s.jpg", "22.8"),
            ("preview_reel_27s.jpg", "27.1"),
        ]
        previews = []
        for fname, ts in preview_specs:
            p_path = os.path.join(out_dir, fname)
            subprocess.run([FFMPEG_BIN, "-y", "-ss", ts, "-i", out_mp4, "-vframes", "1", p_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            previews.append(p_path)
    return [out_mp4] + previews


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
    portrait_reel = extract_clean_portrait(540)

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

    # Reel 9:16 (4 escenas con crossfade, tipeo vivo + cursor dorado, rostro centrado + Audio V4 + locución Tomás · 28.0s)
    reel_outputs = build_reel_mp4(
        OUT_DIR,
        [
            {
                "bg": C_CARBON,
                "kicker": "SALUDO DE FIESTAS · PUNTA DEL ESTE",
                "headline": ["Gracias por la confianza", "y felices fiestas"],
                "body": "Detrás de cada firma y cada consulta de este año hubo una inversión, un cambio de etapa o un proyecto que requería claridad.",
                "box_kicker": "CIERRE DE 2026",
                "box_text": "Punta del Este y Maldonado · Atención directa del Escribano Público",
                "start": 0.00,
                "end": 6.60,
                "type_start": 0.50,
                "type_end": 3.70,
            },
            {
                "bg": C_BRONZE,
                "kicker": "CLIENTES Y CORREDORES INMOBILIARIOS",
                "headline": ["Con quienes he trabajado", "este año: ¡gracias!"],
                "body": "Que tengamos nuevos proyectos y buenas decisiones en el futuro.",
                "box_kicker": "COMPROMISO COMPARTIDO",
                "box_text": "Cada operación merece rigor jurídico y trato cercano en cada etapa.",
                "start": 6.60,
                "end": 13.00,
                "type_start": 6.80,
                "type_end": 9.60,
            },
            {
                "bg": C_CARBON,
                "kicker": "RESPALDO NOTARIAL EN URUGUAY",
                "headline": ["Respaldo notarial", "en Punta del Este"],
                "body": "Del respaldo notarial en Punta del Este, me seguiré encargando de manera personal.",
                "box_kicker": "ATENCIÓN DIRECTA",
                "box_text": "Criterio notarial y trato cercano durante todo el próximo año.",
                "start": 13.00,
                "end": 19.40,
                "type_start": 13.20,
                "type_end": 16.00,
            },
        ],
        {
            "bg": C_CARBON,
            "kicker": "FABRICIO RIVAS · ESCRIBANO PÚBLICO",
            "body": "Muy felices fiestas y excelente comienzo de año.",
            "portrait": portrait_reel,
            "start": 19.45,
            "end": 28.00,
            "type_start": 19.75,
            "type_end": 22.75,
        },
        AUDIO_INS, AUDIO_VO, logo, wm,
    )
    mp4 = reel_outputs[0]
    images.extend(reel_outputs[1:])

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
