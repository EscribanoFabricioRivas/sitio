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

import math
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


def render_4x5_clean_card(out_path, bg_color, headline, body, footer_sub, logo, wm, head_size=76, head_lh=88, body_size=54, body_lh=68):
    c = draw_base_4x5(bg_color, None, logo, wm)
    d = ImageDraw.Draw(c, "RGBA")
    y = 326
    f_h = get_font(head_size, "demibold")
    for ln in wrap_lines(d, headline, f_h, 888):
        d.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += head_lh
    y += 28
    d.line([(96, y), (228, y)], fill=C_GOLD, width=4)
    if body:
        ty = y + 40
        f_b = get_font(body_size, "regular")
        for ln in wrap_lines(d, body, f_b, 888):
            d.text((96, ty), ln, font=f_b, fill=C_PEARL)
            ty += body_lh
        assert ty <= 1018, f"Body overflow in {os.path.basename(out_path)}: ty={ty}"
    else:
        assert y <= 1010, f"Statement overflow in {os.path.basename(out_path)}: y={y}"
    draw_footer_4x5(d, footer_sub)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_luxury_bauble_rgba(radius: int = 24, glint_strength: float = 0.8) -> Image.Image:
    """Borla dorada minimalista con sombreado metálico 3D, halo cálido y destello sutil (supersampling 4x)."""
    ss = 4
    r = radius * ss
    pad_x = int(radius * 2.7) * ss
    pad_top = int(radius * 1.45) * ss
    pad_bot = int(radius * 1.35) * ss
    cw = r * 2 + pad_x * 2
    ch = r * 2 + pad_top + pad_bot
    cx = cw // 2
    cy = pad_top + r

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # 1) Halo ambiental cálido difuminado en oro champán
    halo = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo, "RGBA")
    halo_r = int(r * 1.75)
    halo_a = int(round(42 + 46 * glint_strength))
    hd.ellipse([(cx - halo_r, cy - halo_r), (cx + halo_r, cy + halo_r)], fill=(196, 173, 122, halo_a))
    halo = halo.filter(ImageFilter.GaussianBlur(radius=int(r * 0.72)))
    canvas = Image.alpha_composite(canvas, halo)

    draw = ImageDraw.Draw(canvas, "RGBA")

    # 2) Hilo superior fino con desvanecimiento hacia arriba + argolla + casquillo
    cord_len = int(r * 0.82)
    cord_top = cy - r - int(r * 0.28) - cord_len
    for step in range(cord_len):
        frac = step / max(1, cord_len - 1)  # 0 arriba -> 1 junto a la argolla
        ca = int(round(190 * (frac ** 1.35)))
        yy = cord_top + step
        draw.line([(cx, yy), (cx, yy + 1)], fill=(214, 192, 138, ca), width=max(1, ss // 2 + 1))

    ring_r = int(r * 0.16)
    ring_cy = cy - r - int(r * 0.28)
    draw.ellipse(
        [(cx - ring_r, ring_cy - ring_r), (cx + ring_r, ring_cy + ring_r)],
        outline=(226, 206, 156, 235), width=max(2, ss),
    )

    cap_w = int(r * 0.42)
    cap_h = int(r * 0.22)
    cap_y1 = cy - r - int(r * 0.16)
    draw.rounded_rectangle(
        [(cx - cap_w // 2, cap_y1), (cx + cap_w // 2, cap_y1 + cap_h)],
        radius=max(2, ss), fill=(184, 158, 106, 255), outline=(238, 220, 172, 230), width=max(1, ss // 2),
    )

    # 3) Esfera con sombreado 3D metálico champán-oro
    diam = r * 2
    sphere = Image.new("RGBA", (diam + 4, diam + 4), (0, 0, 0, 0))
    spx = sphere.load()
    scx = diam // 2 + 2
    scy = diam // 2 + 2
    lx, ly, lz = -0.44, -0.46, 0.77
    l_norm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / l_norm, ly / l_norm, lz / l_norm
    hx, hy, hz = lx, ly, lz + 1.0
    h_norm = math.sqrt(hx * hx + hy * hy + hz * hz)
    hx, hy, hz = hx / h_norm, hy / h_norm, hz / h_norm

    r_sq = float(r * r)
    for py in range(diam + 4):
        dy = (py - scy) / r
        for px in range(diam + 4):
            dx = (px - scx) / r
            dist_sq = dx * dx + dy * dy
            if dist_sq <= 1.0:
                dz = math.sqrt(max(0.0, 1.0 - dist_sq))
                ndotl = max(0.0, dx * lx + dy * ly + dz * lz)
                ndoth = max(0.0, dx * hx + dy * hy + dz * hz)
                spec = (ndoth ** 20) * (0.65 + 0.55 * glint_strength)
                rim = ((1.0 - dz) ** 2.4) * 0.24
                # Filete ecuatorial champán sutil
                band = math.exp(-((dy - 0.04) / 0.055) ** 2) * 0.18
                # Mezcla bronce oscuro (48,40,26) -> oro notarial (196,173,122) -> champán (248,236,198)
                t_col = min(1.0, 0.18 + ndotl * 0.88 + rim + band)
                rr = 46 + (214 - 46) * t_col + spec * 135
                gg = 38 + (188 - 38) * t_col + spec * 124
                bb = 24 + (132 - 24) * t_col + spec * 96
                # Anti-aliasing suave en el borde
                edge_dist = math.sqrt(dist_sq)
                alpha = 255 if edge_dist < 0.96 else int(round(255 * max(0.0, (1.0 - edge_dist) / 0.04)))
                spx[px, py] = (
                    int(min(255, max(0, rr))),
                    int(min(255, max(0, gg))),
                    int(min(255, max(0, bb))),
                    alpha,
                )

    canvas.paste(sphere, (cx - scx, cy - scy), sphere)
    draw = ImageDraw.Draw(canvas, "RGBA")

    # 4) Destello sutil de 4 puntas sobre el reflejo especular y 2 micro-estrellas laterales
    def draw_star(sx: float, sy: float, arm: float, alpha_peak: int):
        if arm < 2 or alpha_peak <= 4:
            return
        # Núcleo brillante
        core = max(2, int(arm * 0.17))
        draw.ellipse([(sx - core, sy - core), (sx + core, sy + core)], fill=(252, 244, 214, alpha_peak))
        # Puntas verticales y horizontales finas
        thick_v = max(1.5, arm * 0.11)
        pts_v = [(sx, sy - arm), (sx + thick_v, sy), (sx, sy + arm), (sx - thick_v, sy)]
        pts_h = [(sx - arm * 0.92, sy), (sx, sy + thick_v), (sx + arm * 0.92, sy), (sx, sy - thick_v)]
        draw.polygon(pts_v, fill=(248, 236, 196, int(alpha_peak * 0.88)))
        draw.polygon(pts_h, fill=(248, 236, 196, int(alpha_peak * 0.82)))
        # Diagonales tenues
        d_arm = arm * 0.42
        d_th = max(1.0, arm * 0.06)
        for ang in (math.pi / 4, -math.pi / 4):
            ux, uy = math.cos(ang), math.sin(ang)
            px, py = -uy * d_th, ux * d_th
            pts_d = [
                (sx - ux * d_arm, sy - uy * d_arm),
                (sx + px, sy + py),
                (sx + ux * d_arm, sy + uy * d_arm),
                (sx - px, sy - py),
            ]
            draw.polygon(pts_d, fill=(244, 228, 178, int(alpha_peak * 0.55)))

    star_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(star_layer, "RGBA")
    draw = sd
    sx_main = cx - r * 0.36
    sy_main = cy - r * 0.38
    draw_star(sx_main, sy_main, r * (0.42 + 0.36 * glint_strength), int(round(135 + 115 * glint_strength)))
    # Micro-destellos laterales muy sutiles
    side_a = int(round(45 + 115 * (glint_strength ** 1.3)))
    draw_star(cx + r * 1.48, cy - r * 0.20, r * (0.18 + 0.16 * glint_strength), side_a)
    draw_star(cx - r * 1.56, cy + r * 0.32, r * (0.13 + 0.12 * glint_strength), int(round(side_a * 0.78)))

    canvas = Image.alpha_composite(canvas, star_layer)
    out_w, out_h = max(1, cw // ss), max(1, ch // ss)
    return canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)


def render_4x5_centered_portrait_card(out_path, bg_color, statement, footer_sub, logo, wm, portrait, stmt_size=56, stmt_lh=66):
    W = 1080
    cx = W // 2
    c = Image.new("RGBA", (W, 1350), bg_color + (255,))
    c.paste(wm, (cx - wm.size[0] // 2, 460), wm)
    d = ImageDraw.Draw(c, "RGBA")
    d.rectangle([(48, 48), (W - 48, 1302)], outline=C_GOLD_BORDER, width=1)
    logo_c = load_logo(target_height=50)
    c.paste(logo_c, (cx - logo_c.size[0] // 2, 188), logo_c)

    pw, ph = portrait.size
    c.paste(portrait, (cx - pw // 2, 760 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")
    d.line([(cx - 72, 782), (cx + 72, 782)], fill=C_GOLD, width=3)

    f_s = get_font(stmt_size, "demibold")
    y = 808
    for ln in wrap_lines(d, statement, f_s, 860):
        lw = d.textlength(ln, font=f_s)
        d.text((int(round(cx - lw / 2)), y), ln, font=f_s, fill=C_WHITE)
        y += stmt_lh
    assert y <= 958, f"Centered portrait overflow in {os.path.basename(out_path)}: y={y}"

    # Borla dorada sutil entre "comienzo de año." y la línea de Fabricio Rivas (y=1044)
    bauble = render_luxury_bauble_rgba(radius=20, glint_strength=0.95)
    bw, bh = bauble.size
    c.paste(bauble, (cx - bw // 2, 996 - bh // 2), bauble)
    d = ImageDraw.Draw(c, "RGBA")

    draw_footer_4x5(d, footer_sub, centered=True)
    c.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)


def render_4x5_portrait_card(out_path, bg_color, badge_num, headline, body, footer_sub, logo, wm, portrait, body_size=34, line_h=44, head_size=52, head_lh=62, max_col_w=490, right_pad=36):
    c = draw_base_4x5(bg_color, badge_num, logo, wm)
    pw, ph = portrait.size
    c.paste(portrait, (1080 - pw - right_pad, 1044 - ph), portrait)
    d = ImageDraw.Draw(c, "RGBA")
    f_h = get_font(head_size, "demibold")
    y = 286
    for ln in wrap_lines(d, headline, f_h, max_col_w):
        d.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += head_lh
    y += 18
    d.line([(96, y), (208, y)], fill=C_GOLD, width=4)
    y += 30
    f_b = get_font(body_size, "regular")
    for ln in wrap_lines(d, body, f_b, max_col_w):
        if ln == "":
            y += int(line_h * 0.45)
        else:
            d.text((96, y), ln, font=f_b, fill=C_PEARL)
            y += line_h
    assert y <= 1030, f"Portrait card overflow in {os.path.basename(out_path)}: y={y}"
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


def draw_9x16_scene_base(bg_color, headline, logo, wm, head_size=74, head_lh=88):
    """Base limpia de escenas de texto (sin kicker, sin badge, sin cajas) dentro de x=64..936, y=304..1436."""
    W, H = 1080, 1920
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (96, 336), logo)

    f_h = get_font(head_size, "demibold")
    y = 432
    for ln in wrap_lines(draw, "\n".join(headline), f_h, 808):
        draw.text((96, y), ln, font=f_h, fill=C_WHITE)
        y += head_lh
    y += 22
    draw.line([(96, y), (226, y)], fill=C_GOLD, width=4)
    body_start_y = y + 40

    draw.line([(96, 1296), (904, 1296)], fill=C_GOLD_BORDER, width=1)
    draw.text((96, 1314), "Fabricio Rivas · Escribano Público", font=get_font(34, "medium"), fill=C_WHITE)
    f_sub = get_font(26, "regular")
    sub_txt = "SCJ 17058/5 · Punta del Este y Maldonado"
    assert 96 + draw.textlength(sub_txt, font=f_sub) <= 908, "Reel footer sub overflow"
    draw.text((96, 1362), sub_txt, font=f_sub, fill=C_MUTED)
    return canvas.convert("RGB"), body_start_y


def draw_9x16_closing_base(bg_color, portrait, logo_small, wm):
    """Base simétrica de Escena 3 (desde 0:20): rostro protagonista grande y centrado sin kicker."""
    W, H = 1080, 1920
    cx = 500
    canvas = Image.new("RGBA", (W, H), bg_color + (255,))
    canvas.paste(wm, (cx - wm.size[0] // 2, 620), wm)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(64, 304), (936, 1436)], outline=C_GOLD_BORDER, width=1)

    lw, lh = logo_small.size
    canvas.paste(logo_small, (cx - lw // 2, 322), logo_small)

    # Retrato protagonista grande y centrado (pie en y=958)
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


def _total_typed_len(wrapped_lines: list[str]) -> int:
    if not wrapped_lines:
        return 0
    return sum(len(ln) for ln in wrapped_lines) + (len(wrapped_lines) - 1)


def _render_scene_paragraphs(base_img, paragraphs_state, start_x, font, fill, line_h, align="left", center_x=500):
    """Dibuja 1 o más párrafos secuenciales pre-envueltos con cursor únicamente en el párrafo activo."""
    img = base_img.copy()
    d = ImageDraw.Draw(img, "RGBA")
    for ps in paragraphs_state:
        draw_typed_lines(
            d, ps["wrapped"], ps["chars"], start_x, ps["y"],
            font, fill, line_h, show_cursor=ps["show_cursor"],
            align=align, center_x=center_x,
        )
    return img


def build_reel_mp4(out_dir, scenes, closing_scene, audio_ins_mp3, audio_vo_mp3, logo, wm):
    fps = 24
    total_dur = 28.0
    n_frames = int(round(total_dur * fps))  # 672 cuadros
    out_mp4 = os.path.join(out_dir, "reel.mp4")

    probe_draw = ImageDraw.Draw(Image.new("RGB", (1080, 1920), C_CARBON))
    scene_data = []
    for sc in scenes:
        base_img, body_y = draw_9x16_scene_base(
            sc["bg"], sc["headline"], logo, wm,
            head_size=sc.get("head_size", 74),
            head_lh=sc.get("head_lh", 88),
        )
        f_body = get_font(sc["body_size"], "regular")
        line_h = sc["line_h"]
        para_gap = sc.get("para_gap", 32)
        cur_y = body_y
        paras = []
        for idx, p in enumerate(sc["paragraphs"]):
            wrapped = wrap_lines(probe_draw, p["text"], f_body, 808)
            paras.append({
                "wrapped": wrapped,
                "total_chars": _total_typed_len(wrapped),
                "y": cur_y,
                "type_start": p["type_start"],
                "type_end": p["type_end"],
            })
            cur_y += len(wrapped) * line_h
            if idx < len(sc["paragraphs"]) - 1:
                cur_y += para_gap
        assert cur_y <= 1265, f"Reel body overflow in scene: cur_y={cur_y}"
        scene_data.append({
            "base": base_img,
            "paras": paras,
            "font": f_body,
            "fill": C_PEARL,
            "line_h": line_h,
            "align": "left",
            "start_x": 96,
            "center_x": 500,
            "start": sc["start"],
            "end": sc["end"],
            "is_closing": False,
        })

    logo_small = load_logo(50)
    close_base = draw_9x16_closing_base(closing_scene["bg"], closing_scene["portrait"], logo_small, wm)
    f_close = get_font(54, "demibold")
    close_wrapped = wrap_lines(probe_draw, closing_scene["body"], f_close, 790)
    close_end_y = 996 + len(close_wrapped) * 64
    assert close_end_y <= 1230, f"Reel closing text overflow: close_end_y={close_end_y}"
    close_data = {
        "base": close_base,
        "paras": [{
            "wrapped": close_wrapped,
            "total_chars": _total_typed_len(close_wrapped),
            "y": 996,
            "type_start": closing_scene["type_start"],
            "type_end": closing_scene["type_end"],
        }],
        "font": f_close,
        "fill": C_WHITE,
        "line_h": 64,
        "align": "center",
        "start_x": 96,
        "center_x": 500,
        "start": closing_scene["start"],
        "end": closing_scene["end"],
        "is_closing": True,
    }
    all_scenes = scene_data + [close_data]

    # Pre-cachear 16 fases discretas de brillo sutil para la borla dorada del cierre
    n_glint_phases = 16
    bauble_phases = [
        render_luxury_bauble_rgba(radius=23, glint_strength=i / (n_glint_phases - 1))
        for i in range(n_glint_phases)
    ]

    transitions = [
        (0, 1, 7.75, 8.25),
        (1, 2, 19.00, 19.60),
    ]

    def frame_for_scene(s_idx: int, t: float, frame_i: int):
        sd = all_scenes[s_idx]
        paras = sd["paras"]
        states = []
        active_p_idx = None
        for p_idx, p in enumerate(paras):
            if p["type_start"] <= t <= p["type_end"]:
                active_p_idx = p_idx
                break
        if active_p_idx is None:
            # Cursor en el último párrafo ya empezado si ya terminó de tipear
            for p_idx in range(len(paras) - 1, -1, -1):
                if t > paras[p_idx]["type_end"]:
                    active_p_idx = p_idx
                    break

        blink_on = ((frame_i // 10) % 2) == 0
        for p_idx, p in enumerate(paras):
            if t < p["type_start"]:
                chars = 0
                show_cur = False
            elif t <= p["type_end"]:
                prog = (t - p["type_start"]) / max(0.01, p["type_end"] - p["type_start"])
                chars = max(1, int(round(prog * p["total_chars"])))
                show_cur = True
            else:
                chars = p["total_chars"]
                if p_idx == active_p_idx:
                    if sd["is_closing"] and t >= 23.6:
                        show_cur = False
                    else:
                        show_cur = blink_on
                else:
                    show_cur = False
            states.append({
                "wrapped": p["wrapped"],
                "y": p["y"],
                "chars": chars,
                "show_cursor": show_cur,
            })

        key = (s_idx, tuple((st["chars"], st["show_cursor"]) for st in states))
        if key not in cache:
            cache[key] = _render_scene_paragraphs(
                sd["base"], states, sd["start_x"],
                sd["font"], sd["fill"], sd["line_h"],
                align=sd["align"], center_x=sd["center_x"],
            )
        img = cache[key]

        # Borla dorada sutil con destello suave en la Escena 3 (entre "comienzo de año." y la línea de Fabricio Rivas)
        if sd["is_closing"] and t >= 22.10:
            fade_in = min(1.0, (t - 22.10) / 0.85)
            fade_smooth = fade_in * fade_in * (3.0 - 2.0 * fade_in)
            glint_val = 0.50 + 0.50 * math.sin((t - 22.10) * (2.0 * math.pi / 2.4))
            phase_idx = min(n_glint_phases - 1, max(0, int(round(glint_val * (n_glint_phases - 1)))))
            b_img = bauble_phases[phase_idx]
            if fade_smooth < 0.999:
                r_ch, g_ch, b_ch, a_ch = b_img.split()
                b_img = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch.point(lambda p: int(p * fade_smooth))))
            out_rgba = img.convert("RGBA")
            bw, bh = b_img.size
            out_rgba.paste(b_img, (500 - bw // 2, 1188 - bh // 2), b_img)
            img = out_rgba.convert("RGB")

        return img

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
                if t < 8.25:
                    s_idx = 0
                elif t < 19.60:
                    s_idx = 1
                else:
                    s_idx = 2
                img = frame_for_scene(s_idx, t, i)

            # Sin fundido a negro: la imagen de cierre queda congelada y nítida hasta 28.00s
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
            ("preview_reel_2s.jpg", "2.4"),
            ("preview_reel_9s.jpg", "10.2"),
            ("preview_reel_16s.jpg", "15.2"),
            ("preview_reel_22s.jpg", "23.0"),
            ("preview_reel_27s.jpg", "27.6"),
        ]
        previews = []
        for fname, ts in preview_specs:
            p_path = os.path.join(out_dir, fname)
            subprocess.run([FFMPEG_BIN, "-y", "-ss", ts, "-i", out_mp4, "-vframes", "1", p_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            previews.append(p_path)
    return [out_mp4] + previews


def render_9x16_card(out_path, bg_color, headline_lines, body_text, logo, wm):
    W, H = 1080, 1920
    s = Image.new("RGBA", (W, H), bg_color + (255,))
    s.paste(wm, ((W - wm.size[0]) // 2, 660), wm)
    ds = ImageDraw.Draw(s, "RGBA")
    ds.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    s.paste(logo, (96, 336), logo)
    f_sh = get_font(74, "demibold")
    sy = 438
    for ln in headline_lines:
        ds.text((96, sy), ln, font=f_sh, fill=C_WHITE)
        sy += 86
    sy += 24
    ds.line([(96, sy), (226, sy)], fill=C_GOLD, width=4)
    sy += 40
    f_sb = get_font(50, "regular")
    for ln in wrap_lines(ds, body_text, f_sb, 856):
        if ln == "":
            sy += 28
        else:
            ds.text((96, sy), ln, font=f_sb, fill=C_PEARL)
            sy += 64
    assert sy <= 1265, f"9x16 card body overflow in {os.path.basename(out_path)}: sy={sy}"
    ds.line([(96, 1296), (W - 96, 1296)], fill=C_GOLD_BORDER, width=1)
    ds.text((96, 1314), "Fabricio Rivas · Escribano Público", font=get_font(34, "medium"), fill=C_WHITE)
    ds.text((96, 1362), "SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185", font=get_font(25, "regular"), fill=C_MUTED)
    s.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def render_gbp_700(out_path, bg_color, wm):
    g_w, g_h = 700, 700
    g = Image.new("RGBA", (g_w, g_h), bg_color + (255,))
    wm_s = make_watermark(size=280)
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    logo_s = load_logo(target_height=42)
    g.paste(logo_s, (52, 48), logo_s)
    f_gh = get_font(52, "demibold")
    gy = 132
    for ln in ["Gracias por la confianza", "y felices fiestas"]:
        dg.text((52, gy), ln, font=f_gh, fill=C_WHITE)
        gy += 62
    gy += 18
    dg.line([(52, gy), (160, gy)], fill=C_GOLD, width=3)
    gy += 28
    f_gb = get_font(32, "regular")
    for ln in wrap_lines(dg, "De tu respaldo notarial en Punta del Este, me seguiré encargando de manera personal.", f_gb, 596):
        dg.text((52, gy), ln, font=f_gb, fill=C_PEARL)
        gy += 42
    assert gy <= 560, f"GBP overflow: gy={gy}"
    dg.line([(52, 584), (648, 584)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 602), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(21, "medium"), fill=C_WHITE)
    dg.text((52, 636), "Punta del Este y Maldonado · +598 99 431 185", font=get_font(18, "regular"), fill=C_MUTED)
    g.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    return out_path


def main():
    logo = load_logo(64)
    wm = make_watermark(420)
    portrait_4x5 = extract_clean_portrait(510)
    portrait_wa = extract_clean_portrait(520)
    portrait_reel = extract_clean_portrait(565)

    images = []

    # Carrusel 4:5 (0.jpg .. 3.jpg) — limpio, sin badges 01/04, sin kickers, sin cajas
    p0 = os.path.join(OUT_DIR, "0.jpg")
    render_4x5_clean_card(
        p0, C_CARBON,
        "Gracias por la confianza\ny felices fiestas",
        "Detrás de cada firma de este año hubo una decisión que requería claridad.",
        "SCJ 17058/5 · Punta del Este y Maldonado",
        logo, wm, head_size=78, head_lh=90, body_size=54, body_lh=68,
    )
    images.append(p0)

    p1 = os.path.join(OUT_DIR, "1.jpg")
    render_4x5_clean_card(
        p1, C_BRONZE,
        "Con quienes he trabajado\neste año: ¡gracias!",
        "Que tengamos nuevos proyectos y buenas decisiones en el futuro.",
        "SCJ 17058/5 · Punta del Este y Maldonado",
        logo, wm, head_size=74, head_lh=86, body_size=54, body_lh=68,
    )
    images.append(p1)

    p2 = os.path.join(OUT_DIR, "2.jpg")
    render_4x5_clean_card(
        p2, C_CARBON,
        "De tu respaldo notarial en Punta del Este, me seguiré encargando de manera personal.",
        "",
        "SCJ 17058/5 · Punta del Este y Maldonado",
        logo, wm, head_size=64, head_lh=78,
    )
    images.append(p2)

    p3 = os.path.join(OUT_DIR, "3.jpg")
    render_4x5_centered_portrait_card(
        p3, C_CARBON,
        "Muy felices fiestas y excelente comienzo de año.",
        "SCJ 17058/5 · Punta del Este y Maldonado · +598 99 431 185",
        logo, wm, portrait_4x5, stmt_size=56, stmt_lh=68,
    )
    images.append(p3)

    # Placa única 4:5 para reenvío 1 a 1 por WhatsApp (limpia, sin kicker)
    p_wa_card = os.path.join(OUT_DIR, "whatsapp_saludo_1080x1350.jpg")
    render_4x5_portrait_card(
        p_wa_card, C_CARBON, None,
        "Gracias por la confianza\ny felices fiestas",
        "Con quienes he trabajado este año: ¡gracias!\n\nQue tengamos nuevos proyectos y buenas decisiones en el futuro. De tu respaldo notarial en Punta del Este, me seguiré encargando de manera personal.\n\nMuy felices fiestas y excelente comienzo de año.",
        "SCJ 17058/5 · Punta del Este · +598 99 431 185",
        logo, wm, portrait_wa, body_size=32, line_h=42, head_size=50, head_lh=58, max_col_w=490, right_pad=36,
    )
    images.append(p_wa_card)

    # Reel 9:16 (3 escenas limpias con crossfade, tipeo vivo grande + rostro centrado desde 0:20 · 28.0s)
    reel_outputs = build_reel_mp4(
        OUT_DIR,
        [
            {
                "bg": C_CARBON,
                "headline": ["Gracias por la confianza", "y felices fiestas"],
                "head_size": 74,
                "head_lh": 88,
                "body_size": 58,
                "line_h": 74,
                "paragraphs": [
                    {
                        "text": "Detrás de cada firma de este año hubo una decisión que requería claridad.",
                        "type_start": 0.50,
                        "type_end": 4.20,
                    },
                ],
                "start": 0.00,
                "end": 8.25,
            },
            {
                "bg": C_BRONZE,
                "headline": ["Con quienes he trabajado", "este año: ¡gracias!"],
                "head_size": 70,
                "head_lh": 82,
                "body_size": 50,
                "line_h": 64,
                "para_gap": 32,
                "paragraphs": [
                    {
                        "text": "Que tengamos nuevos proyectos y buenas decisiones en el futuro.",
                        "type_start": 8.55,
                        "type_end": 11.45,
                    },
                    {
                        "text": "De tu respaldo notarial en Punta del Este, me seguiré encargando de manera personal.",
                        "type_start": 13.00,
                        "type_end": 16.60,
                    },
                ],
                "start": 8.25,
                "end": 19.60,
            },
        ],
        {
            "bg": C_CARBON,
            "body": "Muy felices fiestas y excelente comienzo de año.",
            "portrait": portrait_reel,
            "start": 19.60,
            "end": 28.00,
            "type_start": 19.90,
            "type_end": 22.80,
        },
        AUDIO_INS, AUDIO_VO, logo, wm,
    )
    mp4 = reel_outputs[0]
    images.extend(reel_outputs[1:])

    # Story 9:16 + Estado de WhatsApp 9:16 + GBP 700x700 (limpios, sin kickers ni cajas)
    story_body = (
        "Con quienes he trabajado este año: ¡gracias!\n\n"
        "De tu respaldo notarial en Punta del Este, me seguiré encargando de manera personal."
    )
    images.append(render_9x16_card(
        os.path.join(OUT_DIR, "story_sticker_1080x1920.jpg"), C_CARBON,
        ["Gracias por la confianza", "y felices fiestas"],
        story_body,
        logo, wm,
    ))
    images.append(render_9x16_card(
        os.path.join(OUT_DIR, "whatsapp_status_1080x1920.jpg"), C_BRONZE,
        ["Felices fiestas", "y buen comienzo"],
        story_body,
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
