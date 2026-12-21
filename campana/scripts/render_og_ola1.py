#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial de 6 placas Open Graph (1200x630, Matriz 3A oscura)
para Ola 1 Reconfigurada (Fabricio Rivas · Escribano Público).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageStat

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import render_criterio_en_income_pack as base

FAB_DIR = "/Users/arianawajntraub/Documents/antigravity/elegant-bardeen/fabrica"
sys.path.insert(0, FAB_DIR)
import lint_copys

SITIO_DIR = base.SITIO_DIR
OUT_DIR = os.path.join(SITIO_DIR, "images", "og")
os.makedirs(OUT_DIR, exist_ok=True)

C_CARBON = base.C_CARBON
C_GOLD = base.C_GOLD
C_GOLD_BORDER = base.C_GOLD_BORDER
C_GOLD_LIGHT = base.C_GOLD_LIGHT
C_WHITE = base.C_WHITE
C_PEARL = base.C_PEARL

get_font = base.get_font
load_logo = base.load_logo
make_watermark = base.make_watermark
draw_tracked = base.draw_tracked
wrap_lines = base.wrap_lines

PLATES = [
    {
        "file": "bcu-es-1200x630.jpg",
        "kicker": "SOCIEDADES Y BCU · PUNTA DEL ESTE",
        "title": "Transmisión al BCU y vigencia societaria",
        "subtitle": "Emisión y control en Punta del Este sin depender de Montevideo.",
        "footer": "Escribano Público Fabricio Rivas · SCJ 17058/5 · Punta del Este, Uruguay",
    },
    {
        "file": "renda-pt-1200x630.jpg",
        "kicker": "RESIDÊNCIA DNM · URUGUAI",
        "title": "Certidão notarial de renda e domicílio",
        "subtitle": "Suporte eletrônico na DNM e solução quando o aluguel não tem fatura.",
        "footer": "Escribano Público Fabricio Rivas · SCJ 17058/5 · Punta del Este, Uruguai",
    },
    {
        "file": "poa-en-1200x630.jpg",
        "kicker": "POWER OF ATTORNEY · URUGUAY",
        "title": "Power of Attorney in Punta del Este or abroad",
        "subtitle": "Signed overnight in Uruguay or drafted first for Hague Apostille.",
        "footer": "Independent Escribano Público Fabricio Rivas · SCJ 17058/5 · Uruguay",
    },
    {
        "file": "poa-pt-1200x630.jpg",
        "kicker": "PROCURAÇÃO · URUGUAI",
        "title": "Procuração em Punta del Este ou minuta no Brasil",
        "subtitle": "Assinatura em 24 horas no Uruguai ou texto prévio para cartório e Apostila.",
        "footer": "Escribano Público Fabricio Rivas · SCJ 17058/5 · Punta del Este, Uruguai",
    },
    {
        "file": "mortgage-en-1200x630.jpg",
        "kicker": "REAL ESTATE & MORTGAGE · URUGUAY",
        "title": "Buying property in Uruguay with a bank mortgage",
        "subtitle": "Independent purchase deed protection alongside simultaneous bank loan closing.",
        "footer": "Independent Escribano Público Fabricio Rivas · SCJ 17058/5 · Uruguay",
    },
    {
        "file": "domicilio-en-1200x630.jpg",
        "kicker": "PROOF OF ADDRESS · URUGUAY",
        "title": "Notarial domicile certificate in Punta del Este",
        "subtitle": "Formal proof of address for Uruguayan banks and agencies without utility bills.",
        "footer": "Independent Escribano Público Fabricio Rivas · SCJ 17058/5 · Uruguay",
    },
    {
        "file": "turistico-ley20352-es-1200x630.jpg",
        "kicker": "CERTIFICACIÓN NOTARIAL · LEY 20.352",
        "title": "Certificación notarial para alquiler turístico",
        "subtitle": "Formularios del Registro de Turismo en Punta del Este y Maldonado.",
        "footer": "Escribano Público Fabricio Rivas · SCJ 17058/5 · Punta del Este, Uruguay",
    },
]


def main():
    logo = load_logo(target_height=62)
    wm = make_watermark(size=420)

    for p in PLATES:
        for k in ("kicker", "title", "subtitle", "footer"):
            errs = lint_copys.lint_text(p[k], f"{p['file']}.{k}")
            assert not errs, f"Lint error in {p['file']}: {errs}"

        w, h = 1200, 630
        im = Image.new("RGBA", (w, h), C_CARBON + (255,))
        im.paste(wm, (w - wm.size[0] - 40, (h - wm.size[1]) // 2), wm)
        d = ImageDraw.Draw(im, "RGBA")

        # Marco fino dorado (Matriz 3A)
        d.rectangle([(28, 28), (w - 28, h - 28)], outline=C_GOLD_BORDER, width=1)
        im.paste(logo, (64, 58), logo)

        # Filete superior derecha
        f_tag = get_font(18, "demibold")
        tag = "PUNTA DEL ESTE · MALDONADO"
        tw = int(d.textlength(tag, font=f_tag))
        d.text((w - 64 - tw, 76), tag, font=f_tag, fill=C_GOLD)

        # Kicker
        f_kicker = get_font(22, "demibold")
        draw_tracked(d, (64, 162), p["kicker"], f_kicker, C_GOLD_LIGHT, tracking=3.2)

        # Titular grande Avenir Next DemiBold (caja alta y baja)
        f_title = get_font(54, "demibold")
        title_lines = wrap_lines(d, p["title"], f_title, w - 140)[:2]
        y = 216
        for line in title_lines:
            d.text((64, y), line, font=f_title, fill=C_WHITE)
            y += 66

        # Trazo corto dorado
        d.line([(64, y + 14), (160, y + 14)], fill=C_GOLD, width=3)

        # Subtitulo
        f_sub = get_font(26, "regular")
        sub_lines = wrap_lines(d, p["subtitle"], f_sub, w - 140)[:2]
        sy = y + 36
        for line in sub_lines:
            d.text((64, sy), line, font=f_sub, fill=C_PEARL)
            sy += 36

        # Pie institucional
        d.line([(64, h - 98), (w - 64, h - 98)], fill=C_GOLD_BORDER, width=1)
        f_foot = get_font(21, "medium")
        d.text((64, h - 76), p["footer"], font=f_foot, fill=C_GOLD_LIGHT)

        out_path = os.path.join(OUT_DIR, p["file"])
        rgb = im.convert("RGB")
        rgb.save(out_path, format="JPEG", quality=92, optimize=True)
        luma = ImageStat.Stat(rgb.convert("L")).mean[0]
        assert rgb.size == (1200, 630), f"Invalid size {rgb.size}"
        assert luma <= 39.0, f"Luma {luma:.2f} > 39 on {p['file']}"
        print(f"OK {p['file']} -> {rgb.size}, mean_luma={luma:.2f}")


if __name__ == "__main__":
    main()
