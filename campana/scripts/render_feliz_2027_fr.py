#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial del Pack Año Nuevo 2027 · Fabricio Rivas · Escribano Público
Usa videos propios de playa de Punta del Este (grabaciones originales de Ariana, 0% terceros).
Destino: sitio/campana/tanda_10_feliz_2027_es/
- Carrusel 4:5 (0.jpg .. 3.jpg): sin badges 01/04, sin kickers, sin cajas
- Reel 9:16 (reel.mp4, 28.0s, 24fps, 3 escenas con video real PDE bajo velo oscuro,
  tipeo vivo + cursor dorado, cierre desde 0:20 con rostro centrado + destello dorado sutil
  + Audio V4 con locución oficial + cierre congelado SIN fundido a negro)
- Placa única 4:5 para envío 1 a 1 por WhatsApp (whatsapp_saludo_2027_1080x1350.jpg)
- Story 9:16 (story_sticker_1080x1920.jpg)
- Estado de WhatsApp 9:16 (whatsapp_status_1080x1920.jpg)
- Placa Google Business Profile 700x700 (gbp_700x700.jpg)
"""

import math
import os
import subprocess
import tempfile
from collections import deque
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()

SITIO_DIR = "/Users/arianawajntraub/Documents/antigravity/elegant-bardeen/sitio"
OUT_DIR = os.path.join(SITIO_DIR, "campana", "tanda_10_feliz_2027_es")
LOGO_PATH = os.path.join(SITIO_DIR, "images", "fr logo transparente fondo dorado FR escribano fabricio rivas.png")
PORTRAIT_PATH = os.path.join(SITIO_DIR, "images", "fabricio-real-estate.webp")
AUDIO_INS = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "v4_cafe_del_mar_rhodes_sax_instrumental.mp3")
AUDIO_VO = os.path.join(SITIO_DIR, "campana", "musica_fabricio", "locucion_tomas_ar.mp3")
FONT_PATH = "/System/Library/Fonts/Avenir Next.ttc"

# Videos propios de playa / costa de Punta del Este (Whimsy POV · 🟢 Propio 100%)
CLIP_1_PATH = "/Users/arianawajntraub/Documents/antigravity/6 - WHIMSY POV/web/loops/sol_pde_muralla_horizonte_9x16.mp4"
CLIP_2_PATH = "/Users/arianawajntraub/Documents/antigravity/6 - WHIMSY POV/web/loops/sol_pde_espuma_mar_rocas.mp4"

for req in (LOGO_PATH, PORTRAIT_PATH, AUDIO_INS, AUDIO_VO, FONT_PATH, CLIP_1_PATH, CLIP_2_PATH):
    assert os.path.exists(req), f"Falta activo requerido: {req}"

os.makedirs(OUT_DIR, exist_ok=True)

C_CARBON = (16, 16, 15)        # #10100f
C_BRONZE = (31, 27, 20)        # Bronce oscuro controlado (luma <= 39)
C_GOLD = (196, 173, 122)       # #c4ad7a
C_GOLD_BORDER = (118, 105, 76)
C_GOLD_LIGHT = (214, 192, 138)
C_WHITE = (248, 247, 244)      # #f8f7f4
C_PEARL = (244, 241, 234)      # #f4f1ea (alto contraste sobre video velado)
C_MUTED = (182, 178, 168)


def get_font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    idx_map = {"bold": 0, "demibold": 2, "medium": 5, "regular": 7}
    return ImageFont.truetype(FONT_PATH, size, index=idx_map.get(weight, 7))


def load_logo(target_height: int = 64) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    w, h = logo.size
    return logo.resize((int(w * (target_height / h)), target_height), Image.Resampling.LANCZOS)


def make_watermark(size: int = 420, opacity: float = 0.035) -> Image.Image:
    wm = load_logo(target_height=size)
    r, g, b, a = wm.split()
    return Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * opacity))))


def extract_clean_portrait(target_h: int = 565) -> Image.Image:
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


def make_vertical_veil(w: int, h: int, tint_rgb: tuple[int, int, int], top_a: int, mid_a: int, bot_a: int) -> Image.Image:
    """Genera un velo degradado vertical RGBA para mantener legibilidad total y luma <= 39."""
    alpha_col = Image.new("L", (1, h), 0)
    apx = alpha_col.load()
    # Más denso arriba (texto) y abajo (footer); ventana más abierta en zona media (mar/horizonte)
    for idx in range(h):
        y = idx / max(1, h - 1)
        if y <= 0.28:
            t = y / 0.28
            a = top_a + (mid_a + 24 - top_a) * (t * t)
        elif y <= 0.56:
            t = (y - 0.28) / 0.28
            a = (mid_a + 24) + (mid_a - (mid_a + 24)) * math.sin(t * math.pi * 0.5)
        elif y <= 0.72:
            t = (y - 0.56) / 0.16
            a = mid_a + (bot_a - 18 - mid_a) * (t * t)
        else:
            t = (y - 0.72) / 0.28
            a = (bot_a - 18) + (bot_a - (bot_a - 18)) * t
        apx[0, idx] = int(max(0, min(255, round(a))))
    alpha_mask = alpha_col.resize((w, h), Image.Resampling.NEAREST)
    veil = Image.new("RGBA", (w, h), tint_rgb + (255,))
    veil.putalpha(alpha_mask)
    return veil


def grade_beach_frame(
    im_rgb: Image.Image,
    tint_rgb: tuple[int, int, int],
    veil_rgba: Image.Image,
    sat: float = 0.42,
    bright: float = 0.46,
    contrast: float = 1.08,
) -> Image.Image:
    """Aplica grading editorial oscuro al frame de playa de Punta del Este para lectura perfecta."""
    img = ImageEnhance.Color(im_rgb).enhance(sat)
    img = ImageEnhance.Brightness(img).enhance(bright)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    return Image.alpha_composite(img.convert("RGBA"), veil_rgba).convert("RGB")


def render_newyear_sparkle_rgba(size: int = 84, glint_strength: float = 0.85) -> Image.Image:
    """Destello dorado minimalista de Año Nuevo (estrella 4 puntas + 2 micro-estrellas, supersampling 4x)."""
    ss = 4
    cw = size * 3 * ss
    ch = size * 2 * ss
    cx, cy = cw // 2, ch // 2

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # Halo ambiental cálido difuminado en oro champán
    halo = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo, "RGBA")
    hr = int(size * 0.62 * ss)
    ha = int(round(36 + 52 * glint_strength))
    hd.ellipse([(cx - hr, cy - hr), (cx + hr, cy + hr)], fill=(196, 173, 122, ha))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=int(size * 0.34 * ss)))
    canvas = Image.alpha_composite(canvas, halo)

    star_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(star_layer, "RGBA")

    def draw_four_point_star(sx: float, sy: float, arm_v: float, arm_h: float, alpha_peak: int, draw_diags: bool = True):
        if arm_v < 2 or alpha_peak <= 4:
            return
        core = max(2, int(arm_v * 0.11))
        sd.ellipse([(sx - core, sy - core), (sx + core, sy + core)], fill=(254, 248, 224, alpha_peak))
        th = max(2.0, arm_v * 0.085)
        pts_v = [(sx, sy - arm_v), (sx + th, sy), (sx, sy + arm_v), (sx - th, sy)]
        pts_h = [(sx - arm_h, sy), (sx, sy + th * 0.92), (sx + arm_h, sy), (sx, sy - th * 0.92)]
        sd.polygon(pts_v, fill=(246, 232, 190, int(alpha_peak * 0.94)))
        sd.polygon(pts_h, fill=(238, 220, 168, int(alpha_peak * 0.88)))
        if draw_diags:
            d_arm = arm_v * 0.36
            d_th = max(1.2, th * 0.45)
            for ang in (math.pi / 4, -math.pi / 4):
                ux, uy = math.cos(ang), math.sin(ang)
                px, py = -uy * d_th, ux * d_th
                pts_d = [
                    (sx - ux * d_arm, sy - uy * d_arm),
                    (sx + px, sy + py),
                    (sx + ux * d_arm, sy + uy * d_arm),
                    (sx - px, sy - py),
                ]
                sd.polygon(pts_d, fill=(224, 200, 142, int(alpha_peak * 0.62)))

    scale = 0.78 + 0.24 * glint_strength
    alpha_main = int(round(170 + 82 * glint_strength))
    draw_four_point_star(cx, cy, size * 0.48 * ss * scale, size * 0.42 * ss * scale, alpha_main, draw_diags=True)

    # Dos micro-estrellas asimétricas estilo joyería
    side_a = int(round(85 + 135 * (glint_strength ** 1.15)))
    draw_four_point_star(
        cx + size * 0.78 * ss, cy - size * 0.24 * ss,
        size * 0.19 * ss * (0.85 + 0.22 * glint_strength),
        size * 0.16 * ss * (0.85 + 0.22 * glint_strength),
        side_a, draw_diags=False,
    )
    draw_four_point_star(
        cx - size * 0.72 * ss, cy + size * 0.22 * ss,
        size * 0.15 * ss * (0.90 + 0.18 * (1.0 - glint_strength * 0.4)),
        size * 0.13 * ss * (0.90 + 0.18 * (1.0 - glint_strength * 0.4)),
        int(round(side_a * 0.80)), draw_diags=False,
    )

    canvas = Image.alpha_composite(canvas, star_layer)
    return canvas.resize((max(1, cw // ss), max(1, ch // ss)), Image.Resampling.LANCZOS)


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
    if chars_to_show <= 0 and not show_cursor:
        return
    remaining = max(0, chars_to_show)
    cursor_x, cursor_y = (center_x if align == "center" else start_x), start_y

    for idx, ln in enumerate(wrapped_lines):
        y = start_y + idx * line_h
        full_w = draw.textlength(ln, font=font) if align == "center" else 0
        line_x = int(round(center_x - full_w / 2)) if align == "center" else start_x
        if remaining <= 0:
            break
        if remaining >= len(ln):
            shown = ln
            remaining -= len(ln)
            if remaining > 0:
                remaining -= 1
        else:
            shown = ln[:remaining]
            remaining = 0
        if shown:
            draw.text((line_x, y), shown, font=font, fill=fill)
            cursor_x = int(round(line_x + draw.textlength(shown, font=font) + 4))
            cursor_y = y
        else:
            cursor_x = line_x
            cursor_y = y

    if show_cursor:
        cur_h = int(font.size * 0.92)
        cur_y1 = cursor_y + int(font.size * 0.14)
        draw.rectangle([(cursor_x, cur_y1), (cursor_x + 3, cur_y1 + cur_h)], fill=C_GOLD_LIGHT)


def _total_typed_len(wrapped_lines: list[str]) -> int:
    if not wrapped_lines:
        return 0
    return sum(len(ln) for ln in wrapped_lines) + (len(wrapped_lines) - 1)


def extract_frames_to_dir(clip_path: str, out_subdir: str, fps: int, max_frames: int, w: int = 1080, h: int = 1920):
    os.makedirs(out_subdir, exist_ok=True)
    cmd = [
        FFMPEG_BIN, "-y",
        "-i", clip_path,
        "-vf", f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}",
        "-frames:v", str(max_frames),
        "-q:v", "2",
        os.path.join(out_subdir, "bg_%04d.jpg"),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    files = sorted(f for f in os.listdir(out_subdir) if f.endswith(".jpg"))
    assert len(files) >= max_frames - 2, f"Muy pocos cuadros extraídos de {clip_path}: {len(files)} < {max_frames}"
    return [os.path.join(out_subdir, f) for f in files]


def extract_single_frame(clip_path: str, ts_sec: float, w: int, h: int) -> Image.Image:
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tf:
        tmp_jpg = tf.name
    try:
        cmd = [
            FFMPEG_BIN, "-y",
            "-ss", f"{ts_sec:.2f}",
            "-i", clip_path,
            "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}",
            "-vframes", "1",
            "-q:v", "2",
            tmp_jpg,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return Image.open(tmp_jpg).convert("RGB").copy()
    finally:
        if os.path.exists(tmp_jpg):
            os.remove(tmp_jpg)


def make_reel_overlay_rgba(headline_specs, logo, wm_opacity=0.025) -> tuple[Image.Image, int]:
    """Overlay transparente RGBA con marco dorado, logo, titulares y footer limpio dentro de x=64..936, y=304..1436."""
    W, H = 1080, 1920
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wm = make_watermark(420, opacity=wm_opacity)
    ov.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    d = ImageDraw.Draw(ov, "RGBA")
    d.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)
    ov.paste(logo, (96, 336), logo)

    y = 432
    for text, fsize, lh, color in headline_specs:
        fh = get_font(fsize, "demibold")
        for ln in wrap_lines(d, text, fh, 808):
            d.text((96, y), ln, font=fh, fill=color)
            y += lh
    y += 20
    d.line([(96, y), (226, y)], fill=C_GOLD, width=4)
    body_start_y = y + 40

    d.line([(96, 1296), (904, 1296)], fill=C_GOLD_BORDER, width=1)
    d.text((96, 1314), "Fabricio Rivas · Escribano Público", font=get_font(34, "medium"), fill=C_WHITE)
    f_sub = get_font(26, "regular")
    sub_txt = "SCJ 17058/5 · Punta del Este y Maldonado"
    assert 96 + d.textlength(sub_txt, font=f_sub) <= 908, "Reel footer sub overflow"
    d.text((96, 1362), sub_txt, font=f_sub, fill=C_MUTED)
    return ov, body_start_y


def build_closing_base_with_horizon(bg_frame_rgb: Image.Image, portrait: Image.Image, logo_small: Image.Image, wm: Image.Image) -> Image.Image:
    """Escena 3 (desde 0:20): Carbón profundo + textura marina sutil al 12% + rostro centrado grande de Fabricio."""
    W, H = 1080, 1920
    cx = 500
    subtle_sea = ImageEnhance.Color(bg_frame_rgb).enhance(0.18)
    subtle_sea = ImageEnhance.Brightness(subtle_sea).enhance(0.35)
    canvas = Image.blend(Image.new("RGB", (W, H), C_CARBON), subtle_sea, 0.12).convert("RGBA")

    canvas.paste(wm, (cx - wm.size[0] // 2, 620), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)

    lw, lh = logo_small.size
    canvas.paste(logo_small, (cx - lw // 2, 322), logo_small)

    pw, ph = portrait.size
    canvas.paste(portrait, (cx - pw // 2, 958 - ph), portrait)
    draw = ImageDraw.Draw(canvas, "RGBA")

    draw.line([(430, 974), (570, 974)], fill=C_GOLD, width=3)

    draw.line([(92, 1244), (904, 1244)], fill=C_GOLD_BORDER, width=1)
    f_n = get_font(34, "medium")
    t_n = "Fabricio Rivas · Escribano Público"
    draw.text((int(round(cx - draw.textlength(t_n, font=f_n) / 2)), 1262), t_n, font=f_n, fill=C_WHITE)

    f_m = get_font(26, "regular")
    t_m = "SCJ 17058/5 · Punta del Este y Maldonado"
    draw.text((int(round(cx - draw.textlength(t_m, font=f_m) / 2)), 1312), t_m, font=f_m, fill=C_PEARL)

    f_w = get_font(26, "medium")
    t_w = "WhatsApp +598 99 431 185"
    draw.text((int(round(cx - draw.textlength(t_w, font=f_w) / 2)), 1354), t_w, font=f_w, fill=C_GOLD)
    return canvas.convert("RGB")


def draw_footer_4x5(draw, subline: str, centered: bool = False):
    W = 1080
    draw.line([(96, 1044), (W - 96, 1044)], fill=C_GOLD_BORDER, width=1)
    f_name = get_font(34, "medium")
    f_sub = get_font(25, "regular")
    name_txt = "Fabricio Rivas · Escribano Público"
    if centered:
        draw.text((int(round(W / 2 - draw.textlength(name_txt, font=f_name) / 2)), 1062), name_txt, font=f_name, fill=C_WHITE)
        draw.text((int(round(W / 2 - draw.textlength(subline, font=f_sub) / 2)), 1108), subline, font=f_sub, fill=C_MUTED)
    else:
        draw.text((96, 1062), name_txt, font=f_name, fill=C_WHITE)
        draw.text((96, 1108), subline, font=f_sub, fill=C_MUTED)


def render_4x5_beach_or_dark_card(out_path, bg_rgb: Image.Image, headline_specs, body: str, footer_sub: str, logo: Image.Image, wm: Image.Image, body_size=52, body_lh=66):
    W, H = 1080, 1350
    c = bg_rgb.convert("RGBA")
    c.paste(wm, ((W - wm.size[0]) // 2, (H - wm.size[1]) // 2 + 20), wm)
    d = ImageDraw.Draw(c, "RGBA")
    d.rectangle([(48, 48), (W - 48, H - 48)], outline=C_GOLD_BORDER, width=1)
    c.paste(logo, (96, 188), logo)

    y = 316
    for txt, fsize, lh, color in headline_specs:
        fh = get_font(fsize, "demibold")
        for ln in wrap_lines(d, txt, fh, 888):
            d.text((96, y), ln, font=fh, fill=color)
            y += lh
    y += 24
    d.line([(96, y), (228, y)], fill=C_GOLD, width=4)
    if body:
        ty = y + 38
        fb = get_font(body_size, "regular")
        for ln in wrap_lines(d, body, fb, 888):
            d.text((96, ty), ln, font=fb, fill=C_PEARL)
            ty += body_lh
        assert ty <= 1018, f"Body overflow in {os.path.basename(out_path)}: ty={ty}"
    else:
        assert y <= 1010, f"Statement overflow in {os.path.basename(out_path)}: y={y}"
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_4x5_centered_portrait_2027(out_path, bg_sea_rgb: Image.Image, statement: str, footer_sub: str, wm: Image.Image, portrait: Image.Image):
    W, H = 1080, 1350
    cx = W // 2
    subtle = ImageEnhance.Color(bg_sea_rgb).enhance(0.18)
    subtle = ImageEnhance.Brightness(subtle).enhance(0.35)
    c = Image.blend(Image.new("RGB", (W, H), C_CARBON), subtle, 0.12).convert("RGBA")
    c.paste(wm, (cx - wm.size[0] // 2, 460), wm)
    d = ImageDraw.Draw(c, "RGBA")
    d.rectangle([(48, 48), (W - 48, 1302)], outline=C_GOLD_BORDER, width=1)
    logo_c = load_logo(target_height=50)
    c.paste(logo_c, (cx - logo_c.size[0] // 2, 188), logo_c)

    pw, ph = portrait.size
    c.paste(portrait, (cx - pw // 2, 760 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")
    d.line([(cx - 72, 782), (cx + 72, 782)], fill=C_GOLD, width=3)

    f_s = get_font(56, "demibold")
    y = 808
    for ln in wrap_lines(d, statement, f_s, 860):
        lw = d.textlength(ln, font=f_s)
        d.text((int(round(cx - lw / 2)), y), ln, font=f_s, fill=C_WHITE)
        y += 66
    assert y <= 956, f"Centered portrait overflow in {os.path.basename(out_path)}: y={y}"

    sp = render_newyear_sparkle_rgba(size=72, glint_strength=0.95)
    sw, sh = sp.size
    c.paste(sp, (cx - sw // 2, 996 - sh // 2), sp)
    d = ImageDraw.Draw(c, "RGBA")

    draw_footer_4x5(d, footer_sub, centered=True)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_4x5_wa_card_2027(out_path, bg_rgb: Image.Image, headline_specs, body: str, footer_sub: str, logo: Image.Image, wm: Image.Image, portrait: Image.Image):
    W, H = 1080, 1350
    c = bg_rgb.convert("RGBA")
    c.paste(wm, ((W - wm.size[0]) // 2, (H - wm.size[1]) // 2 + 20), wm)
    d = ImageDraw.Draw(c, "RGBA")
    d.rectangle([(48, 48), (W - 48, H - 48)], outline=C_GOLD_BORDER, width=1)
    c.paste(logo, (96, 188), logo)
    pw, ph = portrait.size
    c.paste(portrait, (W - pw - 36, 1044 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")

    y = 288
    for txt, fsize, lh, color in headline_specs:
        fh = get_font(fsize, "demibold")
        for ln in wrap_lines(d, txt, fh, 490):
            d.text((96, y), ln, font=fh, fill=color)
            y += lh
    y += 18
    d.line([(96, y), (208, y)], fill=C_GOLD, width=4)
    y += 30
    fb = get_font(33, "regular")
    for ln in wrap_lines(d, body, fb, 490):
        if ln == "":
            y += 19
        else:
            d.text((96, y), ln, font=fb, fill=C_PEARL)
            y += 43
    assert y <= 1030, f"WA 2027 card overflow: y={y}"
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_9x16_beach_card(out_path, bg_rgb: Image.Image, headline_specs, body_text: str, logo: Image.Image, wm: Image.Image):
    W, H = 1080, 1920
    s = bg_rgb.convert("RGBA")
    s.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    ds = ImageDraw.Draw(s, "RGBA")
    ds.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    s.paste(logo, (96, 336), logo)

    sy = 438
    for txt, fsize, lh, color in headline_specs:
        fh = get_font(fsize, "demibold")
        for ln in wrap_lines(ds, txt, fh, 856):
            ds.text((96, sy), ln, font=fh, fill=color)
            sy += lh
    sy += 24
    ds.line([(96, sy), (226, sy)], fill=C_GOLD, width=4)
    sy += 40
    fb = get_font(50, "regular")
    for ln in wrap_lines(ds, body_text, fb, 856):
        if ln == "":
            sy += 28
        else:
            ds.text((96, sy), ln, font=fb, fill=C_PEARL)
            sy += 64
    assert sy <= 1265, f"9x16 card overflow in {os.path.basename(out_path)}: sy={sy}"
    ds.line([(96, 1296), (W - 96, 1296)], fill=C_GOLD_BORDER, width=1)
    ds.text((96, 1314), "Fabricio Rivas · Escribano Público", font=get_font(34, "medium"), fill=C_WHITE)
    ds.text((96, 1362), "SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(25, "regular"), fill=C_MUTED)
    s.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def render_gbp_700_2027(out_path, bg_rgb: Image.Image):
    g_w, g_h = 700, 700
    g = bg_rgb.convert("RGBA")
    wm_s = make_watermark(size=280, opacity=0.025)
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    logo_s = load_logo(target_height=42)
    g.paste(logo_s, (52, 48), logo_s)

    f_g1 = get_font(62, "demibold")
    f_g2 = get_font(42, "demibold")
    dg.text((52, 132), "Feliz 2027", font=f_g1, fill=C_WHITE)
    dg.text((52, 206), "desde Punta del Este", font=f_g2, fill=C_GOLD_LIGHT)
    dg.line([(52, 272), (160, 272)], fill=C_GOLD, width=3)
    gy = 300
    fgb = get_font(32, "regular")
    for ln in wrap_lines(dg, "En 2027 sigo acompañando cada operación tuya en Uruguay de forma directa.", fgb, 596):
        dg.text((52, gy), ln, font=fgb, fill=C_PEARL)
        gy += 42
    assert gy <= 560, f"GBP overflow: gy={gy}"
    dg.line([(52, 584), (648, 584)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 602), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(21, "medium"), fill=C_WHITE)
    dg.text((52, 636), "Punta del Este y Maldonado · +598 99 431 185", font=get_font(18, "regular"), fill=C_MUTED)
    g.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def build_reel_2027_mp4(out_dir, logo, wm, portrait_reel):
    fps = 24
    total_dur = 28.0
    n_frames = int(round(total_dur * fps))  # 672 cuadros
    out_mp4 = os.path.join(out_dir, "reel.mp4")

    veil_s1 = make_vertical_veil(1080, 1920, C_CARBON, top_a=232, mid_a=170, bot_a=232)
    veil_s2 = make_vertical_veil(1080, 1920, C_BRONZE, top_a=234, mid_a=184, bot_a=234)

    ov1, body_y1 = make_reel_overlay_rgba([
        ("Feliz 2027", 88, 96, C_WHITE),
        ("desde Punta del Este", 60, 74, C_GOLD_LIGHT),
    ], logo)
    ov2, body_y2 = make_reel_overlay_rgba([
        ("Un año nuevo para", 70, 82, C_WHITE),
        ("construir con respaldo", 70, 82, C_WHITE),
    ], logo)

    probe_draw = ImageDraw.Draw(Image.new("RGB", (1080, 1920), C_CARBON))
    f_b1 = get_font(56, "regular")
    f_b2 = get_font(50, "regular")
    f_close = get_font(54, "demibold")

    p1_w = wrap_lines(probe_draw, "Que este nuevo año encuentre tus proyectos con rumbo claro y buenas decisiones.", f_b1, 808)
    assert body_y1 + len(p1_w) * 72 <= 1265, "Reel Scene 1 overflow"

    p2a_w = wrap_lines(probe_draw, "Cada inversión, contrato o firma merece tranquilidad desde el primer paso.", f_b2, 808)
    p2b_w = wrap_lines(probe_draw, "En 2027 sigo acompañando cada operación tuya en Uruguay de forma directa.", f_b2, 808)
    p2a_y = body_y2
    p2b_y = p2a_y + len(p2a_w) * 64 + 32
    assert p2b_y + len(p2b_w) * 64 <= 1265, f"Reel Scene 2 overflow: {p2b_y + len(p2b_w) * 64}"

    close_w = wrap_lines(probe_draw, "Muy feliz 2027 y un gran año para tus proyectos.", f_close, 790)
    assert 996 + len(close_w) * 64 <= 1230, "Reel Scene 3 overflow"

    scenes_cfg = [
        {
            "overlay": ov1,
            "font": f_b1,
            "line_h": 72,
            "fill": C_PEARL,
            "align": "left",
            "start_x": 96,
            "center_x": 500,
            "is_closing": False,
            "paras": [
                {"wrapped": p1_w, "total_chars": _total_typed_len(p1_w), "y": body_y1, "type_start": 0.50, "type_end": 4.30},
            ],
        },
        {
            "overlay": ov2,
            "font": f_b2,
            "line_h": 64,
            "fill": C_PEARL,
            "align": "left",
            "start_x": 96,
            "center_x": 500,
            "is_closing": False,
            "paras": [
                {"wrapped": p2a_w, "total_chars": _total_typed_len(p2a_w), "y": p2a_y, "type_start": 9.00, "type_end": 12.10},
                {"wrapped": p2b_w, "total_chars": _total_typed_len(p2b_w), "y": p2b_y, "type_start": 13.40, "type_end": 16.80},
            ],
        },
        {
            "overlay": None,
            "font": f_close,
            "line_h": 64,
            "fill": C_WHITE,
            "align": "center",
            "start_x": 96,
            "center_x": 500,
            "is_closing": True,
            "paras": [
                {"wrapped": close_w, "total_chars": _total_typed_len(close_w), "y": 996, "type_start": 19.90, "type_end": 22.80},
            ],
        },
    ]

    # Pre-cachear 16 fases de brillo sutil para el destello dorado de Año Nuevo
    n_glint = 16
    sparkle_phases = [
        render_newyear_sparkle_rgba(size=82, glint_strength=i / (n_glint - 1))
        for i in range(n_glint)
    ]

    with tempfile.TemporaryDirectory() as tmpdir:
        c1_files = extract_frames_to_dir(CLIP_1_PATH, os.path.join(tmpdir, "c1"), fps, 210)
        c2_files = extract_frames_to_dir(CLIP_2_PATH, os.path.join(tmpdir, "c2"), fps, 280)

        # Base de Escena 3 con horizonte sutil marino al 12%
        close_base = build_closing_base_with_horizon(
            Image.open(c1_files[min(96, len(c1_files) - 1)]).convert("RGB"),
            portrait_reel, load_logo(50), wm,
        )

        # Cache de capas de texto transparente RGBA por (s_idx, state_tuple)
        text_cache = {}

        def get_text_layer(s_idx: int, t: float, frame_i: int) -> Image.Image:
            sc = scenes_cfg[s_idx]
            paras = sc["paras"]
            active_idx = None
            for idx, p in enumerate(paras):
                if p["type_start"] <= t <= p["type_end"]:
                    active_idx = idx
                    break
            if active_idx is None:
                for idx in range(len(paras) - 1, -1, -1):
                    if t > paras[idx]["type_end"]:
                        active_idx = idx
                        break
            blink_on = ((frame_i // 10) % 2) == 0
            st_list = []
            for idx, p in enumerate(paras):
                if t < p["type_start"]:
                    chars, cur = 0, False
                elif t <= p["type_end"]:
                    prog = (t - p["type_start"]) / max(0.01, p["type_end"] - p["type_start"])
                    chars = max(1, int(round(prog * p["total_chars"])))
                    cur = True
                else:
                    chars = p["total_chars"]
                    if idx == active_idx:
                        cur = False if (sc["is_closing"] and t >= 23.6) else blink_on
                    else:
                        cur = False
                st_list.append((idx, chars, cur))
            key = (s_idx, tuple(st_list))
            if key not in text_cache:
                layer = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                d = ImageDraw.Draw(layer, "RGBA")
                for idx, chars, cur in st_list:
                    p = paras[idx]
                    draw_typed_lines(
                        d, p["wrapped"], chars, sc["start_x"], p["y"],
                        sc["font"], sc["fill"], sc["line_h"],
                        show_cursor=cur, align=sc["align"], center_x=sc["center_x"],
                    )
                text_cache[key] = layer
            return text_cache[key]

        def render_scene_at(s_idx: int, t: float, frame_i: int) -> Image.Image:
            if s_idx == 0:
                bg_idx = min(len(c1_files) - 1, max(0, frame_i))
                bg = grade_beach_frame(
                    Image.open(c1_files[bg_idx]).convert("RGB"),
                    C_CARBON, veil_s1, sat=0.40, bright=0.35, contrast=1.10,
                ).convert("RGBA")
                bg = Image.alpha_composite(bg, scenes_cfg[0]["overlay"])
                bg = Image.alpha_composite(bg, get_text_layer(0, t, frame_i))
                return bg.convert("RGB")
            elif s_idx == 1:
                c2_i = int(round((t - 8.05) * fps))
                bg_idx = min(len(c2_files) - 1, max(0, c2_i))
                bg = grade_beach_frame(
                    Image.open(c2_files[bg_idx]).convert("RGB"),
                    C_BRONZE, veil_s2, sat=0.36, bright=0.28, contrast=1.08,
                ).convert("RGBA")
                bg = Image.alpha_composite(bg, scenes_cfg[1]["overlay"])
                bg = Image.alpha_composite(bg, get_text_layer(1, t, frame_i))
                return bg.convert("RGB")
            else:
                out_rgba = close_base.convert("RGBA")
                out_rgba = Image.alpha_composite(out_rgba, get_text_layer(2, t, frame_i))
                if t >= 22.10:
                    fade_in = min(1.0, (t - 22.10) / 0.85)
                    fade_smooth = fade_in * fade_in * (3.0 - 2.0 * fade_in)
                    g_val = 0.50 + 0.50 * math.sin((t - 22.10) * (2.0 * math.pi / 2.4))
                    ph_i = min(n_glint - 1, max(0, int(round(g_val * (n_glint - 1)))))
                    sp = sparkle_phases[ph_i]
                    if fade_smooth < 0.999:
                        r_ch, g_ch, b_ch, a_ch = sp.split()
                        sp = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch.point(lambda p: int(p * fade_smooth))))
                    sw, sh = sp.size
                    out_rgba.paste(sp, (500 - sw // 2, 1188 - sh // 2), sp)
                return out_rgba.convert("RGB")

        out_frames_dir = os.path.join(tmpdir, "out")
        os.makedirs(out_frames_dir, exist_ok=True)
        transitions = [(0, 1, 8.05, 8.65), (1, 2, 19.00, 19.60)]

        # Cierre congelado: después de 23.6s solo pulsa sutilmente el destello dorado; cero fundido a negro
        for i in range(n_frames):
            t = i / fps
            img = None
            for idx_a, idx_b, xf_s, xf_e in transitions:
                if xf_s <= t < xf_e:
                    alpha = (t - xf_s) / (xf_e - xf_s)
                    a_s = alpha * alpha * (3.0 - 2.0 * alpha)
                    img = Image.blend(render_scene_at(idx_a, t, i), render_scene_at(idx_b, t, i), a_s)
                    break
            if img is None:
                s_idx = 0 if t < 8.65 else (1 if t < 19.60 else 2)
                img = render_scene_at(s_idx, t, i)
            img.save(os.path.join(out_frames_dir, f"f_{i:04d}.jpg"), "JPEG", quality=92)

        cmd = [
            FFMPEG_BIN, "-y",
            "-framerate", str(fps),
            "-i", os.path.join(out_frames_dir, "f_%04d.jpg"),
            "-i", AUDIO_INS,
            "-i", AUDIO_VO,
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
            ("preview_reel_2s.jpg", "2.6"),
            ("preview_reel_9s.jpg", "10.6"),
            ("preview_reel_16s.jpg", "15.6"),
            ("preview_reel_22s.jpg", "23.0"),
            ("preview_reel_27s.jpg", "27.6"),
        ]
        previews = []
        for fname, ts in preview_specs:
            p_path = os.path.join(out_dir, fname)
            subprocess.run([FFMPEG_BIN, "-y", "-ss", ts, "-i", out_mp4, "-vframes", "1", p_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            previews.append(p_path)
    return [out_mp4] + previews


def main():
    logo = load_logo(64)
    wm = make_watermark(420, opacity=0.030)
    portrait_4x5 = extract_clean_portrait(510)
    portrait_wa = extract_clean_portrait(520)
    portrait_reel = extract_clean_portrait(565)

    # Extraer frames limpios de alta calidad para las piezas estáticas
    raw_c1_4x5 = extract_single_frame(CLIP_1_PATH, 3.0, 1080, 1350)
    raw_c2_4x5 = extract_single_frame(CLIP_2_PATH, 3.0, 1080, 1350)
    raw_c1_9x16 = extract_single_frame(CLIP_1_PATH, 3.0, 1080, 1920)
    raw_c2_9x16 = extract_single_frame(CLIP_2_PATH, 3.0, 1080, 1920)
    raw_c1_700 = extract_single_frame(CLIP_1_PATH, 3.0, 700, 700)

    veil_4x5_c = make_vertical_veil(1080, 1350, C_CARBON, top_a=232, mid_a=172, bot_a=232)
    veil_4x5_b = make_vertical_veil(1080, 1350, C_BRONZE, top_a=234, mid_a=186, bot_a=234)
    veil_9x16_c = make_vertical_veil(1080, 1920, C_CARBON, top_a=232, mid_a=170, bot_a=232)
    veil_9x16_b = make_vertical_veil(1080, 1920, C_BRONZE, top_a=234, mid_a=184, bot_a=234)
    veil_700_c = make_vertical_veil(700, 700, C_CARBON, top_a=232, mid_a=176, bot_a=232)

    bg_c1_4x5 = grade_beach_frame(raw_c1_4x5, C_CARBON, veil_4x5_c, sat=0.40, bright=0.35, contrast=1.10)
    bg_c2_4x5 = grade_beach_frame(raw_c2_4x5, C_BRONZE, veil_4x5_b, sat=0.36, bright=0.28, contrast=1.08)
    bg_c1_9x16 = grade_beach_frame(raw_c1_9x16, C_CARBON, veil_9x16_c, sat=0.40, bright=0.35, contrast=1.10)
    bg_c2_9x16 = grade_beach_frame(raw_c2_9x16, C_BRONZE, veil_9x16_b, sat=0.36, bright=0.28, contrast=1.08)
    bg_c1_700 = grade_beach_frame(raw_c1_700, C_CARBON, veil_700_c, sat=0.40, bright=0.35, contrast=1.10)

    images = []

    # Carrusel 4:5 (0.jpg .. 3.jpg) — sin badges 01/04, sin kickers, sin cajas
    p0 = os.path.join(OUT_DIR, "0.jpg")
    render_4x5_beach_or_dark_card(
        p0, bg_c1_4x5,
        [("Feliz 2027", 92, 102, C_WHITE), ("desde Punta del Este", 62, 76, C_GOLD_LIGHT)],
        "Que este nuevo año encuentre tus proyectos con rumbo claro y buenas decisiones.",
        "SCJ 17058/5 · Punta del Este y Maldonado",
        logo, wm, body_size=52, body_lh=66,
    )
    images.append(p0)

    p1 = os.path.join(OUT_DIR, "1.jpg")
    render_4x5_beach_or_dark_card(
        p1, bg_c2_4x5,
        [("Un año nuevo para", 74, 86, C_WHITE), ("construir con respaldo", 74, 86, C_WHITE)],
        "Cada inversión, contrato o firma merece tranquilidad desde el primer paso.",
        "SCJ 17058/5 · Punta del Este y Maldonado",
        logo, wm, body_size=52, body_lh=66,
    )
    images.append(p1)

    p2 = os.path.join(OUT_DIR, "2.jpg")
    render_4x5_beach_or_dark_card(
        p2, Image.new("RGB", (1080, 1350), C_CARBON),
        [("En 2027 sigo acompañando cada operación tuya en Uruguay de forma directa.", 64, 78, C_WHITE)],
        "",
        "SCJ 17058/5 · Punta del Este y Maldonado",
        logo, wm,
    )
    images.append(p2)

    p3 = os.path.join(OUT_DIR, "3.jpg")
    render_4x5_centered_portrait_2027(
        p3, raw_c1_4x5,
        "Muy feliz 2027 y un gran año para tus proyectos.",
        "SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185",
        wm, portrait_4x5,
    )
    images.append(p3)

    # Placa única 4:5 para envío 1 a 1 por WhatsApp
    p_wa = os.path.join(OUT_DIR, "whatsapp_saludo_2027_1080x1350.jpg")
    render_4x5_wa_card_2027(
        p_wa, bg_c1_4x5,
        [("Feliz 2027", 68, 76, C_WHITE), ("desde Punta del Este", 44, 54, C_GOLD_LIGHT)],
        "Que este nuevo año encuentre tus proyectos con rumbo claro y buenas decisiones.\n\nEn 2027 sigo acompañando cada operación tuya en Uruguay de forma directa.\n\nMuy feliz 2027.",
        "SCJ 17058/5 · Punta del Este · +598 99 431 185",
        logo, wm, portrait_wa,
    )
    images.append(p_wa)

    # Reel 9:16 con los 2 videos propios de playa de Punta del Este + cierre congelado con rostro + destello
    reel_outputs = build_reel_2027_mp4(OUT_DIR, logo, wm, portrait_reel)
    mp4 = reel_outputs[0]
    images.extend(reel_outputs[1:])

    # Story 9:16 + Estado de WhatsApp 9:16 + GBP 700x700
    story_txt = (
        "Que este nuevo año encuentre tus proyectos con rumbo claro y buenas decisiones.\n\n"
        "En 2027 sigo acompañando cada operación tuya en Uruguay de forma directa."
    )
    images.append(render_9x16_beach_card(
        os.path.join(OUT_DIR, "story_sticker_1080x1920.jpg"), bg_c1_9x16,
        [("Feliz 2027", 90, 98, C_WHITE), ("desde Punta del Este", 62, 76, C_GOLD_LIGHT)],
        story_txt, logo, wm,
    ))
    images.append(render_9x16_beach_card(
        os.path.join(OUT_DIR, "whatsapp_status_1080x1920.jpg"), bg_c2_9x16,
        [("Un gran 2027", 84, 94, C_WHITE), ("para tus proyectos", 62, 76, C_GOLD_LIGHT)],
        story_txt, logo, wm,
    ))
    images.append(render_gbp_700_2027(os.path.join(OUT_DIR, "gbp_700x700.jpg"), bg_c1_700))

    for p in images:
        im = Image.open(p)
        luma = ImageStat.Stat(im.convert("L")).mean[0]
        assert luma <= 39.0, f"Fallo Garantía Lumínica en {p}: {luma:.2f} > 39"
        print(f"OK {os.path.basename(p)} | size={im.size} | mean_luma={luma:.2f} | bytes={os.path.getsize(p)}")
    print(f"OK {os.path.basename(mp4)} | bytes={os.path.getsize(mp4)}")


if __name__ == "__main__":
    main()
