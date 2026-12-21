#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador oficial de 19 placas cuadradas (700x700) para Google Business Profile
basado en los 19 articulos vivos del blog Criterio Notarial (ES · PT · EN)
ordenados con Certificaciones Rapidas primero (01 a 11) y Real Estate / Poderes (12 a 19),
100% alineado a la verdad operativa validada con Fabricio Rivas el 16/12/2026.
"""
import json
import os
import re
import sys
from PIL import Image, ImageDraw, ImageStat

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import render_criterio_en_income_pack as base

FAB_DIR = "/Users/arianawajntraub/Documents/antigravity/elegant-bardeen/fabrica"
sys.path.insert(0, FAB_DIR)
import lint_copys

SITIO_DIR = base.SITIO_DIR
OUT_DIR = os.path.join(SITIO_DIR, "campana", "gbp_blog_actual")
os.makedirs(OUT_DIR, exist_ok=True)

C_CARBON = base.C_CARBON
C_BRONZE = base.C_BRONZE
C_BOX_BG = base.C_BOX_BG
C_GOLD = base.C_GOLD
C_GOLD_BORDER = base.C_GOLD_BORDER
C_GOLD_LIGHT = base.C_GOLD_LIGHT
C_WHITE = base.C_WHITE
C_PEARL = base.C_PEARL
C_MUTED = base.C_MUTED

get_font = base.get_font
load_logo = base.load_logo
make_watermark = base.make_watermark
draw_tracked = base.draw_tracked
wrap_lines = base.wrap_lines

ENTRIES = [
    # --- BLOQUE 1: CERTIFICACIONES RAPIDAS PRIMERO (01 a 11) ---
    {
        "num": 1,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/certificacion-firma-en-el-dia-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/certificacion-firma-en-el-dia-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_01",
        "plate_kicker": "CERTIFICACIÓN EN EL DÍA · PDE",
        "plate_title": "¿Necesitas certificar una\nfirma hoy en Punta del Este?",
        "plate_body": "Envías foto del documento y cédula por WhatsApp para coordinar firma presencial y dejar el acta lista en el día.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver cómo coordinar hoy",
        "gbp_title": "Certificación de firma en el día en Punta del Este y Maldonado",
        "gbp_text": "Problema: necesitas presentar hoy mismo una autorización, formulario o declaración con firma certificada y no puedes perder media jornada en mostrador.\n\nSolución: envías foto clara del documento y tu cédula o pasaporte vigente por WhatsApp; confirmamos alcance, preparamos el acta y coordinamos firma presencial en el día en Punta del Este o Maldonado (Matrícula SCJ 17058/5).\n\nEscribe ahora al +598 99 431 185.",
    },
    {
        "num": 2,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/carta-poder-o-poder-vehiculo-1/",
        "url": "https://escribanofabriciorivas.com/carta-poder-o-poder-vehiculo-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_02",
        "plate_kicker": "VEHÍCULOS EN EL DÍA · PDE",
        "plate_title": "¿Cruzas frontera o vas a SUCIVE\ncon auto a otro nombre?",
        "plate_body": "Carta poder vehicular en el día en Punta del Este y Maldonado (UY, AR o BR) enviando libreta y documento.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía vehicular en el blog",
        "gbp_title": "Carta poder vehicular en el día en Punta del Este y Maldonado",
        "gbp_text": "Problema: necesitas cruzar a Argentina o Brasil con un vehículo a nombre de otra persona (matrícula uruguaya, argentina o brasileña) o gestionar en SUCIVE/Intendencia y no tienes autorización notarial válida.\n\nSolución: envías por WhatsApp foto de la libreta del vehículo y pasaporte, DNI o cédula; preparamos tu carta poder en el día con firma presencial a coordinar en Punta del Este o Maldonado. También instrumentamos compraventa si el auto ya tiene título anterior (Matrícula SCJ 17058/5).\n\nCoordina por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 3,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/certificado-de-ingresos-maldonado/",
        "url": "https://escribanofabriciorivas.com/certificado-de-ingresos-maldonado/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_03",
        "plate_kicker": "INGRESOS · MIGRACIÓN Y BANCOS",
        "plate_title": "¿Turno encima y tus ingresos\nsin certificado notarial?",
        "plate_body": "Acreditación para Migración, bancos o alquileres con revisión por WhatsApp y opción en Soporte Notarial Electrónico.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía de ingresos",
        "gbp_title": "Certificado notarial de ingresos y medios de vida en Uruguay",
        "gbp_text": "Problema: tienes fecha próxima en Dirección Nacional de Migración, un banco o garantía de alquiler, cobras del exterior o como independiente y temes que observen tus comprobantes.\n\nSolución: revisamos recibos, contratos o facturación por WhatsApp antes de redactar, y emitimos tu certificado notarial de ingresos en Uruguay con opción de Soporte Notarial Electrónico para cargas en línea (SCJ 17058/5).\n\nEnvía tu requisito por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 4,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/certificacion-de-firma-o-certificado-notarial-1/",
        "url": "https://escribanofabriciorivas.com/certificacion-de-firma-o-certificado-notarial-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_04",
        "plate_kicker": "BPS · DGI · ORGANISMOS",
        "plate_title": "¿Te piden firma certificada\no certificado notarial?",
        "plate_body": "Dos actos distintos en BPS o DGI. Envías el texto del requisito por WhatsApp y confirmamos cuál corresponde antes de ir.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver diferencia en el blog",
        "gbp_title": "¿Certificación de firma o certificado notarial en BPS y DGI?",
        "gbp_text": "Problema: perder un turno en BPS, DGI o un banco por llevar una firma certificada cuando el organismo exigía certificado notarial de personería o vigencia (o a la inversa).\n\nSolución: envías por WhatsApp la foto o captura exacta del pedido que te dieron; el Escribano Público confirma qué acto corresponde y qué respaldo aplica antes de firmar (Matrícula SCJ 17058/5).\n\nEscribe por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 5,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/declaracion-jurada-firma-certificada-1/",
        "url": "https://escribanofabriciorivas.com/declaracion-jurada-firma-certificada-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_05",
        "plate_kicker": "DDJJ · POSESIÓN Y RESPALDOS",
        "plate_title": "¿Retuvieron tu moto o auto,\no rechazan tu declaración?",
        "plate_body": "DDJJ de posesión vehicular, domicilio o trámites ante organismos con firma certificada revisada antes por WhatsApp.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver más en el blog",
        "gbp_title": "Declaración jurada con firma certificada (posesión moto/auto, domicilio y trámites)",
        "gbp_text": "Problema: Policía o Intendencia retienen tu moto o auto por falta de chapa o libreta a tu nombre, o un banco u organismo rechaza tu declaración jurada por modelo incompleto.\n\nSolución: envías por WhatsApp el instructivo o constancia junto a tu documento; el Escribano Público redacta o revisa el alcance antes de certificar tu firma presencial en Punta del Este o Maldonado (Matrícula SCJ 17058/5).\n\nConsulta por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 6,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/certificacion-firma-banco-maldonado-1/",
        "url": "https://escribanofabriciorivas.com/certificacion-firma-banco-maldonado-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_06",
        "plate_kicker": "BANCOS · PUNTA DEL ESTE",
        "plate_title": "¿El banco devolvió tu\nformulario sin certificar?",
        "plate_body": "Revisamos el documento bancario y tu identidad por WhatsApp para dejar tu firma certificada lista sin perder turnos.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver más en el blog",
        "gbp_title": "Certificación de firma para bancos y formularios en Maldonado",
        "gbp_text": "Problema: presentas formularios bancarios o autorizaciones del exterior y el banco los rechaza por faltar certificación notarial de firma o por inconsistencias en los datos consignados.\n\nSolución: revisamos el formulario por WhatsApp antes de tu cita y certificamos tu firma en Punta del Este o Maldonado con todos los recaudos exigidos por la entidad bancaria (Matrícula SCJ 17058/5).\n\nEnvía tu documento por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 7,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/certificaciones-notariales-1/",
        "url": "https://escribanofabriciorivas.com/certificaciones-notariales-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_07",
        "plate_kicker": "CERTIFICACIONES NOTARIALES",
        "plate_title": "Un contrato sin fe pública\ndemora o cae en ventanilla",
        "plate_body": "Confirmamos por WhatsApp qué certificación notarial exige quien recibe el documento y preparamos el acta en regla.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver criterios en el blog",
        "gbp_title": "Certificaciones notariales en Punta del Este y Maldonado sin letra chica",
        "gbp_text": "Problema: presentar un contrato privado, autorización o copia simple sin respaldo notarial genera rechazos en bancos, empresas u oficinas públicas en Uruguay.\n\nSolución: revisamos por WhatsApp qué te exige la institución receptora para emitir la certificación de firma o el certificado notarial adecuado en Punta del Este y Maldonado (Matrícula SCJ 17058/5).\n\nCoordina por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 8,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/escribano-inac-maldonado-1/",
        "url": "https://escribanofabriciorivas.com/escribano-inac-maldonado-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_08",
        "plate_kicker": "EMPRESAS · INAC MALDONADO",
        "plate_title": "¿Un certificado observado\ndetiene tu local ante INAC?",
        "plate_body": "Validamos personería jurídica, vigencia y contrato del local por WhatsApp para acelerar tu habilitación en Maldonado.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía INAC en el blog",
        "gbp_title": "Trámites INAC en Maldonado: habilitación y cambio de titularidad",
        "gbp_text": "Problema: abrir o renovar una carnicería o comercio cárnico en Maldonado se detiene cuando INAC observa la personería jurídica, el contrato de alquiler o el certificado notarial.\n\nSolución: envías por WhatsApp el instructivo de INAC y datos societarios para ordenar certificaciones notariales, vigencia y presentación electrónica sin idas y vueltas (Matrícula SCJ 17058/5).\n\nCoordina por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 9,
        "lang": "EN",
        "cta_label": "Learn more",
        "slug": "/income-certificate-uruguay-residency-1/",
        "url": "https://escribanofabriciorivas.com/income-certificate-uruguay-residency-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_09",
        "plate_kicker": "RESIDENCY & BANKING · EN",
        "plate_title": "Foreign bank statements\nrejected in Uruguay?",
        "plate_body": "Official certificado notarial de ingresos for Migración residency, remote employees, and banks with WhatsApp pre-review.",
        "box_kicker": "SOLUTION · +598 99 431 185",
        "box_text": "Read full English guide",
        "gbp_title": "Notarial income certificate for Uruguay residency and banks",
        "gbp_text": "Problem: Dirección Nacional de Migración and Uruguayan banks reject raw foreign pay slips, bank exports, or remote contracts without official notarial verification.\n\nSolution: independent Escribano Público Fabricio Rivas reviews your income records in written English via WhatsApp and issues an official certificado notarial de ingresos in Uruguay, with digital issuance option when accepted online (SCJ Reg. 17058/5).\n\nMessage WhatsApp +598 99 431 185.",
    },
    {
        "num": 10,
        "lang": "EN",
        "cta_label": "Learn more",
        "slug": "/notarial-certifications-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/notarial-certifications-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_10",
        "plate_kicker": "NOTARIAL CERTIFICATIONS · EN",
        "plate_title": "Need a signature certified\ntoday in Punta del Este?",
        "plate_body": "Same-day signature certification, local POAs, leases, and income proof with prior WhatsApp pre-review.",
        "box_kicker": "SOLUTION · +598 99 431 185",
        "box_text": "Read English checklist",
        "gbp_title": "Same-day signature certification and foreign filings in Punta del Este",
        "gbp_text": "Problem: foreign banks, overseas filings, vehicle border permits, or seasonal leases require fast certified signatures while you are in Punta del Este for just a few days.\n\nSolution: share your document and valid passport in written English via WhatsApp for advance review. We arrange same-day signature certification by scheduled signing in Punta del Este, plus clear Apostille steps when used abroad (SCJ 17058/5).\n\nMessage WhatsApp +598 99 431 185.",
    },
    {
        "num": 11,
        "lang": "PT",
        "cta_label": "Saiba mais",
        "slug": "/cartorio-punta-del-este-brasileiros-temporada/",
        "url": "https://escribanofabriciorivas.com/cartorio-punta-del-este-brasileiros-temporada/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_11",
        "plate_kicker": "BRASILEIROS NA TEMPORADA",
        "plate_title": "Precisa de cartório hoje\nem Punta del Este?",
        "plate_body": "Reconhecimento de firma no mesmo dia, locação de temporada, carta poder veicular e certidão de renda pelo WhatsApp.",
        "box_kicker": "SOLUÇÃO · +598 99 431 185",
        "box_text": "Ver soluções no blog",
        "gbp_title": "Cartório em Punta del Este para brasileiros na temporada",
        "gbp_text": "Problema: no verão em Punta del Este surgem assinaturas em bancos, contratos de locação de temporada, carta poder veicular ou certidão de renda na DNM sem saber quem atende em português.\n\nSolução: você envia foto do documento pelo WhatsApp para conferência prévia em português e coordena reconhecimento de firma no mesmo dia com horário marcado em Punta del Este (Matrícula SCJ 17058/5).\n\nFale por escrito pelo WhatsApp +598 99 431 185.",
    },
    # --- BLOQUE 2: REAL ESTATE Y PODERES (12 a 19) ---
    {
        "num": 12,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/documentos-comprar-propiedad-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/documentos-comprar-propiedad-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_12",
        "plate_kicker": "REAL ESTATE · PUNTA DEL ESTE",
        "plate_title": "Tu seña corre riesgo si\nreservas sin revisar",
        "plate_body": "Auditamos títulos, BPS, Catastro y reglamento antes de señar casas, barrios privados o compras con préstamo bancario.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver más en el blog",
        "gbp_title": "Tu seña en Punta del Este: qué audita tu Escribano antes de firmar",
        "gbp_text": "Problema: encuentras apartamento, casa, chacra o lote en barrio privado en Punta del Este y te piden señar esta semana sin saber si hay deudas, obras sin declarar en BPS o vicios en el título.\n\nSolución: tu Escribano Público independiente revisa el borrador de reserva, estructura la custodia notarial de la seña y lleva toda tu compraventa normal (incluso en firma simultánea cuando compras con banco) antes de comprometer fondos (Matrícula SCJ 17058/5).\n\nEnvía tu consulta por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 13,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/boleto-reserva-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/boleto-reserva-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_13",
        "plate_kicker": "BOLETO DE RESERVA · PDE",
        "plate_title": "¿Vas a girar la seña con un\nborrador sin cláusula segura?",
        "plate_body": "Revisamos plazos, custodia notarial de la seña y devolución protegida antes de que transfieras dinero.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía de reserva",
        "gbp_title": "Boleto de reserva en Punta del Este: protege tu seña antes de girar",
        "gbp_text": "Problema: por entusiasmo o miedo a perder el apartamento firmas un boleto estándar con fecha corta y sin salida clara si el estudio de títulos descubre una observación.\n\nSolución: envías el borrador por WhatsApp antes de firmar o girar la seña; tu Escribano Público ajusta plazos realistas, custodia notarial de la seña y condiciones de devolución íntegra si el bien no está en orden (SCJ 17058/5).\n\nEnvía tu borrador al +598 99 431 185.",
    },
    {
        "num": 14,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/promesa-compraventa-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/promesa-compraventa-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_14",
        "plate_kicker": "REAL ESTATE · ESCRITURACIÓN",
        "plate_title": "¿Pagas cuotas o pozo sin\nproteger tu derecho real?",
        "plate_body": "Una promesa de compraventa inscripta y auditada resguarda tus entregas frente a embargos o cambios antes de escriturar.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía de promesa",
        "gbp_title": "Promesa de compraventa en Punta del Este: resguardo antes de escriturar",
        "gbp_text": "Problema: entregar dinero en cuotas o comprar a plazo mediante acuerdos simples deja expuesta tu inversión si aparecen embargos sobre el vendedor antes de firmar la escritura definitiva.\n\nSolución: tu Escribano Público independiente estudia títulos y registros, redacta la promesa de compraventa e inscribe el derecho en el Registro de la Propiedad en protección de cada pago (Matrícula SCJ 17058/5).\n\nConsulta tu operación por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 15,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/compraventa-inmuebles-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/compraventa-inmuebles-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_15",
        "plate_kicker": "COMPRAVENTA · PUNTA DEL ESTE",
        "plate_title": "Tu próxima casa puede\nocultar deudas o embargos",
        "plate_body": "Antes de firmar la escritura definitiva, auditamos la historia de títulos, gravámenes, BPS y tributos en Maldonado.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver más en el blog",
        "gbp_title": "Compraventa de inmuebles en Punta del Este: resguardo jurídico total",
        "gbp_text": "Problema: una propiedad puede mostrar buen precio y esconder embargos personales del vendedor, hipotecas sin levantar, gastos comunes atrasados o aportes de obra pendientes ante BPS.\n\nSolución: tu Escribano Público independiente realiza el estudio completo de títulos, solicita certificados registrales y de Intendencia de Maldonado y autoriza la escritura segura (Matrícula SCJ 17058/5).\n\nConsulta antes de firmar por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 16,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/documentacion-vender-propiedad-punta-del-este-1/",
        "url": "https://escribanofabriciorivas.com/documentacion-vender-propiedad-punta-del-este-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_16",
        "plate_kicker": "VENTA INMOBILIARIA · PDE",
        "plate_title": "¿Aparece comprador y faltan\nplanos o BPS de tu casa?",
        "plate_body": "Ordenamos títulos, planos y certificados antes de aceptar plazos de entrega que puedan imponerte multas de salida.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver qué revisar al vender",
        "gbp_title": "Documentación para vender una propiedad en Punta del Este sin multas",
        "gbp_text": "Problema: firmas una reserva de venta con fecha cercana de escritura y luego descubres planos desactualizados, reformas sin cierre en BPS o títulos incompletos que ponen en riesgo los plazos pactados.\n\nSolución: revisamos de entrada títulos, planos, poderes de copropietarios y situación municipal para que comprometas fechas reales de cierre sin sorpresas (Matrícula SCJ 17058/5).\n\nEnvía ubicación y consulta por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 17,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/poderes-desde-el-exterior",
        "url": "https://escribanofabriciorivas.com/poderes-desde-el-exterior?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_17",
        "plate_kicker": "PODERES DESDE EL EXTERIOR",
        "plate_title": "¿Firmaste poder afuera y\nUruguay lo rechaza al cerrar?",
        "plate_body": "Te enviamos borrador con requisitos uruguayos antes de que firmes en tu país y apostilles, evitando demoras de cierre.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía de poderes",
        "gbp_title": "Poderes desde el exterior: borrador previo antes de firmar y apostillar",
        "gbp_text": "Problema: otorgar un poder estándar ante notario extranjero sin los requisitos que exige Uruguay provoca rechazos en bancos, registros o escribanías cuando el cierre ya tiene fecha.\n\nSolución: te enviamos el borrador con los requisitos locales por WhatsApp para que firmes en origen y luego apostilles sin segundas legalizaciones; y si estás en Punta del Este, firmamos poder local de un día para otro (Matrícula SCJ 17058/5).\n\nConsulta por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 18,
        "lang": "EN",
        "cta_label": "Learn more",
        "slug": "/buying-property-punta-del-este-foreigners-1/",
        "url": "https://escribanofabriciorivas.com/buying-property-punta-del-este-foreigners-1/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_18",
        "plate_kicker": "REAL ESTATE · FOREIGN BUYERS",
        "plate_title": "Your deposit deserves\na clear title first",
        "plate_body": "Your independent Escribano audits title, sets notarial custody of the deposit, and prepares local POA next day.",
        "box_kicker": "SOLUTION · +598 99 431 185",
        "box_text": "Read buyer guide in English",
        "gbp_title": "Buying property in Punta del Este safely with an independent Escribano",
        "gbp_text": "Problem: wiring a 10% reservation deposit on a standard contract in Punta del Este leaves your capital exposed if hidden liens, unpaid municipal taxes, or unrecorded building work appear later.\n\nSolution: in Uruguay, the buyer selects an independent Escribano Público. Fabricio Rivas reviews the reservation draft, arranges notarial custody of the deposit, runs full registry due diligence, and drafts a local POA overnight before your flight home (SCJ 17058/5).\n\nWritten English via WhatsApp +598 99 431 185.",
    },
    {
        "num": 19,
        "lang": "PT",
        "cta_label": "Saiba mais",
        "slug": "/comprar-imovel-punta-del-este-tabeliao/",
        "url": "https://escribanofabriciorivas.com/comprar-imovel-punta-del-este-tabeliao/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_19",
        "plate_kicker": "IMÓVEL EM PUNTA DEL ESTE",
        "plate_title": "Seu voo parte antes\nda escritura definitiva?",
        "plate_body": "Assine procuração no Uruguai de um dia para o outro, poupe Apostila de Haia e proteja seu sinal com custódia notarial.",
        "box_kicker": "SOLUÇÃO · +598 99 431 185",
        "box_text": "Ler guia completo no blog",
        "gbp_title": "Comprar imóvel em Punta del Este e assinar procuração em 24 h antes de voltar",
        "gbp_text": "Problema: você escolhe o imóvel em Punta del Este durante uma viagem curta e volta ao Brasil sem deixar a procuração pronta, ficando preso a cartório, Apostila de Haia e prazos curtos de fechamento.\n\nSolução: durante sua estadia em Punta del Este, o Escribano Público Fabricio Rivas revisa o contrato de reserva com custódia notarial do sinal, realiza o estudo completo de títulos e prepara sua procuração local de um dia para o outro (SCJ 17058/5).\n\nAtendimento em português por escrito no WhatsApp +598 99 431 185.",
    },
    # --- BLOQUE 3: NUEVAS OLA 1 (20 a 25) ---
    {
        "num": 20,
        "ola": 1,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/vigencia-sociedad-bcu-punta-del-este/",
        "url": "https://escribanofabriciorivas.com/vigencia-sociedad-bcu-punta-del-este/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_20",
        "plate_kicker": "SOCIEDADES Y BCU · PDE",
        "plate_title": "Tu sociedad pierde fecha\nsi falta vigencia o BCU",
        "plate_body": "Vigencia societaria y transmisión electrónica al BCU resueltas en Punta del Este con revisión por WhatsApp.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Ver guía BCU y vigencia",
        "gbp_title": "Transmisión al BCU y vigencia societaria en Punta del Este",
        "gbp_text": "Problema: tu sociedad tiene una firma bancaria, licitación o compraventa en fecha y aparece pendiente la vigencia societaria, la personería o la transmisión al Banco Central del Uruguay (BCU).\n\nSolución: envías por WhatsApp los datos de tu sociedad y el requisito recibido; el Escribano Público Fabricio Rivas revisa el estado registral, emite el certificado de vigencia y personería y realiza la transmisión electrónica al BCU desde Punta del Este (Matrícula SCJ 17058/5). Antes de firmar, asegura tu operación.\n\nCoordina por WhatsApp al +598 99 431 185.",
    },
    {
        "num": 21,
        "ola": 1,
        "lang": "PT",
        "cta_label": "Saiba mais",
        "slug": "/certidao-renda-residencia-uruguai/",
        "url": "https://escribanofabriciorivas.com/certidao-renda-residencia-uruguai/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_21",
        "plate_kicker": "RESIDÊNCIA E BANCOS · PT",
        "plate_title": "Seu turno na DNM em risco\npor renda ou domicílio?",
        "plate_body": "Certidão de renda em Suporte Notarial Eletrônico e certidão de domicílio para DNM e bancos via WhatsApp.",
        "box_kicker": "SOLUÇÃO · +598 99 431 185",
        "box_text": "Ver guia de renda e domicílio",
        "gbp_title": "Certidão notarial de renda e domicílio no Uruguai (DNM e bancos)",
        "gbp_text": "Problema: você tem data marcada na Migração (DNM) ou em um banco no Uruguai, recebe renda do Brasil e as contas de luz ou água do aluguel seguem no nome do proprietário.\n\nSolução: você envia seus comprovantes de renda, contrato de aluguel e eventual fatura pelo WhatsApp; o Escribano Público Fabricio Rivas revisa o respaldo e emite sua certidão notarial de renda em Suporte Notarial Eletrônico e sua certidão de domicílio em Punta del Este (Matrícula SCJ 17058/5).\n\nAtendimento em português por escrito no WhatsApp +598 99 431 185.",
    },
    {
        "num": 22,
        "ola": 1,
        "lang": "EN",
        "cta_label": "Learn more",
        "slug": "/power-of-attorney-uruguay/",
        "url": "https://escribanofabriciorivas.com/power-of-attorney-uruguay/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_22",
        "plate_kicker": "POWER OF ATTORNEY · URUGUAY",
        "plate_title": "Your closing is at risk\nwith a generic foreign POA",
        "plate_body": "Sign a local POA overnight in Punta del Este, or get our Uruguayan draft to sign and apostille in your country.",
        "box_kicker": "SOLUTION · +598 99 431 185",
        "box_text": "Read full POA guide",
        "gbp_title": "Power of Attorney in Uruguay: next-day in PDE or draft from abroad",
        "gbp_text": "Problem: your property closing, sale, or bank signing in Uruguay approaches while you are flying out or abroad, and a standard foreign Power of Attorney risks rejection at Uruguayan registries or banks.\n\nSolution: in Punta del Este, independent Escribano Público Fabricio Rivas prepares your specific Power of Attorney from one day to the next for scheduled signing. For signings abroad, we send a compliant Uruguayan draft via WhatsApp so you sign locally and obtain the Hague Apostille with clarity (SCJ Reg. 17058/5). Before signing, protect your transaction.\n\nWritten English via WhatsApp +598 99 431 185.",
    },
    {
        "num": 23,
        "ola": 1,
        "lang": "PT",
        "cta_label": "Saiba mais",
        "slug": "/procuracao-uruguai-punta-del-este/",
        "url": "https://escribanofabriciorivas.com/procuracao-uruguai-punta-del-este/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_23",
        "plate_kicker": "PROCURAÇÃO NO URUGUAI · PT",
        "plate_title": "Seu fechamento atrasa com\nprocuração fora do padrão",
        "plate_body": "Assine em Punta del Este de um dia para o outro, ou receba minuta uruguaia para cartório e Apostila no Brasil.",
        "box_kicker": "SOLUÇÃO · +598 99 431 185",
        "box_text": "Ver guia de procuração",
        "gbp_title": "Procuração no Uruguai: em 24 h em Punta del Este ou minuta no Brasil",
        "gbp_text": "Problema: a escritura do seu imóvel, venda ou assinatura bancária no Uruguai tem data definida e uma procuração genérica lavrada fora dos requisitos uruguaios corre risco de recusa em bancos ou registros.\n\nSolução: em Punta del Este, o Escribano Público Fabricio Rivas prepara sua procuração especial de um dia para o outro com horário marcado. Se você assina no Brasil, enviamos a minuta prévia com os requisitos uruguaios pelo WhatsApp para assinar em cartório local e fazer a Apostila de Haia com segurança (Matrícula SCJ 17058/5).\n\nAtendimento em português por escrito no WhatsApp +598 99 431 185.",
    },
    {
        "num": 24,
        "ola": 1,
        "lang": "EN",
        "cta_label": "Learn more",
        "slug": "/buying-property-uruguay-mortgage/",
        "url": "https://escribanofabriciorivas.com/buying-property-uruguay-mortgage/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_24",
        "plate_kicker": "MORTGAGE CLOSING · URUGUAY",
        "plate_title": "Your mortgage closing\nneeds your own Escribano",
        "plate_body": "The bank handles its mortgage; your independent Escribano runs title checks and signs your standard purchase deed.",
        "box_kicker": "SOLUTION · +598 99 431 185",
        "box_text": "Read mortgage buyer guide",
        "gbp_title": "Buying property in Uruguay with a mortgage and independent Escribano",
        "gbp_text": "Problem: when financing a home or apartment in Punta del Este with a Uruguayan bank loan, reservation deadlines and bank appraisal timelines often collide, leaving your reservation deposit exposed.\n\nSolution: in Uruguay, purchase and mortgage are two separate acts signed together at closing. The bank manages its mortgage, while independent Escribano Público Fabricio Rivas reviews your reservation terms, arranges notarial custody of the deposit, audits title, and prepares a standard purchase deed referencing the mortgage without adding a separate loan service (SCJ Reg. 17058/5). Your independent Escribano: your interests protected.\n\nWritten English via WhatsApp +598 99 431 185.",
    },
    {
        "num": 25,
        "ola": 1,
        "lang": "EN",
        "cta_label": "Learn more",
        "slug": "/proof-of-address-domicile-certificate-uruguay/",
        "url": "https://escribanofabriciorivas.com/proof-of-address-domicile-certificate-uruguay/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_25",
        "plate_kicker": "PROOF OF ADDRESS · URUGUAY",
        "plate_title": "Your bank file stalls on\nlocal proof of address?",
        "plate_body": "Utility bills still in your landlord's name? We review your lease and issue a notarial domicile certificate.",
        "box_kicker": "SOLUTION · +598 99 431 185",
        "box_text": "Read proof of address guide",
        "gbp_title": "Notarial proof of address and domicile certificate in Uruguay",
        "gbp_text": "Problem: you are renting in Punta del Este or Maldonado and a Uruguayan bank or public agency requests formal proof of address, while utility bills remain under your landlord's name.\n\nSolution: send your lease agreement, passport, and any available service bill by WhatsApp. Independent Escribano Público Fabricio Rivas reviews the backing records and sworn declaration to issue your official certificado notarial de domicilio in Punta del Este (SCJ Reg. 17058/5).\n\nWritten English via WhatsApp +598 99 431 185.",
    },
    {
        "num": 26,
        "ola": 1,
        "lang": "ES",
        "cta_label": "Más información",
        "slug": "/certificacion-notarial-inmuebles-uso-turistico/",
        "url": "https://escribanofabriciorivas.com/certificacion-notarial-inmuebles-uso-turistico/?utm_source=gbp&utm_medium=organic&utm_campaign=gbp_blog_26",
        "plate_kicker": "LEY 20.352 · PUNTA DEL ESTE",
        "plate_title": "Certificación notarial\npara alquiler turístico",
        "plate_body": "180 días para regularizar inmuebles de uso turístico. Certificación notarial de formularios en Maldonado.",
        "box_kicker": "SOLUCIÓN · +598 99 431 185",
        "box_text": "Coordina tu certificación",
        "gbp_title": "Certificación notarial alquiler turístico (Ley 20.352) · Maldonado",
        "gbp_text": "Problema: Si administras o alquilas un inmueble de uso turístico en Punta del Este o Maldonado, el decreto de la Ley 20.352 (firmado el 16 de diciembre de 2026, vigente desde su publicación en el Diario Oficial) exige inscripción en el Registro de Prestadores de Servicios Turísticos (180 días corridos para regularizar quienes ya operan y registro previo para nuevas unidades), exhibir el número de registro en plataformas y presentar formularios con certificación notarial obligatoria.\n\nSolución: En el estudio realizamos la certificación notarial de cada formulario para inmobiliarias, administradores y propietarios en Punta del Este y Maldonado. Atención directa en Punta del Este, también con coordinación previa a distancia.\n\nEnvía por WhatsApp al +598 99 431 185 la localidad del inmueble y si figura a nombre de persona física o sociedad para coordinar tu certificación.\n\nFabricio Rivas · Escribano Público · Matrícula SCJ 17058/5",
    },
]

EXTRA_FORBIDDEN = re.compile(
    r"\b(escrow|bilingual|english[- ]speaking|public accountant|cpa|before traveling|before the trip|30-year|30 years|30 anos|traba|trabas|trabar|arancel|mailto:|porto seguro|sura|mapfre|sbi|abogado|urgente|urgencias|qué llevar|qué traer|solo ante ti|do not|don't|stop|extravío|extravio)\b",
    re.IGNORECASE,
)


def validate_entries():
    for e in ENTRIES:
        for field in ("plate_kicker", "plate_title", "plate_body", "box_kicker", "box_text", "gbp_title", "gbp_text"):
            val = e[field]
            if e["lang"] == "ES":
                errs = lint_copys.lint_text(val, f"gbp_{e['num']:02d}.{field}")
                assert not errs, f"Lint failed on #{e['num']} {field}: {errs}"
            else:
                assert "—" not in val, f"Em-dash in #{e['num']} {field}"
                assert not re.search(r"\b[a-záéíóúüñ]+mente\b", val, re.I), f"-mente in #{e['num']} {field}: {val}"
            m = EXTRA_FORBIDDEN.findall(val)
            assert not m, f"Forbidden term {m} in #{e['num']} {field}"
    print(f"ALL {len(ENTRIES)} ENTRIES PASSED LINT & BRAND LOCKS (0 ERRORS)")


def render_one(entry: dict, total_entries: int, logo_s: Image.Image, wm_s: Image.Image):
    bg = C_CARBON if entry["num"] % 2 == 1 else C_BRONZE
    g_w, g_h = 700, 700
    g = Image.new("RGBA", (g_w, g_h), bg + (255,))
    g.paste(wm_s, ((g_w - wm_s.size[0]) // 2, (g_h - wm_s.size[1]) // 2), wm_s)
    dg = ImageDraw.Draw(g, "RGBA")
    dg.rectangle([(24, 24), (g_w - 24, g_h - 24)], outline=C_GOLD_BORDER, width=1)
    g.paste(logo_s, (52, 46), logo_s)

    badge_txt = f"{entry['num']:02d} / {total_entries} · {entry['lang']}"
    f_pill = get_font(15, "demibold")
    bw = int(dg.textlength(badge_txt, font=f_pill)) + 28
    bx1 = g_w - 52 - bw
    dg.rounded_rectangle([(bx1, 48), (g_w - 52, 82)], radius=17, fill=C_BOX_BG + (235,), outline=C_GOLD_BORDER, width=1)
    dg.text((bx1 + 14, 55), badge_txt, font=f_pill, fill=C_GOLD_LIGHT)

    draw_tracked(dg, (52, 110), entry["plate_kicker"], get_font(15, "demibold"), C_GOLD, tracking=1.8)
    f_gh = get_font(38, "demibold")
    gy = 144
    for raw_line in entry["plate_title"].split("\n"):
        for ln in wrap_lines(dg, raw_line, f_gh, 596):
            dg.text((52, gy), ln, font=f_gh, fill=C_WHITE)
            gy += 46
    gy += 10
    dg.line([(52, gy), (142, gy)], fill=C_GOLD, width=2)
    gy += 18

    f_gb = get_font(23, "regular")
    for ln in wrap_lines(dg, entry["plate_body"], f_gb, 596):
        dg.text((52, gy), ln, font=f_gb, fill=C_PEARL)
        gy += 31
    assert gy <= 454, f"Body overflow on gbp_blog_{entry['num']:02d}: gy={gy}"

    dg.rounded_rectangle([(52, 464), (648, 566)], radius=14, fill=C_BOX_BG + (242,), outline=C_GOLD_BORDER, width=1)
    draw_tracked(dg, (74, 482), entry["box_kicker"], get_font(14, "demibold"), C_GOLD_LIGHT, tracking=1.8)
    f_box = get_font(23, "medium")
    box_w = dg.textlength(entry["box_text"], font=f_box)
    assert box_w <= 520, f"Box text collides with chevron on gbp_blog_{entry['num']:02d}: width={box_w:.1f}"
    dg.text((74, 514), entry["box_text"], font=f_box, fill=C_WHITE)
    dg.line([(610, 517), (620, 526), (610, 535)], fill=C_GOLD_LIGHT, width=3)

    dg.line([(52, 592), (648, 592)], fill=C_GOLD_BORDER, width=1)
    dg.text((52, 608), "Fabricio Rivas · Escribano Público (SCJ 17058/5)", font=get_font(18, "medium"), fill=C_WHITE)
    conj = {"ES": "y", "PT": "e", "EN": "&"}.get(entry["lang"], "y")
    dg.text((52, 636), f"Punta del Este {conj} Maldonado · escribanofabriciorivas.com", font=get_font(16, "regular"), fill=C_MUTED)

    fname = f"gbp_blog_{entry['num']:02d}.jpg"
    out_path = os.path.join(OUT_DIR, fname)
    g.convert("RGB").save(out_path, "JPEG", quality=92, optimize=True)
    luma = ImageStat.Stat(Image.open(out_path).convert("L")).mean[0]
    assert luma <= 39.0, f"Luma > 39 on {out_path}: {luma:.2f}"
    entry["image"] = f"/campana/gbp_blog_actual/{fname}"
    print(f"OK {fname} ({entry['lang']}) | gy={gy} | mean_luma={luma:.2f} | bytes={os.path.getsize(out_path)}")


if __name__ == "__main__":
    validate_entries()
    logo_s = load_logo(target_height=36)
    wm_s = make_watermark(size=280)
    total = len(ENTRIES)
    for e in ENTRIES:
        render_one(e, total, logo_s, wm_s)
    json.dump(ENTRIES, open(os.path.join(OUT_DIR, "entries.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"ALL {total} GBP BLOG PLATES + ENTRIES.JSON READY")
