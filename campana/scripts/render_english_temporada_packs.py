#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial de los 2 Packs Multicanal en Inglés (Temporada English · Fabricio Rivas):
1) tanda_6_en_buying_property: Buying property in Punta del Este during a 4-to-15-day trip (Matriz 1 Architectural on cover)
2) tanda_7_en_certifications_poa: Same-day signature certification, local POAs, Migración income & rentals (Matriz 3A)
Incluye refinamientos del Director de Arte:
- Matriz 1 con bg3.jpg bajo velo carbón en portada inmobiliaria tanda_6/0.jpg (mean_luma <= 39)
- +30px breathing room entre columna izquierda y retrato en 3.jpg
- Audio V4 instrumental + equalizer + afade in/out
"""
import os
import sys
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageStat

sys.path.insert(0, os.path.dirname(__file__))
import render_criterio_en_income_pack as base

SITIO_DIR = base.SITIO_DIR
FFMPEG_BIN = base.FFMPEG_BIN
MUSIC_MP3 = base.MUSIC_MP3
BG3_PATH = os.path.join(SITIO_DIR, "campana", "fondos_ia", "bg3.jpg")
C_CARBON = base.C_CARBON
C_BRONZE = base.C_BRONZE
C_BOX_BG = base.C_BOX_BG
C_BOX_ALT = base.C_BOX_ALT
C_GOLD = base.C_GOLD
C_GOLD_BORDER = base.C_GOLD_BORDER
C_GOLD_LIGHT = base.C_GOLD_LIGHT
C_WHITE = base.C_WHITE
C_PEARL = base.C_PEARL
C_MUTED = base.C_MUTED
get_font = base.get_font
load_logo = base.load_logo
make_watermark = base.make_watermark
extract_clean_portrait = base.extract_clean_portrait
draw_tracked = base.draw_tracked
wrap_lines = base.wrap_lines
draw_base_4x5 = base.draw_base_4x5
draw_footer_4x5 = base.draw_footer_4x5

assert os.path.exists(BG3_PATH), f"Falta bg3.jpg: {BG3_PATH}"


def draw_matriz1_base_4x5(badge_num: str, logo: Image.Image) -> Image.Image:
    """Matriz 1: arquitectura bg3.jpg bajo velo carbón profundo #10100f para depth sin romper lumínica <= 39."""
    W, H = 1080, 1350
    bg_raw = Image.open(BG3_PATH).convert("RGB")
    bw, bh = bg_raw.size
    scale = max(W / bw, H / bh)
    nw, nh = int(bw * scale), int(bh * scale)
    bg_resized = bg_raw.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - W) // 2
    top = (nh - H) // 2
    bg_crop = bg_resized.crop((left, top, left + W, top + H)).convert("RGBA")

    veil = Image.new("RGBA", (W, H), C_CARBON + (226,))
    canvas = Image.alpha_composite(bg_crop, veil)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw.rectangle([(48, 48), (W - 48, H - 48)], outline=C_GOLD_BORDER, width=1)
    canvas.paste(logo, (96, 188), logo)

    f_badge = get_font(21, "medium")
    bb = draw.textbbox((0, 0), badge_num, font=f_badge)
    pw = (bb[2] - bb[0]) + 42
    bx1 = W - 96 - pw
    by1 = 196
    draw.rounded_rectangle([(bx1, by1), (W - 96, by1 + 42)], radius=21, fill=C_CARBON + (235,), outline=C_GOLD_BORDER, width=1)
    draw.text((bx1 + 21, by1 + 8), badge_num, font=f_badge, fill=C_GOLD_LIGHT)
    return canvas


def render_pack(cfg: dict, logo: Image.Image, watermark: Image.Image, portrait: Image.Image):
    out_dir = os.path.join(SITIO_DIR, "campana", cfg["folder"])
    os.makedirs(out_dir, exist_ok=True)
    generated = []

    # 0.jpg · Slide 1 (Matriz 1 Arquitectura para Real Estate o Matriz 3A para Certificaciones)
    if cfg.get("use_matriz1_cover"):
        c0 = draw_matriz1_base_4x5("01 / 04", logo)
    else:
        c0 = draw_base_4x5(C_CARBON, "01 / 04", logo, watermark)
    d0 = ImageDraw.Draw(c0, "RGBA")
    draw_tracked(d0, (96, 294), cfg["s1_kicker"], get_font(20, "demibold"), C_GOLD, tracking=2.2)
    f_h1 = get_font(56, "demibold")
    y = 342
    for ln in wrap_lines(d0, cfg["s1_title"], f_h1, 884):
        d0.text((96, y), ln, font=f_h1, fill=C_WHITE)
        y += 68
    y += 18
    d0.line([(96, y), (224, y)], fill=C_GOLD, width=3)
    y += 34
    f_b1 = get_font(34, "regular")
    for ln in wrap_lines(d0, cfg["s1_sub"], f_b1, 880):
        d0.text((96, y), ln, font=f_b1, fill=C_PEARL)
        y += 46
    d0.rounded_rectangle([(96, 848), (984, 1008)], radius=18, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(d0, (128, 874), cfg["s1_box_kicker"], get_font(18, "demibold"), C_GOLD_LIGHT, tracking=2.1)
    by = 912
    for ln in wrap_lines(d0, cfg["s1_box_text"], get_font(27, "medium"), 820):
        d0.text((128, by), ln, font=get_font(27, "medium"), fill=C_WHITE)
        by += 36
    assert y <= 830, f"Overflow slide 0 in {cfg['folder']}: {y}"
    draw_footer_4x5(d0, "SCJ Reg. 17058/5 · Punta del Este & Maldonado · Swipe to read")
    p0 = os.path.join(out_dir, "0.jpg")
    c0.convert("RGB").save(p0, "JPEG", quality=92, optimize=True)
    generated.append(p0)

    # 1.jpg · Matriz 3A Carbón
    c1 = draw_base_4x5(C_CARBON, "02 / 04", logo, watermark)
    d1 = ImageDraw.Draw(c1, "RGBA")
    draw_tracked(d1, (96, 286), cfg["s2_kicker"], get_font(20, "demibold"), C_GOLD, tracking=2.2)
    f_h2 = get_font(54, "demibold")
    y = 330
    for ln in wrap_lines(d1, cfg["s2_title"], f_h2, 884):
        d1.text((96, y), ln, font=f_h2, fill=C_WHITE)
        y += 66
    y += 14
    d1.line([(96, y), (216, y)], fill=C_GOLD, width=3)
    y += 34
    for box_title, box_body in cfg["s2_boxes"]:
        d1.rounded_rectangle([(96, y), (984, y + 188)], radius=18, fill=C_BOX_BG + (240,), outline=C_GOLD_BORDER, width=1)
        d1.text((128, y + 24), box_title, font=get_font(30, "demibold"), fill=C_GOLD_LIGHT)
        by = y + 72
        for ln in wrap_lines(d1, box_body, get_font(28, "regular"), 820):
            d1.text((128, by), ln, font=get_font(28, "regular"), fill=C_PEARL)
            by += 38
        y += 212
    assert y <= 1044, f"Overflow slide 1 in {cfg['folder']}: {y}"
    draw_footer_4x5(d1, "Service in English & Portuguese · Punta del Este · Swipe for checklist")
    p1 = os.path.join(out_dir, "1.jpg")
    c1.convert("RGB").save(p1, "JPEG", quality=92, optimize=True)
    generated.append(p1)

    # 2.jpg · Matriz 3B Bronce (#221e16) — bloque limpio sin viñetas escolares
    c2 = draw_base_4x5(C_BRONZE, "03 / 04", logo, watermark)
    d2 = ImageDraw.Draw(c2, "RGBA")
    draw_tracked(d2, (96, 294), cfg["s3_kicker"], get_font(20, "demibold"), C_GOLD, tracking=2.2)
    f_h3 = get_font(54, "demibold")
    y = 350
    for ln in wrap_lines(d2, cfg["s3_title"], f_h3, 884):
        d2.text((96, y), ln, font=f_h3, fill=C_WHITE)
        y += 66
    y += 22
    d2.line([(96, y), (216, y)], fill=C_GOLD, width=3)
    y += 38
    if "s3_body" in cfg:
        f_b3 = get_font(35, "regular")
        for ln in wrap_lines(d2, cfg["s3_body"], f_b3, 880):
            d2.text((96, y), ln, font=f_b3, fill=C_PEARL)
            y += 48
    else:
        f_it_t = get_font(30, "demibold")
        f_it_b = get_font(28, "regular")
        for tit, desc in cfg["s3_items"]:
            d2.text((96, y), tit, font=f_it_t, fill=C_GOLD_LIGHT)
            y += 40
            for ln in wrap_lines(d2, desc, f_it_b, 880):
                d2.text((96, y), ln, font=f_it_b, fill=C_PEARL)
                y += 38
            y += 22
    assert y <= 1044, f"Overflow slide 2 in {cfg['folder']}: {y}"
    draw_footer_4x5(d2, "SCJ Reg. 17058/5 · Punta del Este & Maldonado · Swipe to continue")
    p2 = os.path.join(out_dir, "2.jpg")
    c2.convert("RGB").save(p2, "JPEG", quality=92, optimize=True)
    generated.append(p2)

    # 3.jpg · Matriz 2 Retrato + Sans (#10100f) con +30px breathing room extra
    c3 = draw_base_4x5(C_CARBON, "04 / 04", logo, watermark)
    pw, ph = portrait.size
    px = 1080 - pw - 42
    py = 1054 - ph
    c3.paste(portrait, (px, py), portrait)
    d3 = ImageDraw.Draw(c3, "RGBA")
    draw_tracked(d3, (96, 306), "DIRECT SERVICE · PUNTA DEL ESTE", get_font(18, "demibold"), C_GOLD, tracking=2.0)
    col_w = min(452, px - 96 - 30)
    f_h4 = get_font(42, "demibold")
    y = 360
    for ln in wrap_lines(d3, cfg["s4_title"], f_h4, col_w):
        d3.text((96, y), ln, font=f_h4, fill=C_WHITE)
        y += 54
    y += 14
    d3.line([(96, y), (196, y)], fill=C_GOLD, width=3)
    y += 28
    f_b4 = get_font(26, "regular")
    for ln in wrap_lines(d3, cfg["s4_body"], f_b4, col_w):
        if ln == "":
            y += 16
            continue
        d3.text((96, y), ln, font=f_b4, fill=C_PEARL)
        y += 37
    assert y <= 1040, f"Overflow slide 3 in {cfg['folder']}: {y}"
    draw_footer_4x5(d3, "SCJ Reg. 17058/5 · Punta del Este & Maldonado · WhatsApp +598 99 431 185")
    p3 = os.path.join(out_dir, "3.jpg")
    c3.convert("RGB").save(p3, "JPEG", quality=92, optimize=True)
    generated.append(p3)

    # GBP 700x700
    g_w, g_h = 700, 700
    g = Image.new("RGBA", (g_w, g_h), C_CARBON + (255,))
    wm_s = make_watermark(size=280)
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    logo_s = load_logo(target_height=36)
    g.paste(logo_s, (52, 48), logo_s)
    draw_tracked(dg, (52, 114), cfg["gbp_kicker"], get_font(15, "demibold"), C_GOLD, tracking=1.8)
    f_gh = get_font(38, "demibold")
    gy = 148
    for ln in wrap_lines(dg, cfg["gbp_title"], f_gh, 596):
        dg.text((52, gy), ln, font=f_gh, fill=C_WHITE)
        gy += 46
    gy += 12
    dg.line([(52, gy), (142, gy)], fill=C_GOLD, width=2)
    gy += 20
    f_gb = get_font(24, "regular")
    for ln in wrap_lines(dg, cfg["gbp_body"], f_gb, 596):
        dg.text((52, gy), ln, font=f_gb, fill=C_PEARL)
        gy += 32
    assert gy <= 454, f"Overflow GBP in {cfg['folder']}: {gy}"
    dg.rounded_rectangle([(52, 464), (648, 566)], radius=14, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dg, (74, 482), "ENGLISH & PORTUGUESE SERVICE", get_font(14, "demibold"), C_GOLD_LIGHT, tracking=1.8)
    dg.text((74, 514), cfg["gbp_cta"], font=get_font(23, "medium"), fill=C_WHITE)
    dg.line([(52, 592), (648, 592)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 608), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(18, "medium"), fill=C_WHITE)
    dg.text((52, 636), "Punta del Este & Maldonado · +598 99 431 185", font=get_font(16, "regular"), fill=C_MUTED)
    p_gbp = os.path.join(out_dir, "gbp_700x700.jpg")
    g.convert("RGB").save(p_gbp, "JPEG", quality=92, optimize=True)
    generated.append(p_gbp)

    # Story 9:16 + Sticker Zone
    W, H = 1080, 1920
    s = Image.new("RGBA", (W, H), C_CARBON + (255,))
    s.paste(watermark, ((W - watermark.size[0]) // 2, 660), watermark)
    ds = ImageDraw.Draw(s, "RGBA")
    ds.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    s.paste(logo, (104, 344), logo)
    draw_tracked(ds, (104, 464), cfg["story_kicker"], get_font(20, "demibold"), C_GOLD, tracking=2.2)
    f_sh = get_font(54, "demibold")
    sy = 516
    for ln in wrap_lines(ds, cfg["story_title"], f_sh, 856):
        ds.text((104, sy), ln, font=f_sh, fill=C_WHITE)
        sy += 66
    sy += 16
    ds.line([(104, sy), (214, sy)], fill=C_GOLD, width=3)
    sy += 32
    f_sb = get_font(33, "regular")
    for ln in wrap_lines(ds, cfg["story_body"], f_sb, 856):
        ds.text((104, sy), ln, font=f_sb, fill=C_PEARL)
        sy += 46
    assert sy <= 1068, f"Overflow Story in {cfg['folder']}: {sy}"
    ds.rounded_rectangle([(104, 1084), (W - 104, 1236)], radius=20, fill=C_BOX_BG + (210,), outline=C_GOLD, width=1)
    f_hint = get_font(20, "demibold")
    hint_txt = cfg["story_sticker_hint"]
    hint_w = sum(ds.textlength(ch, font=f_hint) + 1.9 for ch in hint_txt)
    draw_tracked(ds, (int((W - hint_w) / 2), 1144), hint_txt, f_hint, C_GOLD_LIGHT, tracking=1.9)
    ds.line([(104, 1300), (W - 104, 1300)], fill=C_GOLD_BORDER, width=1)
    ds.text((104, 1320), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    ds.text((104, 1358), "SCJ Reg. 17058/5 · Punta del Este · +598 99 431 185", font=get_font(21, "regular"), fill=C_MUTED)
    p_story = os.path.join(out_dir, "story_sticker_1080x1920.jpg")
    s.convert("RGB").save(p_story, "JPEG", quality=92, optimize=True)
    generated.append(p_story)

    # WhatsApp Status 9:16 (Matriz 3B Bronce)
    w_im = Image.new("RGBA", (W, H), C_BRONZE + (255,))
    w_im.paste(watermark, ((W - watermark.size[0]) // 2, 660), watermark)
    dw = ImageDraw.Draw(w_im, "RGBA")
    dw.rectangle([(64, 304), (W - 64, 1436)], outline=C_GOLD_BORDER, width=1)
    w_im.paste(logo, (104, 344), logo)
    draw_tracked(dw, (104, 464), "ESCRIBANO PÚBLICO · PUNTA DEL ESTE", get_font(20, "demibold"), C_GOLD, tracking=2.2)
    wy = 516
    for ln in wrap_lines(dw, cfg["wa_title"], f_sh, 856):
        dw.text((104, wy), ln, font=f_sh, fill=C_WHITE)
        wy += 66
    wy += 16
    dw.line([(104, wy), (214, wy)], fill=C_GOLD, width=3)
    wy += 32
    for ln in wrap_lines(dw, cfg["wa_body"], f_sb, 856):
        dw.text((104, wy), ln, font=f_sb, fill=C_PEARL)
        wy += 46
    assert wy <= 1042, f"Overflow WA in {cfg['folder']}: {wy}"
    dw.rounded_rectangle([(104, 1058), (W - 104, 1236)], radius=18, fill=C_BOX_BG + (238,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dw, (140, 1086), "ENGLISH & PORTUGUESE SERVICE", get_font(19, "demibold"), C_GOLD_LIGHT, tracking=2.1)
    by = 1126
    for ln in wrap_lines(dw, "Prior document pre-review via WhatsApp (+598 99 431 185) before your signing appointment.", get_font(27, "medium"), 792):
        dw.text((140, by), ln, font=get_font(27, "medium"), fill=C_WHITE)
        by += 37
    dw.line([(104, 1300), (W - 104, 1300)], fill=C_GOLD_BORDER, width=1)
    dw.text((104, 1320), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
    dw.text((104, 1358), "SCJ Reg. 17058/5 · Punta del Este · +598 99 431 185", font=get_font(21, "regular"), fill=C_MUTED)
    p_wa = os.path.join(out_dir, "whatsapp_status_1080x1920.jpg")
    w_im.convert("RGB").save(p_wa, "JPEG", quality=92, optimize=True)
    generated.append(p_wa)

    # Reel 9:16 3 escenas (Carbón <-> Bronce <-> Retrato) + Audio V4 Instrumental + fade
    fps = 24
    total_dur = 11.0
    n_frames = int(round(total_dur * fps))
    out_mp4 = os.path.join(out_dir, "reel.mp4")
    p3s = os.path.join(out_dir, "preview_reel_3s.jpg")
    p11s = os.path.join(out_dir, "preview_reel_11s.jpg")
    portrait_reel = extract_clean_portrait(520)
    scenes = cfg["reel_scenes"]

    def draw_reel_frame(sc: dict, wc: int) -> Image.Image:
        canvas = Image.new("RGBA", (W, H), sc["bg"] + (255,))
        canvas.paste(watermark, ((W - watermark.size[0]) // 2, 660), watermark)
        draw = ImageDraw.Draw(canvas, "RGBA")
        draw.rectangle([(64, 304), (968, 1436)], outline=C_GOLD_BORDER, width=1)
        canvas.paste(logo, (104, 344), logo)
        draw_tracked(draw, (104, 464), sc["kicker"], get_font(19, "demibold"), C_GOLD, tracking=2.1)
        if sc.get("has_portrait"):
            pw, ph = portrait_reel.size
            canvas.paste(portrait_reel, (936 - pw, 1294 - ph), portrait_reel)
            draw = ImageDraw.Draw(canvas, "RGBA")
            f_rh = get_font(44, "demibold")
            ry = 516
            for ln in sc["headline"]:
                draw.text((104, ry), ln, font=f_rh, fill=C_WHITE)
                ry += 56
            ry += 14
            draw.line([(104, ry), (194, ry)], fill=C_GOLD, width=3)
            f_rb = get_font(30, "regular")
            wrapped = wrap_lines(draw, sc["body"], f_rb, 430)
            ty = ry + 30
            rem = max(0, wc)
            for ln in wrapped:
                if rem <= 0:
                    break
                words = ln.split(" ")
                take = words[:rem]
                draw.text((104, ty), " ".join(take), font=f_rb, fill=C_PEARL)
                rem -= len(take)
                ty += 42
        else:
            f_rh = get_font(52, "demibold")
            ry = 516
            for ln in sc["headline"]:
                draw.text((104, ry), ln, font=f_rh, fill=C_WHITE)
                ry += 64
            ry += 16
            draw.line([(104, ry), (214, ry)], fill=C_GOLD, width=3)
            f_rb = get_font(34, "regular")
            wrapped = wrap_lines(draw, sc["body"], f_rb, 815)
            ty = ry + 34
            rem = max(0, wc)
            for ln in wrapped:
                if rem <= 0:
                    break
                words = ln.split(" ")
                take = words[:rem]
                draw.text((104, ty), " ".join(take), font=f_rb, fill=C_PEARL)
                rem -= len(take)
                ty += 46
            box_y1, box_y2 = 1056, 1236
            draw.rounded_rectangle([(104, box_y1), (936, box_y2)], radius=18, fill=C_BOX_BG + (240,), outline=C_GOLD_BORDER, width=1)
            draw_tracked(draw, (138, box_y1 + 26), sc["box_kicker"], get_font(19, "demibold"), C_GOLD_LIGHT, tracking=2.1)
            by = box_y1 + 66
            for ln in wrap_lines(draw, sc["box_text"], get_font(27, "medium"), 760):
                draw.text((138, by), ln, font=get_font(27, "medium"), fill=C_WHITE)
                by += 37
        draw.line([(104, 1300), (936, 1300)], fill=C_GOLD_BORDER, width=1)
        draw.text((104, 1320), "Fabricio Rivas · Escribano Público", font=get_font(27, "medium"), fill=C_WHITE)
        draw.text((104, 1358), "SCJ Reg. 17058/5 · Punta del Este · +598 99 431 185", font=get_font(21, "regular"), fill=C_MUTED)
        return canvas.convert("RGB")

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
                cache[key] = draw_reel_frame(sc, wc)
            cache[key].save(os.path.join(tmpdir, f"f_{i:04d}.jpg"), "JPEG", quality=92)

        fade_out_start = round(total_dur - 1.8, 2)
        cmd = [
            FFMPEG_BIN, "-y",
            "-framerate", str(fps),
            "-i", os.path.join(tmpdir, "f_%04d.jpg"),
            "-i", MUSIC_MP3,
            "-filter_complex",
            f"[1:a]atrim=0:{total_dur},equalizer=f=350:t=q:w=1:g=2,afade=t=in:st=0:d=0.45,afade=t=out:st={fade_out_start}:d=1.8[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), "-preset", "medium", "-crf", "22",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
            out_mp4,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "2.5", "-i", out_mp4, "-vframes", "1", p3s], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([FFMPEG_BIN, "-y", "-ss", "9.5", "-i", out_mp4, "-vframes", "1", p11s], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    generated.extend([p3s, p11s])
    for p in generated:
        luma = ImageStat.Stat(Image.open(p).convert("L")).mean[0]
        assert luma <= 39.0, f"Luma > 39 em {p}: {luma:.2f}"
        print(f"OK {cfg['folder']}/{os.path.basename(p)} | mean_luma={luma:.2f} | bytes={os.path.getsize(p)}")
    print(f"OK {cfg['folder']}/reel.mp4 | bytes={os.path.getsize(out_mp4)}")


PACKS = [
    {
        "folder": "tanda_6_en_buying_property",
        "use_matriz1_cover": True,
        "s1_kicker": "PUNTA DEL ESTE REAL ESTATE",
        "s1_title": "Your deposit and closing date\ndeserve protection from day one",
        "s1_sub": "Buying in Punta del Este on a short stay works smoothly with early planning.",
        "s1_box_kicker": "INDEPENDENT REPRESENTATION",
        "s1_box_text": "Your independent Escribano Público: your interests protected.",
        "s2_kicker": "TWO VITAL STEPS",
        "s2_title": "Your short stay covers two vital steps",
        "s2_boxes": [
            ("Your Deposit", "Notarial custody of the reservation deposit until every check clears."),
            ("Your Closing", "Sign a local Power of Attorney in Uruguay to close without a second trip."),
        ],
        "s3_kicker": "INDEPENDENT ESCRIBANO PÚBLICO",
        "s3_title": "Your independent Escribano Público: your interests protected",
        "s3_body": "I review your reservation draft now so you can complete closing from abroad without a second trip.",
        "s4_title": "Protect your deposit before you sign",
        "s4_body": "Direct local execution in Punta del Este, with written coordination in English and Portuguese.\n\nSend your reservation draft via WhatsApp. Link in bio.",
        "gbp_kicker": "FOREIGN CLIENTS · PUNTA DEL ESTE",
        "gbp_title": "Protect Your Deposit &\nClosing Date",
        "gbp_body": "Reservation review, notarial custody of the reservation deposit & local POA to close without a second trip. SCJ Reg. 17058/5.",
        "gbp_cta": "Send draft via WhatsApp (+598 99 431 185)",
        "story_kicker": "PUNTA DEL ESTE REAL ESTATE",
        "story_title": "Your deposit and closing date\ndeserve protection",
        "story_body": "Notarial custody of the reservation deposit and local POA to close without a second trip. Service in English and Portuguese.",
        "story_sticker_hint": "TAP LINK  ·  READ ENGLISH PROPERTY GUIDE",
        "wa_title": "Protect your deposit\nbefore signing",
        "wa_body": "Send your reservation draft via WhatsApp (+598 99 431 185) during your 4-to-15-day trip.",
        "reel_scenes": [
            {
                "bg": C_CARBON,
                "kicker": "REAL ESTATE · PUNTA DEL ESTE",
                "headline": ["Your deposit and closing", "date from day one"],
                "body": "Finding the right property in Punta del Este on a short stay is exciting.",
                "box_kicker": "PROTECT YOUR CAPITAL",
                "box_text": "Structure your reservation before wiring funds.",
            },
            {
                "bg": C_BRONZE,
                "kicker": "TWO VITAL STEPS",
                "headline": ["Two vital steps", "while in Uruguay"],
                "body": "Keep your deposit in notarial custody and sign a local Power of Attorney to close without a second trip.",
                "box_kicker": "CLOSE IN ONE TRIP",
                "box_text": "Your independent Escribano Público: your interests protected.",
            },
            {
                "bg": C_CARBON,
                "kicker": "DIRECT EXECUTION · URUGUAY",
                "headline": ["Protect your deposit", "before signing"],
                "body": "Send your reservation draft to +598 99 431 185 via WhatsApp.",
                "has_portrait": True,
            },
        ],
    },
    {
        "folder": "tanda_7_en_certifications_poa",
        "use_matriz1_cover": False,
        "s1_kicker": "PUNTA DEL ESTE · NOTARIAL CERTIFICATIONS",
        "s1_title": "One appointment in Uruguay\nsaves weeks of paperwork",
        "s1_sub": "Sign your bank form, income filing, or local Power of Attorney in Punta del Este.",
        "s1_box_kicker": "PUNTA DEL ESTE · DIRECT EXECUTION",
        "s1_box_text": "Same-day signature certification in Punta del Este with prior review.",
        "s2_kicker": "ONE LOCAL APPOINTMENT",
        "s2_title": "Your schedule protected in one visit",
        "s2_boxes": [
            ("Same-Day Signature", "Signature certification on bank forms and authorizations with prior WhatsApp review."),
            ("Local POA & Income", "Uruguayan Powers of Attorney and Migración income certificates prepared cleanly."),
        ],
        "s3_kicker": "ADVANCE WRITTEN REVIEW",
        "s3_title": "Paperwork ready in one local visit",
        "s3_body": "I review your document via WhatsApp first so your signing appointment in Punta del Este takes minutes.",
        "s4_title": "Confirm your signing in Punta del Este",
        "s4_body": "Direct service in Punta del Este and Maldonado, with written coordination in English and Portuguese.\n\nSend your document via WhatsApp first. Link in bio.",
        "gbp_kicker": "NOTARIAL CERTIFICATIONS · MALDONADO",
        "gbp_title": "One Local Visit Saves\nWeeks of Paperwork",
        "gbp_body": "Same-day signature certification, local POAs & Migración income certificates with prior WhatsApp review.",
        "gbp_cta": "Pre-Review on WhatsApp (+598 99 431 185)",
        "story_kicker": "SAME-DAY SIGNATURE CERTIFICATION",
        "story_title": "One local appointment\nsaves weeks abroad",
        "story_body": "Bank forms, Migración income certificates, and local POAs in Punta del Este. Service in English and Portuguese.",
        "story_sticker_hint": "TAP LINK  ·  VIEW CERTIFICATIONS GUIDE",
        "wa_title": "Pre-review your document\nbefore booking",
        "wa_body": "Send your bank form or requirement to +598 99 431 185 before your signing appointment.",
        "reel_scenes": [
            {
                "bg": C_CARBON,
                "kicker": "CERTIFICATIONS · MALDONADO",
                "headline": ["One local appointment", "saves weeks abroad"],
                "body": "Sign your bank form, Migración income filing, or local Power of Attorney in Punta del Este.",
                "box_kicker": "DIRECT EXECUTION",
                "box_text": "Same-day signature certification with prior review.",
            },
            {
                "bg": C_BRONZE,
                "kicker": "ONE LOCAL APPOINTMENT",
                "headline": ["One local visit,", "zero overseas delays"],
                "body": "Signing in Uruguay avoids weeks of consular legalization, Apostille, and extra shipping steps.",
                "box_kicker": "ADVANCE WRITTEN REVIEW",
                "box_text": "Written coordination in English and Portuguese.",
            },
            {
                "bg": C_CARBON,
                "kicker": "DIRECT SERVICE · URUGUAY",
                "headline": ["Confirm your signing", "in Punta del Este"],
                "body": "Send your document to +598 99 431 185 via WhatsApp.",
                "has_portrait": True,
            },
        ],
    },
]


if __name__ == "__main__":
    logo = load_logo(56)
    wm = make_watermark(430)
    portrait = extract_clean_portrait(565)
    for cfg in PACKS:
        render_pack(cfg, logo, wm, portrait)
