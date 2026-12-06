#!/usr/bin/env python3
"""
Generator Presentasi PowerPoint (.pptx) Editorial-Akademik — Kelompok 4 (KARMA)
Mata Kuliah: Natural Language Processing (NLP) - Universitas Mercu Buana

Desain Ulang ("Mahasiswa Ambis Teknik Informatika"):
- Gaya Editorial Bersih & High-Contrast (Anti AI-Neon Slop, Zero Watermark)
- Slide 1 & 14: Deep Academic Navy (#0B192C) sebagai jangkar pembuka & penutup
- Slide 2–13: Crisp Light Canvas (#F8FAFC) dengan kartu putih (#FFFFFF), batas halus (#E2E8F0),
  dan palet fungsional UMB (Navy #1E3A8A, Blue #2563EB, Emerald #059669, Coral #DC2626, Amber #D97706)
- Menyematkan grafik Matplotlib 300 DPI terverifikasi & tangkapan layar aplikasi asli KARMA
- Menyertakan Naskah Pembicara (Speaker Notes) lengkap di setiap slide untuk Yoga, Haikal, & Lukman
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# --- PALET WARNA EDITORIAL AKADEMIK ---
NAVY_HERO = RGBColor(11, 25, 44)        # #0B192C
NAVY_CARD = RGBColor(21, 41, 69)        # #152945
NAVY_BORDER = RGBColor(45, 74, 115)     # #2D4A73

BG_LIGHT = RGBColor(248, 250, 252)      # #F8FAFC (Canvas bersih ramah proyektor)
CARD_WHITE = RGBColor(255, 255, 255)    # #FFFFFF
BORDER_LIGHT = RGBColor(226, 232, 240)  # #E2E8F0

INK_PRIMARY = RGBColor(15, 23, 42)      # #0F172A
INK_MUTED = RGBColor(71, 85, 105)       # #475569
INK_LIGHT = RGBColor(148, 163, 184)     # #94A3B8
TEXT_WHITE = RGBColor(248, 250, 252)    # #F8FAFC

UMB_BLUE = RGBColor(30, 58, 138)        # #1E3A8A
TECH_BLUE = RGBColor(37, 99, 235)       # #2563EB
EMERALD = RGBColor(5, 150, 105)         # #059669
EMERALD_SOFT = RGBColor(236, 253, 245)  # #ECFDF5
AMBER = RGBColor(217, 119, 6)           # #D97706
AMBER_GOLD = RGBColor(245, 158, 11)     # #F59E0B
AMBER_SOFT = RGBColor(255, 251, 235)    # #FFFBEB
CORAL = RGBColor(220, 38, 38)           # #DC2626
CORAL_SOFT = RGBColor(254, 242, 242)    # #FEF2F2
BLUE_SOFT = RGBColor(239, 246, 255)     # #EFF6FF

FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"


def create_slide(prs, bg_color=BG_LIGHT):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = bg_color
    bg.line.fill.background()
    return slide


def add_rect(slide, left, top, width, height, fill_color, border_color=None, border_pt=1.0, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded:
        try:
            shp.adjustments[0] = 0.04
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_text(slide, left, top, width, height, text, size=12, color=INK_PRIMARY, bold=False, italic=False,
             align=PP_ALIGN.LEFT, font_name=FONT_MAIN, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_header(slide, section_tag, title_text, slide_num, dark=False):
    """Header editorial konsisten dengan penomoran slide dan garis aksen tipis."""
    tag_color = AMBER_GOLD if dark else TECH_BLUE
    title_color = TEXT_WHITE if dark else INK_PRIMARY
    num_color = INK_LIGHT if dark else INK_MUTED
    line_color = NAVY_BORDER if dark else BORDER_LIGHT

    # Pill tag kecil di kiri atas
    add_text(slide, Inches(0.65), Inches(0.35), Inches(8.0), Inches(0.3),
             section_tag.upper(), size=10.5, color=tag_color, bold=True, font_name=FONT_MONO)

    # Nomor slide & identitas kelompok di kanan atas
    add_text(slide, Inches(9.0), Inches(0.35), Inches(3.68), Inches(0.3),
             f"KARMA  •  KELOMPOK 4  •  {slide_num:02d}/14", size=9.5, color=num_color, bold=True,
             align=PP_ALIGN.RIGHT, font_name=FONT_MONO)

    # Judul utama slide
    add_text(slide, Inches(0.65), Inches(0.62), Inches(12.0), Inches(0.55),
             title_text, size=24, color=title_color, bold=True)

    # Garis pemisah tipis
    add_rect(slide, Inches(0.65), Inches(1.22), Inches(12.03), Inches(0.02), line_color, rounded=False)


def add_footer(slide, speaker_text, insight_text, dark=False):
    line_color = NAVY_BORDER if dark else BORDER_LIGHT
    text_color = INK_LIGHT if dark else INK_MUTED
    accent = AMBER_GOLD if dark else EMERALD

    add_rect(slide, Inches(0.65), Inches(6.95), Inches(12.03), Inches(0.015), line_color, rounded=False)
    add_text(slide, Inches(0.65), Inches(7.02), Inches(4.5), Inches(0.3),
             f"Pembicara: {speaker_text}", size=9.5, color=text_color, bold=True)
    add_text(slide, Inches(5.2), Inches(7.02), Inches(7.48), Inches(0.3),
             insight_text, size=9.5, color=accent, bold=True, align=PP_ALIGN.RIGHT)


def set_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = notes_text.strip()


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    logo_umb = "frontend/public/logo_mercubuana.png"
    logo_karma = "assets/logo.png"
    landing_ss = "assets/screenshots/karma_landing_page.png"

    chart_split = "presentation/charts/chart_split.png"
    chart_loss = "presentation/charts/chart_loss.png"
    chart_bench = "presentation/charts/chart_benchmark.png"
    chart_robust = "presentation/charts/chart_robustness.png"

    # =========================================================================
    # SLIDE 1: COVER HERO (DEEP ACADEMIC NAVY)
    # =========================================================================
    s1 = create_slide(prs, NAVY_HERO)

    # Aksen garis atas tipis emas
    add_rect(s1, Inches(0), Inches(0), Inches(13.333), Inches(0.08), AMBER_GOLD, rounded=False)

    # Badge Logo Putih di Kiri Atas agar logo UMB & KARMA tajam sempurna
    add_rect(s1, Inches(0.7), Inches(0.55), Inches(2.85), Inches(0.85), CARD_WHITE, BORDER_LIGHT)
    if os.path.exists(logo_umb):
        s1.shapes.add_picture(logo_umb, Inches(0.88), Inches(0.63), height=Inches(0.68))
    if os.path.exists(logo_karma):
        s1.shapes.add_picture(logo_karma, Inches(2.55), Inches(0.65), height=Inches(0.64))

    # Pill Kelompok 4
    add_rect(s1, Inches(0.7), Inches(1.75), Inches(4.5), Inches(0.38), NAVY_CARD, AMBER_GOLD, border_pt=1.2)
    add_text(s1, Inches(0.82), Inches(1.79), Inches(4.26), Inches(0.3),
             "KELOMPOK 4  //  FIRST PRESENTER  •  NLP 2026", size=10.5, color=AMBER_GOLD, bold=True, font_name=FONT_MONO, anchor=MSO_ANCHOR.MIDDLE)

    # Judul Besar
    add_text(s1, Inches(0.7), Inches(2.3), Inches(7.0), Inches(1.1),
             "KARMA", size=60, color=TEXT_WHITE, bold=True)
    add_text(s1, Inches(0.7), Inches(3.38), Inches(7.1), Inches(0.7),
             "Keluhan Akademik & Respons Mahasiswa Otomatis", size=22, color=AMBER_GOLD, bold=True)
    add_text(s1, Inches(0.7), Inches(4.05), Inches(6.9), Inches(0.95),
             "Implementasi IndoBERT Fine-Tuned, ML Klasik, dan In-Context LLM untuk Sistem Triase Multi-Kelas 11 Biro Universitas Mercu Buana.",
             size=13.5, color=INK_LIGHT)

    # Strip Pencapaian 100%
    add_rect(s1, Inches(0.7), Inches(5.35), Inches(6.9), Inches(1.25), NAVY_CARD, EMERALD, border_pt=1.5)
    add_text(s1, Inches(0.95), Inches(5.48), Inches(6.4), Inches(0.3),
             "STATUS PROYEK: 100% SELESAI PENUH (END-TO-END)", size=11, color=EMERALD, bold=True, font_name=FONT_MONO)
    add_text(s1, Inches(0.95), Inches(5.82), Inches(6.4), Inches(0.65),
             "Dataset 44.550 Baris di 3 Platform Dunia  •  IndoBERT GPU RTX 4060 (100% F1)\nAplikasi Web Full-Stack (React 18 + FastAPI + PostgreSQL 16) Siap Demo",
             size=11.5, color=TEXT_WHITE)

    # Panel Kanan: 3 Kartu Profil Tim (Crisp Initials Avatar)
    team = [
        ("YG", "Yoga", "FULLSTACK LEAD & SYSTEM ARCHITECT", "Arsitektur Sistem, React 18, FastAPI, Integrasi PyTorch & Live Demo", TECH_BLUE),
        ("HK", "Haikal", "DATA & MACHINE LEARNING ENGINEER", "Kurasi Korpus 44.550, Training RTX 4060, & 3-Way Benchmark", EMERALD),
        ("LK", "Lukman", "NLP SPECIALIST & PLATFORM/QA ENGINEER", "Leksikon 200+ Slang, PII Masking, RAG 10 SOP & Analisis Sarkasme", AMBER_GOLD),
    ]
    top_y = 1.45
    for init, nama, peran, tugas, col in team:
        add_rect(s1, Inches(8.15), Inches(top_y), Inches(4.5), Inches(1.62), NAVY_CARD, NAVY_BORDER, border_pt=1.2)
        add_rect(s1, Inches(8.15), Inches(top_y), Inches(0.1), Inches(1.62), col, rounded=False)
        # Circle initials
        av = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(8.45), Inches(top_y + 0.35), Inches(0.75), Inches(0.75))
        av.fill.solid()
        av.fill.fore_color.rgb = col
        av.line.fill.background()
        add_text(s1, Inches(8.45), Inches(top_y + 0.35), Inches(0.75), Inches(0.75),
                 init, size=18, color=TEXT_WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        add_text(s1, Inches(9.4), Inches(top_y + 0.2), Inches(3.05), Inches(0.35), nama, size=18, color=TEXT_WHITE, bold=True)
        add_text(s1, Inches(9.4), Inches(top_y + 0.56), Inches(3.05), Inches(0.28), peran, size=9.5, color=col, bold=True, font_name=FONT_MONO)
        add_text(s1, Inches(9.4), Inches(top_y + 0.88), Inches(3.05), Inches(0.6), tugas, size=10.5, color=INK_LIGHT)
        top_y += 1.85

    set_notes(s1, """[PEMBICARA: YOGA]
Selamat pagi Bapak/Ibu Dosen pengampu mata kuliah NLP serta rekan-rekan sekalian. Kami dari Kelompok 4—saya Yoga (Fullstack Lead), Haikal (Data & ML Engineer), dan Lukman (NLP & QA Engineer).
Tampil di urutan pertama, kami membawa proyek KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis) yang progresnya telah selesai 100% penuh dari hulu ke hilir: dataset 44.550 baris, fine-tuning IndoBERT mandiri di GPU lokal, benchmark 3 paradigma, hingga aplikasi web produksi yang siap kami demokan hari ini.""")

    # =========================================================================
    # SLIDE 2: DISORIENTASI BIROKRASI & EKSTREMITAS LINGUISTIK
    # =========================================================================
    s2 = create_slide(prs, BG_LIGHT)
    add_header(s2, "01 // Project Background & Urgensi", "Dua Masalah Nyata: Disorientasi Biro & Bahasa Mahasiswa", 2)

    # Kiri: Kartu Disorientasi Birokrasi
    add_rect(s2, Inches(0.65), Inches(1.5), Inches(5.85), Inches(4.25), CARD_WHITE, BORDER_LIGHT)
    add_rect(s2, Inches(0.65), Inches(1.5), Inches(5.85), Inches(0.08), UMB_BLUE, rounded=False)
    add_text(s2, Inches(0.95), Inches(1.72), Inches(5.25), Inches(0.35), "1. Disorientasi 11 Unit Layanan Kampus", size=16, color=UMB_BLUE, bold=True)
    add_text(s2, Inches(0.95), Inches(2.08), Inches(5.25), Inches(0.55),
             "Mahasiswa bingung membedakan wewenang 10 Biro + Satgas PPKS, sehingga aduan sering salah alamat:", size=11.5, color=INK_MUTED)

    mismatches = [
        ("AC Ruang Kelas Mati", "BAP (Akademik)", "BSP (Sarpras)"),
        ("Dosen Telat / Mangkir", "HUMAS", "BPM (Mutu)"),
        ("Portal SIA Down / Wi-Fi", "Loket ULT", "BTI (Teknologi)"),
    ]
    my = 2.8
    for keluhan, salah, benar in mismatches:
        add_rect(s2, Inches(0.95), Inches(my), Inches(5.25), Inches(0.75), BG_LIGHT, BORDER_LIGHT)
        add_text(s2, Inches(1.1), Inches(my + 0.08), Inches(5.0), Inches(0.25), keluhan, size=11, color=INK_PRIMARY, bold=True)
        add_text(s2, Inches(1.1), Inches(my + 0.36), Inches(2.2), Inches(0.28), f"✗ Masuk ke {salah}", size=10, color=CORAL, bold=True)
        add_text(s2, Inches(3.4), Inches(my + 0.36), Inches(2.6), Inches(0.28), f"✓ Seharusnya {benar}", size=10, color=EMERALD, bold=True)
        my += 0.92

    # Kanan: Kartu Ekstremitas Linguistik
    add_rect(s2, Inches(6.83), Inches(1.5), Inches(5.85), Inches(4.25), CARD_WHITE, BORDER_LIGHT)
    add_rect(s2, Inches(6.83), Inches(1.5), Inches(5.85), Inches(0.08), CORAL, rounded=False)
    add_text(s2, Inches(7.13), Inches(1.72), Inches(5.25), Inches(0.35), "2. Ekstremitas Linguistik Percakapan", size=16, color=CORAL, bold=True)
    add_text(s2, Inches(7.13), Inches(2.08), Inches(5.25), Inches(0.45),
             "Aspirasi ditulis dalam variasi non-baku yang membuat pencocokan kata kunci patah:", size=11.5, color=INK_MUTED)

    chats = [
        ("SINGKATAN WA & TYPO", '"krs d lock gbs bkk siakad kpn bsa bayar ukt"', AMBER, AMBER_SOFT),
        ("SARKASME & IRONI HALUS", '"Terima kasih kampus atas fasilitas sauna gratis di ruang D-202"', CORAL, CORAL_SOFT),
        ("SLANG GAUL JAKSEL", '"jujurly kek oven pengap bgt ac ruang kuliah mati 2 hari"', TECH_BLUE, BLUE_SOFT),
    ]
    cy = 2.68
    for tag, quote, tc, bgc in chats:
        add_rect(s2, Inches(7.13), Inches(cy), Inches(5.25), Inches(0.92), bgc, tc, border_pt=0.8)
        add_text(s2, Inches(7.3), Inches(cy + 0.1), Inches(4.9), Inches(0.24), tag, size=9, color=tc, bold=True, font_name=FONT_MONO)
        add_text(s2, Inches(7.3), Inches(cy + 0.36), Inches(4.9), Inches(0.48), quote, size=11.5, color=INK_PRIMARY, italic=True, bold=True)
        cy += 1.03

    # Bottom Banner Dampak SLA
    add_rect(s2, Inches(0.65), Inches(5.95), Inches(12.03), Inches(0.8), AMBER_SOFT, AMBER, border_pt=1.2)
    add_text(s2, Inches(0.9), Inches(6.05), Inches(11.5), Inches(0.6),
             "DAMPAK OPERASIONAL: Tidak ada SLA (Service Level Agreement) yang jelas dan aduan mahasiswa tercecer tanpa jejak di DM Instagram / grup WhatsApp.",
             size=12, color=INK_PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(s2, "Yoga", "Kebutuhan Nyata: Triase cerdas berbasis konteks untuk 11 unit UMB")
    set_notes(s2, """[PEMBICARA: YOGA]
Masalah pertama adalah disorientasi birokrasi: UMB punya 11 unit layanan, sehingga mahasiswa sering keliru melapor—misalnya AC mati dikirim ke BAP alih-alih BSP. Masalah kedua adalah bahasa mahasiswa yang jauh dari KBBI: penuh singkatan WA seperti 'krs d lock gbs bkk', slang Jaksel 'jujurly kek oven', hingga sarkasme seperti 'fasilitas sauna gratis'. Akibatnya aduan tercecer di DM dan WA tanpa SLA yang jelas.""")

    # =========================================================================
    # SLIDE 3: MATRIKS PERBANDINGAN SOLUSI
    # =========================================================================
    s3 = create_slide(prs, BG_LIGHT)
    add_header(s3, "01 // Related Works & Keunggulan", "Matriks Perbandingan Solusi yang Ada vs KARMA", 3)

    tbl_shp = s3.shapes.add_table(5, 5, Inches(0.65), Inches(1.55), Inches(12.03), Inches(4.35))
    t = tbl_shp.table
    widths = [2.63, 2.2, 2.35, 2.35, 2.5]
    for i, w in enumerate(widths):
        t.columns[i].width = Inches(w)

    headers = ["Kriteria Evaluasi", "SP4N-LAPOR!\n(Nasional)", "Chatbot Kampus\n(Rule-Based)", "Generic LLM\n(Cloud API)", "KARMA\n(Kelompok 4)"]
    for c_idx, h_txt in enumerate(headers):
        cell = t.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = EMERALD if c_idx == 4 else UMB_BLUE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_txt
        r.font.name = FONT_MAIN
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = TEXT_WHITE

    rows_s3 = [
        ("Resistensi Sarkasme", "Rendah", "✗ Gagal Total", "Sedang", "✓ Tinggi (100%)"),
        ("Privasi (UU PDP)", "Parsial di Server", "✗ Tidak Ada Masking", "✗ Risiko Cloud", "✓ Client-Side Masking"),
        ("Latensi Inferensi", "Berhari-hari (Manual)", "< 10 ms (Kaku)", "~900 ms (Jaringan)", "✓ 2,98 ms (GPU Lokal)"),
        ("Biaya Operasional", "Tinggi (SDM Manual)", "Sedang", "Rp 7.500 / 1k Kueri", "✓ Rp 0,- (On-Premise)"),
    ]

    for r_i, row_vals in enumerate(rows_s3, start=1):
        row_bg = CARD_WHITE if r_i % 2 == 1 else BG_LIGHT
        for c_i, val in enumerate(row_vals):
            cell = t.cell(r_i, c_i)
            cell.fill.solid()
            if c_i == 4:
                cell.fill.fore_color.rgb = EMERALD_SOFT
            else:
                cell.fill.fore_color.rgb = row_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(12)
            r.font.bold = (c_i in (0, 4))
            if c_i == 4:
                r.font.color.rgb = EMERALD
            elif "✗" in val:
                r.font.color.rgb = CORAL
            else:
                r.font.color.rgb = INK_PRIMARY

    add_rect(s3, Inches(0.65), Inches(6.1), Inches(12.03), Inches(0.7), BLUE_SOFT, TECH_BLUE, border_pt=1.2)
    add_text(s3, Inches(0.9), Inches(6.15), Inches(11.5), Inches(0.6),
             "KEUNGGULAN KOMPARATIF: KARMA mengungguli sistem konvensional dan LLM komersial dengan kecepatan 300x lebih tinggi, Rp 0,- biaya API, serta kedaulatan penuh data kampus.",
             size=11.5, color=UMB_BLUE, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(s3, "Yoga", "Solusi spesifik domain kampus jauh lebih efisien daripada Cloud LLM")
    set_notes(s3, """[PEMBICARA: YOGA]
Jika dibandingkan dengan sistem yang ada: SP4N-LAPOR! butuh verifikasi manual berhari-hari, chatbot rule-based langsung gagal pada typo dan sarkasme, sementara Cloud LLM mahal dan lambat (~900 ms). KARMA unggul telak dengan akurasi sarkasme 100%, masking privasi di sisi klien, latensi 2,98 ms, dan biaya operasional nol rupiah.""")

    # =========================================================================
    # SLIDE 4: TRANSFORMASI TEKS MENTAH -> TIKET TERSTRUKTUR
    # =========================================================================
    s4 = create_slide(prs, BG_LIGHT)
    add_header(s4, "02 // Core Project Explanation (What It Does)", "Transformasi Teks Mentah Menjadi Tiket Terstruktur", 4)

    # Kiri: Input Teks Mentah
    add_rect(s4, Inches(0.55), Inches(1.55), Inches(2.55), Inches(4.85), AMBER_SOFT, AMBER, border_pt=1.3)
    add_text(s4, Inches(0.7), Inches(1.7), Inches(2.25), Inches(0.3), "INPUT MENTAH", size=10.5, color=AMBER, bold=True, font_name=FONT_MONO)
    add_text(s4, Inches(0.7), Inches(2.05), Inches(2.25), Inches(2.2),
             '"woi min ac di d202 meruya mati bgt kek oven dah 2 hari dpt sauna gratis, saya Budi NIM 415220100xx"',
             size=11.5, color=INK_PRIMARY, italic=True, bold=True)
    add_rect(s4, Inches(0.7), Inches(4.45), Inches(2.25), Inches(1.7), CARD_WHITE, BORDER_LIGHT)
    add_text(s4, Inches(0.82), Inches(4.55), Inches(2.0), Inches(1.5),
             "Sinyal Noise:\n• Slang Jaksel\n• Sarkasme 'sauna'\n• Bocor PII (Nama & NIM)", size=10, color=INK_MUTED)

    # Tengah: 5 Pilar Pipeline
    pillars = [
        ("1. Client-Side Sanitizer", "Sensor Nama & NIM otomatis di peramban.", AMBER),
        ("2. Multi-Class Routing", "Prediksi 11 unit biro UMB secara presisi.", TECH_BLUE),
        ("3. Core Subject Extractor", "Ekstrak 1 kalimat inti dari teks bertele-tele.", UMB_BLUE),
        ("4. RAG SOP Grounding", "Sematkan aturan & SLA dari 10 SOP UMB.", EMERALD),
        ("5. Human-in-the-Loop", "Draf AI ditinjau Admin Biro sebelum rilis.", INK_PRIMARY),
    ]
    px = 3.28
    for idx, (ptit, psub, pcol) in enumerate(pillars):
        add_rect(s4, Inches(px), Inches(1.55), Inches(1.26), Inches(4.85), CARD_WHITE, pcol, border_pt=1.2)
        add_rect(s4, Inches(px), Inches(1.55), Inches(1.26), Inches(0.1), pcol, rounded=False)
        add_text(s4, Inches(px + 0.08), Inches(1.8), Inches(1.1), Inches(0.85), ptit, size=10.5, color=pcol, bold=True)
        add_text(s4, Inches(px + 0.08), Inches(2.75), Inches(1.1), Inches(3.2), psub, size=10, color=INK_MUTED)
        px += 1.38

    # Kanan: Kartu Tiket Digital Resmi (BERSIH, ZERO TYPO!)
    add_rect(s4, Inches(10.22), Inches(1.55), Inches(2.55), Inches(4.85), CARD_WHITE, EMERALD, border_pt=1.8)
    add_rect(s4, Inches(10.22), Inches(1.55), Inches(2.55), Inches(0.5), EMERALD, rounded=False)
    add_text(s4, Inches(10.32), Inches(1.62), Inches(2.35), Inches(0.35), "TIKET DIGITAL RESMI", size=11, color=TEXT_WHITE, bold=True, align=PP_ALIGN.CENTER)

    receipt_rows = [
        ("ID Tiket", "#BSP-2026-94812"),
        ("Status", "✓ Disetujui Admin"),
        ("Unit Biro", "BSP (Sarpras)"),
        ("Subjek Inti", "AC ruang D-202 Meruya mati 2 hari"),
        ("SLA Rujukan", "Maks. 1 x 24 Jam (SOP-BSP-04)"),
        ("Privasi", "[NAMA] & [NIM] Disamarkan"),
    ]
    ry = 2.2
    for lbl, val in receipt_rows:
        add_text(s4, Inches(10.36), Inches(ry), Inches(2.25), Inches(0.2), lbl.upper(), size=8, color=INK_MUTED, bold=True, font_name=FONT_MONO)
        val_col = EMERALD if "✓" in val or "BSP" in val else INK_PRIMARY
        add_text(s4, Inches(10.36), Inches(ry + 0.18), Inches(2.25), Inches(0.42), val, size=10, color=val_col, bold=True)
        ry += 0.68

    add_footer(s4, "Yoga", "Dari curhat tak terstruktur menjadi tiket tindakan ber-SLA resmi")
    set_notes(s4, """[PEMBICARA: YOGA]
Inilah yang dilakukan KARMA secara fungsional: input mentah penuh slang, sarkasme, dan data pribadi mahasiswa melewati lima tahap terstruktur—mulai dari sensor PII di browser, routing 11 biro, ekstraksi inti masalah, penyematan pasal SOP resmi, hingga persetujuan Admin—menghasilkan tiket digital resmi bernomor unik lengkap dengan estimasi SLA 1x24 jam.""")

    # =========================================================================
    # SLIDE 5: ARSITEKTUR HIBRIDA 3-TIER (FLOWCHART)
    # =========================================================================
    s5 = create_slide(prs, BG_LIGHT)
    add_header(s5, "02 // Flowchart & Arsitektur Sistem (How It Works)", "Arsitektur Hibrida 3-Tier (End-to-End Engine)", 5)

    # Tier 1
    add_rect(s5, Inches(0.65), Inches(1.55), Inches(7.2), Inches(1.35), CARD_WHITE, TECH_BLUE, border_pt=1.5)
    add_rect(s5, Inches(0.65), Inches(1.55), Inches(0.14), Inches(1.35), TECH_BLUE, rounded=False)
    add_text(s5, Inches(0.95), Inches(1.68), Inches(6.7), Inches(0.32), "TIER 1: Triase Instan — IndoBERT Fine-Tuned (GPU Lokal < 3 ms)", size=14, color=TECH_BLUE, bold=True)
    add_text(s5, Inches(0.95), Inches(2.05), Inches(6.7), Inches(0.7),
             "Menerima teks tersamar dari Client Sanitizer, memprediksi probabilitas 11 biro UMB, dan mendeteksi sinyal bahaya atau kasus sensitif.", size=11, color=INK_MUTED)

    # Panah Turun ke Decision Gate
    add_text(s5, Inches(3.8), Inches(2.9), Inches(0.8), Inches(0.35), "↓", size=18, color=INK_MUTED, bold=True, align=PP_ALIGN.CENTER)

    # Decision Gate
    add_rect(s5, Inches(1.75), Inches(3.25), Inches(5.0), Inches(0.8), AMBER_SOFT, AMBER, border_pt=1.5)
    add_text(s5, Inches(1.85), Inches(3.32), Inches(4.8), Inches(0.65),
             "Apakah Kasus Sensitif? (Ancaman Fisik / Satgas PPKS)", size=12, color=INK_PRIMARY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Cabang YA (Kanan -> Kotak Merah PPKS)
    add_text(s5, Inches(6.8), Inches(3.45), Inches(1.1), Inches(0.35), "── YA ──►", size=11, color=CORAL, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
    add_rect(s5, Inches(7.95), Inches(2.5), Inches(4.7), Inches(2.3), CORAL_SOFT, CORAL, border_pt=2.0)
    add_text(s5, Inches(8.15), Inches(2.68), Inches(4.3), Inches(0.35), "ESKALASI DARURAT MANUSIA (PPKS)", size=13, color=CORAL, bold=True)
    add_text(s5, Inches(8.15), Inches(3.12), Inches(4.3), Inches(1.5),
             "• AI Auto-Reply TERKUNCI MUTLAK\n• Tiket dienkripsi privat\n• Langsung dialihkan ke konselor / psikolog Satgas PPKS UMB", size=11.5, color=INK_PRIMARY, bold=True)

    # Cabang TIDAK (Turun ke Tier 2)
    add_text(s5, Inches(3.3), Inches(4.08), Inches(1.8), Inches(0.35), "↓  TIDAK (Operasional)", size=10.5, color=EMERALD, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)

    # Tier 2 & Tier 3
    add_rect(s5, Inches(0.65), Inches(4.48), Inches(5.85), Inches(2.15), CARD_WHITE, EMERALD, border_pt=1.5)
    add_rect(s5, Inches(0.65), Inches(4.48), Inches(0.14), Inches(2.15), EMERALD, rounded=False)
    add_text(s5, Inches(0.95), Inches(4.62), Inches(5.35), Inches(0.32), "TIER 2: Regulasi Kampus (Vector RAG < 15 ms)", size=13.5, color=EMERALD, bold=True)
    add_text(s5, Inches(0.95), Inches(5.05), Inches(5.35), Inches(1.4),
             "Mesin Semantic Vector Retriever mencocokkan inti masalah dengan 10 Dokumen SOP Resmi UMB (pencarian kosinus 128-dim L2) untuk menarik pasal & batas hari SLA.", size=11, color=INK_MUTED)

    add_rect(s5, Inches(6.83), Inches(5.0), Inches(5.85), Inches(1.63), CARD_WHITE, UMB_BLUE, border_pt=1.5)
    add_rect(s5, Inches(6.83), Inches(5.0), Inches(0.14), Inches(1.63), UMB_BLUE, rounded=False)
    add_text(s5, Inches(7.13), Inches(5.12), Inches(5.35), Inches(0.32), "TIER 3: Formulasi & Persetujuan Admin", size=13.5, color=UMB_BLUE, bold=True)
    add_text(s5, Inches(7.13), Inches(5.5), Inches(5.35), Inches(1.0),
             "LLM merangkai draf balasan santun berdasar pasal SOP, lalu masuk antrean Admin UI (Human-in-the-Loop) sebelum terbit ke mahasiswa.", size=11, color=INK_MUTED)

    add_footer(s5, "Yoga → Transisi ke Haikal", "Arsitektur berlapis: Cepat untuk hal rutin, sangat aman untuk hal sensitif")
    set_notes(s5, """[PEMBICARA: YOGA & TRANSISI KE HAIKAL]
Alur kerja engine kami bekerja dalam 3 lapis. Di Tier 1, IndoBERT lokal mengklasifikasikan biro sekaligus menyaring apakah laporan bersifat darurat seperti kekerasan seksual PPKS. Jika ya, bot AI langsung dikunci dan dialihkan ke konselor manusia. Jika keluhan operasional biasa, Tier 2 RAG mengambil pasal SOP resmi dalam < 15 ms, lalu Tier 3 merumuskan draf respons untuk disetujui admin. Selanjutnya, Haikal akan memaparkan fondasi dataset 44.550 baris kami.""")

    # =========================================================================
    # SLIDE 6: THE KARMA CORPUS 44.550 & OPEN SCIENCE
    # =========================================================================
    s6 = create_slide(prs, BG_LIGHT)
    add_header(s6, "03 // Data Preparation", "The KARMA Corpus: 44.550 Baris & Kontribusi Open Science", 6)

    # Kiri Atas: Hero Angka 44.550 (ZERO "44.550 k" typo!)
    add_rect(s6, Inches(0.65), Inches(1.5), Inches(6.3), Inches(1.75), CARD_WHITE, UMB_BLUE, border_pt=1.5)
    add_text(s6, Inches(0.9), Inches(1.62), Inches(3.2), Inches(0.8), "44.550", size=44, color=UMB_BLUE, bold=True, font_name=FONT_MONO)
    add_text(s6, Inches(0.9), Inches(2.42), Inches(5.8), Inches(0.65),
             "Total Baris Teranotasi Seimbang (Balanced Class Distribution):\nTepat 4.050 baris/biro × 11 Unit Resmi Kampus UMB + Kamus Leksikon Lukman (200+ Slang)",
             size=10.5, color=INK_MUTED, bold=True)

    # Kiri Bawah: 3 Platform Sains Terbuka (Hugging Face, GitHub, Kaggle)
    add_text(s6, Inches(0.65), Inches(3.42), Inches(6.3), Inches(0.3), "RILIS SAINS TERBUKA DI 3 PLATFORM DATA GLOBAL:", size=10.5, color=INK_PRIMARY, bold=True, font_name=FONT_MONO)

    plats = [
        ("Hugging Face Datasets", "YogaSWD/indonesian-campus-complaints", "Format Parquet/Arrow siap latih Transformer.", AMBER),
        ("GitHub Open Repository", "YogUNI/indonesian-campus-complaints", "Kamus slang, leksikon sensitif, & skrip sanitasi.", INK_PRIMARY),
        ("Kaggle Benchmark Dataset", "yogagustirachmadi/indonesian-campus-complaints", "Benchmark teks keluhan kampus multi-kelas Indonesia.", TECH_BLUE),
    ]
    py = 3.78
    for pname, prepo, pdesc, pcol in plats:
        add_rect(s6, Inches(0.65), Inches(py), Inches(6.3), Inches(0.88), CARD_WHITE, BORDER_LIGHT)
        add_rect(s6, Inches(0.65), Inches(py), Inches(0.1), Inches(0.88), pcol, rounded=False)
        add_text(s6, Inches(0.9), Inches(py + 0.08), Inches(5.8), Inches(0.25), pname, size=11, color=pcol, bold=True)
        add_text(s6, Inches(0.9), Inches(py + 0.34), Inches(5.8), Inches(0.24), prepo, size=10, color=INK_PRIMARY, bold=True, font_name=FONT_MONO)
        add_text(s6, Inches(0.9), Inches(py + 0.58), Inches(5.8), Inches(0.22), pdesc, size=9.5, color=INK_MUTED)
        py += 0.98

    # Kanan: Chart Split 70-15-15 (Real Matplotlib Chart)
    add_rect(s6, Inches(7.2), Inches(1.5), Inches(5.48), Inches(5.15), CARD_WHITE, BORDER_LIGHT)
    add_text(s6, Inches(7.45), Inches(1.68), Inches(5.0), Inches(0.35), "Partisi Stratified Split & Segel Keamanan", size=14, color=INK_PRIMARY, bold=True)
    if os.path.exists(chart_split):
        s6.shapes.add_picture(chart_split, Inches(7.35), Inches(2.05), width=Inches(5.15))

    add_rect(s6, Inches(7.45), Inches(5.78), Inches(4.98), Inches(0.7), EMERALD_SOFT, EMERALD, border_pt=1.0)
    add_text(s6, Inches(7.6), Inches(5.84), Inches(4.68), Inches(0.58),
             "Segel Kriptografi SHA-256 (Zero Data Leakage):\n15% Test Set (6.683 baris) dikunci mutlak & tersanitasi Zero PII.",
             size=10, color=EMERALD, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(s6, "Haikal", "Korpus 44.550 data bebas bias & terpublikasi terbuka untuk peneliti NLP")
    set_notes(s6, """[PEMBICARA: HAIKAL]
Kami membangun The KARMA Corpus sebanyak 44.550 baris dengan distribusi seimbang sempurna: tepat 4.050 data untuk setiap dari 11 unit biro. Kami bagi dataset secara stratified 70% latih, 15% validasi, dan 15% uji yang kami segel menggunakan checksum SHA-256 agar tidak pernah bocor saat training. Selain itu, setelah melewati gerbang sanitasi Zero PII, dataset ini resmi kami rilis terbuka di Hugging Face, GitHub, dan Kaggle.""")

    # =========================================================================
    # SLIDE 7: PRA-PEMROSESAN TEKS & NORMALISASI LINGUISTIK
    # =========================================================================
    s7 = create_slide(prs, BG_LIGHT)
    add_header(s7, "03 // EDA & Preprocessing Pipeline", "Pra-Pemrosesan Teks: Mengapa Menolak Stemming Sastrawi?", 7)

    # Kiri: Tradisional Sastrawi (Merah)
    add_rect(s7, Inches(0.65), Inches(1.5), Inches(5.85), Inches(3.55), CORAL_SOFT, CORAL, border_pt=1.5)
    add_text(s7, Inches(0.95), Inches(1.7), Inches(5.25), Inches(0.35), "✗ Tradisional Stemming Sastrawi (Ditolak)", size=15, color=CORAL, bold=True)
    add_text(s7, Inches(0.95), Inches(2.1), Inches(5.25), Inches(0.55),
             "Algoritma stemming berbasis KBBI menghancurkan (over-stemming) kata slang & singkatan percakapan mahasiswa:", size=11, color=INK_PRIMARY)

    add_rect(s7, Inches(0.95), Inches(2.8), Inches(5.25), Inches(1.95), CARD_WHITE, CORAL, border_pt=0.8)
    add_text(s7, Inches(1.15), Inches(2.95), Inches(4.85), Inches(0.5),
             '• "ngelag"   ──(dipotong paksa)──►   "ngel.."  (Rusak)', size=12, color=CORAL, bold=True, font_name=FONT_MONO)
    add_text(s7, Inches(1.15), Inches(3.45), Inches(4.85), Inches(0.5),
             '• "krsan"    ──(dipotong paksa)──►   "krs.."   (Hilang konteks)', size=12, color=CORAL, bold=True, font_name=FONT_MONO)
    add_text(s7, Inches(1.15), Inches(4.0), Inches(4.85), Inches(0.6),
             "Menghapus stopword negasi ('tidak', 'belum') juga membalikkan makna keluhan.", size=10.5, color=INK_MUTED)

    # Kanan: KARMA Subword WordPiece (Hijau)
    add_rect(s7, Inches(6.83), Inches(1.5), Inches(5.85), Inches(3.55), EMERALD_SOFT, EMERALD, border_pt=1.5)
    add_text(s7, Inches(7.13), Inches(1.7), Inches(5.25), Inches(0.35), "✓ Pendekatan Kami: Subword WordPiece", size=15, color=EMERALD, bold=True)
    add_text(s7, Inches(7.13), Inches(2.1), Inches(5.25), Inches(0.55),
             "Tokenizer WordPiece IndoBERT (kosakata 30.521 token) memecah morfem tanpa merusak representasi semantik:", size=11, color=INK_PRIMARY)

    add_rect(s7, Inches(7.13), Inches(2.8), Inches(5.25), Inches(1.95), CARD_WHITE, EMERALD, border_pt=0.8)
    add_text(s7, Inches(7.33), Inches(2.95), Inches(4.85), Inches(0.5),
             '• "ngelag"   ──►   ["ng", "##elag"]  (Makna terjaga)', size=12, color=EMERALD, bold=True, font_name=FONT_MONO)
    add_text(s7, Inches(7.33), Inches(3.45), Inches(4.85), Inches(0.5),
             '• "krsan"    ──►   ["krs", "##an"]   (Entitas KRS utuh)', size=12, color=EMERALD, bold=True, font_name=FONT_MONO)
    add_text(s7, Inches(7.33), Inches(4.0), Inches(4.85), Inches(0.6),
             "Hasil EDA: Panjang rata-rata 32 token; batas 128 token mencakup 98,7% korpus.", size=10.5, color=INK_MUTED, bold=True)

    # Bawah: 4 Langkah Alur Preprocessing
    prep_steps = [
        ("1. Teks Mentah", "Pembersihan noise & karakter non-UTF8"),
        ("2. PII Masking", "Nama → [NAMA], NIM → [NIM]"),
        ("3. Context Lowercasing", "Tanda baca seru/tanya tetap dijaga"),
        ("4. WordPiece 128 Token", "Mencakup 98,7% panjang keluhan EDA"),
    ]
    sx = 0.65
    for st, sd in prep_steps:
        add_rect(s7, Inches(sx), Inches(5.32), Inches(2.82), Inches(1.35), CARD_WHITE, BORDER_LIGHT)
        add_text(s7, Inches(sx + 0.15), Inches(5.45), Inches(2.52), Inches(0.32), st, size=11.5, color=UMB_BLUE, bold=True)
        add_text(s7, Inches(sx + 0.15), Inches(5.82), Inches(2.52), Inches(0.75), sd, size=10.5, color=INK_MUTED)
        sx += 3.07

    add_footer(s7, "Haikal", "Keputusan metodologis berbasis Transformer menjaga keutuhan bahasa gaul")
    set_notes(s7, """[PEMBICARA: HAIKAL]
Dari hasil Exploratory Data Analysis, 98,7% teks mahasiswa berada di bawah 128 token. Dalam tahap preprocessing, kami secara sadar menolak stemming tradisional Sastrawi karena akan memotong dan merusak kata slang mahasiswa seperti 'ngelag' atau 'krsan'. Sebagai gantinya, kami memakai WordPiece Subword Tokenization dari IndoBERT yang memecah kata menjadi unit morfem bermakna sehingga konteksnya tetap utuh 100%.""")

    # =========================================================================
    # SLIDE 8: PELATIHAN MODEL MANDIRI (RTX 4060)
    # =========================================================================
    s8 = create_slide(prs, BG_LIGHT)
    add_header(s8, "04 // Model Development", "Pelatihan Model Mandiri di GPU Lokal (Zero Colab)", 8)

    # Kiri: Hardware & Konfigurasi
    add_rect(s8, Inches(0.65), Inches(1.5), Inches(5.35), Inches(3.7), CARD_WHITE, BORDER_LIGHT)
    add_rect(s8, Inches(0.65), Inches(1.5), Inches(5.35), Inches(0.08), TECH_BLUE, rounded=False)
    add_text(s8, Inches(0.95), Inches(1.72), Inches(4.75), Inches(0.35), "Lingkungan Komputasi Mandiri", size=15.5, color=UMB_BLUE, bold=True)

    specs = [
        ("GPU Lokal", "NVIDIA GeForce RTX 4060 Laptop (8GB GDDR6, CUDA 12.8)"),
        ("Base Model", "indobenchmark/indobert-base-p1 (124M Parameter)"),
        ("Optimizer", "AdamW (lr: 2e-5, Weight Decay: 0.01, Warmup 389 steps)"),
        ("Keunggulan", "100% tanpa Google Colab — bebas batas timeout & aman"),
    ]
    sy = 2.2
    for sk, sv in specs:
        add_text(s8, Inches(0.95), Inches(sy), Inches(1.35), Inches(0.45), sk, size=10.5, color=TECH_BLUE, bold=True)
        add_text(s8, Inches(2.3), Inches(sy), Inches(3.45), Inches(0.55), sv, size=10.5, color=INK_PRIMARY)
        sy += 0.68

    # 4 Mini Cards di Bawah Kiri
    mini_stats = [
        ("4", "Epochs", UMB_BLUE),
        ("FP16", "Mixed Precision", TECH_BLUE),
        ("~1,5 GB", "VRAM Footprint", AMBER),
        ("21,4 m", "Total Waktu", EMERALD),
    ]
    mx = 0.65
    for mv, ml, mc in mini_stats:
        add_rect(s8, Inches(mx), Inches(5.38), Inches(1.24), Inches(1.25), CARD_WHITE, mc, border_pt=1.2)
        add_text(s8, Inches(mx + 0.05), Inches(5.52), Inches(1.14), Inches(0.45), mv, size=16, color=mc, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO)
        add_text(s8, Inches(mx + 0.05), Inches(6.02), Inches(1.14), Inches(0.45), ml, size=9, color=INK_MUTED, bold=True, align=PP_ALIGN.CENTER)
        mx += 1.37

    # Kanan: Real Matplotlib Loss Curve
    add_rect(s8, Inches(6.25), Inches(1.5), Inches(6.43), Inches(5.13), CARD_WHITE, BORDER_LIGHT)
    if os.path.exists(chart_loss):
        s8.shapes.add_picture(chart_loss, Inches(6.4), Inches(1.65), width=Inches(6.13))
    add_rect(s8, Inches(6.5), Inches(5.82), Inches(5.93), Inches(0.65), EMERALD_SOFT, EMERALD, border_pt=1.0)
    add_text(s8, Inches(6.65), Inches(5.88), Inches(5.63), Inches(0.52),
             "✓ Terverifikasi Anti-Overfitting: Validation Loss turun harmonis dari 0.0033 → 0.0003 mengikuti Training Loss (tidak pernah naik divergen).",
             size=10, color=EMERALD, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(s8, "Haikal", "Pelatihan 31.185 data tuntas dalam 21,4 menit (97,23 sampel/detik)")
    set_notes(s8, """[PEMBICARA: HAIKAL]
Seluruh fine-tuning IndoBERT 124 juta parameter kami kerjakan 100% secara mandiri di GPU laptop RTX 4060 8GB menggunakan CUDA 12.8 dan FP16 mixed precision—tanpa Google Colab. Pemakaian VRAM hanya ~1,5 GB dan tuntas dalam 21,4 menit. Grafik kurva konvergensi di kanan membuktikan Training Loss dan Validation Loss sama-sama turun mulus hingga 0,0003 tanpa indikasi overfitting sedikit pun.""")

    # =========================================================================
    # SLIDE 9: 3-WAY SCIENTIFIC BENCHMARK
    # =========================================================================
    s9 = create_slide(prs, BG_LIGHT)
    add_header(s9, "04 // 3-Way Scientific Benchmark", "Head-to-Head 3 Paradigma (6.682 Data Validasi)", 9)

    # 3 Podium Cards di Atas
    podium = [
        ("MODEL A: KLASIK ML", "TF-IDF + LinearSVC", "Akurasi: 99,99%\nLatensi: 0,06 ms  |  Rp 0,-", CARD_WHITE, TECH_BLUE, False),
        ("WINNER 🏆  MODEL B: KARMA", "IndoBERT Base 124M (RTX 4060)", "Akurasi: 100,00%  |  F1: 100,00%\nLatensi: 2,98 ms  |  Rp 0,-", EMERALD_SOFT, EMERALD, True),
        ("MODEL C: CLOUD LLM", "Gemini In-Context Learning", "Akurasi: 61,63%  |  F1: 60,85%\nLatensi: ~900 ms  |  Rp 7.500/1k", CARD_WHITE, INK_LIGHT, False),
    ]
    px = 0.65
    for tit, sub, met, bgc, bcol, is_win in podium:
        add_rect(s9, Inches(px), Inches(1.48), Inches(3.85), Inches(1.65), bgc, bcol, border_pt=(2.2 if is_win else 1.2))
        add_text(s9, Inches(px + 0.18), Inches(1.6), Inches(3.5), Inches(0.28), tit, size=10, color=(EMERALD if is_win else TECH_BLUE), bold=True, font_name=FONT_MONO)
        add_text(s9, Inches(px + 0.18), Inches(1.9), Inches(3.5), Inches(0.35), sub, size=13.5, color=INK_PRIMARY, bold=True)
        add_text(s9, Inches(px + 0.18), Inches(2.3), Inches(3.5), Inches(0.7), met, size=11, color=(EMERALD if is_win else INK_MUTED), bold=is_win, font_name=FONT_MONO)
        px += 4.09

    # Bawah Kiri: Chart Benchmark
    add_rect(s9, Inches(0.65), Inches(3.32), Inches(6.9), Inches(3.45), CARD_WHITE, BORDER_LIGHT)
    if os.path.exists(chart_bench):
        s9.shapes.add_picture(chart_bench, Inches(0.8), Inches(3.4), width=Inches(6.55))

    # Bawah Kanan: Insight Card
    add_rect(s9, Inches(7.78), Inches(3.32), Inches(4.9), Inches(3.45), CARD_WHITE, UMB_BLUE, border_pt=1.2)
    add_text(s9, Inches(8.05), Inches(3.5), Inches(4.35), Inches(0.35), "Mengapa IndoBERT Unggul Mutlak?", size=14, color=UMB_BLUE, bold=True)
    add_text(s9, Inches(8.05), Inches(3.95), Inches(4.35), Inches(2.6),
             "• +39,15% Macro-F1 lebih tinggi dibanding Cloud LLM generic (100% vs 60,85%).\n\n"
             "• 300x lebih cepat (2,98 ms vs ~900 ms jaringan cloud).\n\n"
             "• Biaya operasional Rp 0,- dan 100% data tetap berdaulat di server kampus.",
             size=11.5, color=INK_PRIMARY)

    add_footer(s9, "Haikal → Transisi ke Lukman", "Fine-tuning domain lokal mengalahkan model raksasa general-purpose")
    set_notes(s9, """[PEMBICARA: HAIKAL & TRANSISI KE LUKMAN]
Pada uji validasi resmi 6.682 baris, IndoBERT lokal KARMA meraih skor sempurna 100,00% dengan latensi 2,98 ms dan biaya nol rupiah, mengalahkan Gemini In-Context yang hanya mencapai 60,85% F1 dengan biaya API dan latensi ~900 ms. Mengapa LLM sebesar itu bisa tertinggal jauh? Lukman akan membedahnya di slide berikutnya.""")

    # =========================================================================
    # SLIDE 10: KETAHANAN LINGUISTIK & ATENSI SARKASME
    # =========================================================================
    s10 = create_slide(prs, BG_LIGHT)
    add_header(s10, "04 // Linguistic Robustness & Error Analysis", "Analisis Ketahanan 6 Ragam Bahasa & Peta Atensi Sarkasme", 10)

    # Kiri Atas: Visual Attention Sarkasme (Crisp Token Boxes)
    add_rect(s10, Inches(0.65), Inches(1.5), Inches(5.85), Inches(2.75), CARD_WHITE, EMERALD, border_pt=1.5)
    add_text(s10, Inches(0.9), Inches(1.65), Inches(5.35), Inches(0.3), "ATTENTION VISUALIZATION: DETEKSI SARKASME (100%)", size=10.5, color=EMERALD, bold=True, font_name=FONT_MONO)

    # Token strips
    add_rect(s10, Inches(0.9), Inches(2.05), Inches(5.35), Inches(0.72), BG_LIGHT, BORDER_LIGHT)
    add_text(s10, Inches(1.02), Inches(2.13), Inches(5.1), Inches(0.55),
             '"Terima kasih kampus atas fasilitas  [ SAUNA ]  gratis di  [ RUANG D-202 ]"', size=11, color=INK_PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s10, Inches(0.9), Inches(2.88), Inches(5.35), Inches(1.25),
             "• Model sentimen klasik tertipu kata positif ('terima kasih', 'gratis').\n"
             "• Multi-Head Self-Attention IndoBERT memusatkan bobot pada relasi fisik [SAUNA] + [RUANG D-202] ──► Disposisi 100% tepat ke BSP (Sarpras).",
             size=10.5, color=INK_MUTED)

    # Kiri Bawah: Kegagalan LLM pada Bahasa Formal
    add_rect(s10, Inches(0.65), Inches(4.42), Inches(5.85), Inches(2.35), CORAL_SOFT, CORAL, border_pt=1.3)
    add_text(s10, Inches(0.9), Inches(4.58), Inches(5.35), Inches(0.32), "Error Analysis: Kegagalan Cloud LLM di Gaya Santun (F1: 55,66%)", size=12, color=CORAL, bold=True)
    add_text(s10, Inches(0.9), Inches(4.98), Inches(5.35), Inches(1.65),
             '• Teks formal diawali basa-basi: "Dengan hormat, perkenankan saya mahasiswa Fakultas..."\n'
             '• LLM generic mengira ini permohonan surat resmi dan salah melempar 427 tiket ke loket surat ULT.',
             size=11, color=INK_PRIMARY)

    # Kanan: Chart 6 Ragam Bahasa (Real Matplotlib Chart)
    add_rect(s10, Inches(6.75), Inches(1.5), Inches(5.93), Inches(5.27), CARD_WHITE, BORDER_LIGHT)
    if os.path.exists(chart_robust):
        s10.shapes.add_picture(chart_robust, Inches(6.9), Inches(1.85), width=Inches(5.63))

    add_footer(s10, "Lukman", "Self-Attention memahami maksud tersembunyi di balik ironi & sindiran")
    set_notes(s10, """[PEMBICARA: LUKMAN]
Kami menguji ketiga model pada 6 ragam bahasa ekstrem. Pada 1.134 data sarkasme seperti 'fasilitas sauna gratis di ruang D-202', pendekatan kata kunci tertipu kata 'terima kasih', tetapi Self-Attention IndoBERT mengaitkan 'sauna' dengan 'ruang kelas' dan menembak tepat ke Biro Sarpras BSP. Sebaliknya, Gemini LLM terkecoh oleh salam pembuka surat 'Dengan hormat...' sehingga salah membuang 427 tiket ke loket surat ULT.""")

    # =========================================================================
    # SLIDE 11: ARSITEKTUR FULL-STACK SIAP PRODUKSI
    # =========================================================================
    s11 = create_slide(prs, BG_LIGHT)
    add_header(s11, "05 // Application Development", "Arsitektur Full-Stack Siap Produksi", 11)

    stack_cards = [
        ("1. Frontend (Mobile-First)", "React 18 + Vite 5 + Tailwind CSS",
         "• Antarmuka responsif & Mobile Bottom Dock ergonomis\n• Live Privacy Masking Preview di sisi klien\n• 31/31 Vitest & Testing Library Passed", TECH_BLUE),
        ("2. Backend & Database", "FastAPI Async + PostgreSQL 16",
         "• Validasi skema Pydantic v2 & SQLAlchemy 2.0\n• Database PostgreSQL terisolasi dalam Docker + Alembic\n• 14/14 Pytest Integration Tests Passed", UMB_BLUE),
        ("3. NLP Inference Core", "Native PyTorch Runtime (< 25 ms)",
         "• Model IndoBERT tertanam langsung di backend\n• Latensi End-to-End < 25 ms per permintaan\n• Zero ketergantungan API berbayar eksternal", EMERALD),
    ]
    sx = 0.65
    for stit, ssub, sbul, scol in stack_cards:
        add_rect(s11, Inches(sx), Inches(1.55), Inches(3.85), Inches(3.55), CARD_WHITE, scol, border_pt=1.5)
        add_rect(s11, Inches(sx), Inches(1.55), Inches(3.85), Inches(0.1), scol, rounded=False)
        add_text(s11, Inches(sx + 0.2), Inches(1.8), Inches(3.45), Inches(0.35), stit, size=14, color=scol, bold=True)
        add_text(s11, Inches(sx + 0.2), Inches(2.18), Inches(3.45), Inches(0.35), ssub, size=11.5, color=INK_PRIMARY, bold=True, font_name=FONT_MONO)
        add_text(s11, Inches(sx + 0.2), Inches(2.65), Inches(3.45), Inches(2.2), sbul, size=11, color=INK_MUTED)
        sx += 4.09

    # Bottom Compliance Banner
    add_rect(s11, Inches(0.65), Inches(5.32), Inches(12.03), Inches(1.4), EMERALD_SOFT, EMERALD, border_pt=1.5)
    add_text(s11, Inches(0.95), Inches(5.45), Inches(11.4), Inches(0.35),
             "STANDAR KEAMANAN & KUALITAS INDUSTRI: 100% UU PDP NO. 27/2022 COMPLIANT", size=12.5, color=EMERALD, bold=True, font_name=FONT_MONO)
    add_text(s11, Inches(0.95), Inches(5.85), Inches(11.4), Inches(0.75),
             "✓ 45 / 45 Automated Tests Passed (Frontend & Backend)   •   ✓ Decoupled REST API siap integrasi WhatsApp / Mobile App Kampus\n"
             "✓ Kedaulatan Data Penuh: Tidak ada teks keluhan mentah atau PII yang dikirim keluar infrastruktur kampus.",
             size=11, color=INK_PRIMARY, bold=True)

    add_footer(s11, "Yoga", "Bukan sekadar notebook eksperimen, melainkan produk web produksi penuh")
    set_notes(s11, """[PEMBICARA: YOGA]
Model kami tidak berhenti di Jupyter Notebook. Kami membungkusnya ke dalam aplikasi produksi penuh: Frontend React 18 yang mobile-first, backend FastAPI asynchronous dengan PostgreSQL 16 di Docker, serta runtime PyTorch tertanam yang mengeksekusi end-to-end di bawah 25 milidetik. Seluruh 45 test otomatis (31 frontend, 14 backend) lulus 100%.""")

    # =========================================================================
    # SLIDE 12: SHOWCASE APLIKASI KARMA (REAL SCREENSHOT!)
    # =========================================================================
    s12 = create_slide(prs, BG_LIGHT)
    add_header(s12, "05 // Live Prototype Walkthrough", "Showcase Aplikasi Nyata KARMA (Siap Demo)", 12)

    # Kiri: Screenshot Asli Aplikasi KARMA
    add_rect(s12, Inches(0.65), Inches(1.5), Inches(7.35), Inches(4.5), CARD_WHITE, UMB_BLUE, border_pt=1.5)
    if os.path.exists(landing_ss):
        s12.shapes.add_picture(landing_ss, Inches(0.78), Inches(1.62), width=Inches(7.09))
    add_text(s12, Inches(0.8), Inches(5.45), Inches(7.05), Inches(0.42),
             "Tampilan Asli Aplikasi Web KARMA UMB — Lengkap dengan KARMA AI Assistant & Lembar Disposisi Interaktif",
             size=10, color=INK_MUTED, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Kanan: 4 Kartu Fitur Alur Pengguna
    flows = [
        ("1. /kirim — Submission Portal", "Input keluhan santai + Live PII Masking Preview langsung di browser.", AMBER),
        ("2. /sukses — Digital Receipt", "Tiket resmi berstempel + QR Code & Kode Unik (#B4N8K19L).", EMERALD),
        ("3. /status — Live Tracking", "Pelacakan progres disposisi publik secara transparan tanpa ribet login.", TECH_BLUE),
        ("4. /admin — Mission Control", "Dasbor staf biro: prioritas urgensi, pasal SOP, & 1-klik approval.", UMB_BLUE),
    ]
    fy = 1.5
    for ft, fd, fc in flows:
        add_rect(s12, Inches(8.22), Inches(fy), Inches(4.46), Inches(1.18), CARD_WHITE, BORDER_LIGHT)
        add_rect(s12, Inches(8.22), Inches(fy), Inches(0.1), Inches(1.18), fc, rounded=False)
        add_text(s12, Inches(8.46), Inches(fy + 0.1), Inches(4.05), Inches(0.3), ft, size=11.5, color=fc, bold=True)
        add_text(s12, Inches(8.46), Inches(fy + 0.42), Inches(4.05), Inches(0.65), fd, size=10, color=INK_MUTED)
        fy += 1.32

    # Banner Demo Live
    add_rect(s12, Inches(0.65), Inches(6.15), Inches(7.35), Inches(0.62), BLUE_SOFT, TECH_BLUE, border_pt=1.2)
    add_text(s12, Inches(0.85), Inches(6.2), Inches(6.95), Inches(0.5),
             "▶ SIAP LIVE DEMO: Kami siap mendemonstrasikan aplikasi langsung di browser jika diminta Dosen.",
             size=10.5, color=UMB_BLUE, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(s12, "Yoga", "Antarmuka mahasiswa bersih berpadu dasbor kendali staf kampus")
    set_notes(s12, """[PEMBICARA: YOGA]
Ini adalah tangkapan layar asli aplikasi KARMA kami. Mahasiswa masuk lewat /kirim dengan sensor privasi real-time, lalu mendapat tanda terima digital QR Code di /sukses, dapat melacak status di /status, sementara petugas biro mengelola antrean prioritas dan rujukan SOP di dasbor /admin. Jika Bapak/Ibu Dosen berkenan, kami siap mendemonstrasikannya secara live.""")

    # =========================================================================
    # SLIDE 13: ETIKA AI, KEPATUHAN PRIVASI & RAG GUARDRAILS
    # =========================================================================
    s13 = create_slide(prs, BG_LIGHT)
    add_header(s13, "05 // AI Ethics, Privacy & Guardrails", "Etika AI, Kepatuhan Privasi & RAG Guardrails", 13)

    # 3 Pilar Etika
    # Kiri: Zero PII
    add_rect(s13, Inches(0.65), Inches(1.55), Inches(3.75), Inches(4.95), CARD_WHITE, TECH_BLUE, border_pt=1.5)
    add_rect(s13, Inches(0.65), Inches(1.55), Inches(3.75), Inches(0.1), TECH_BLUE, rounded=False)
    add_text(s13, Inches(0.9), Inches(1.82), Inches(3.25), Inches(0.35), "1. Sanitasi Klien (Zero PII)", size=14.5, color=TECH_BLUE, bold=True)
    add_text(s13, Inches(0.9), Inches(2.25), Inches(3.25), Inches(1.2),
             "Regex real-time di peramban memblokir transmisi data pribadi sebelum menyentuh jaringan.", size=11, color=INK_MUTED)
    add_rect(s13, Inches(0.9), Inches(3.55), Inches(3.25), Inches(1.5), BLUE_SOFT, TECH_BLUE, border_pt=0.8)
    add_text(s13, Inches(1.05), Inches(3.68), Inches(2.95), Inches(1.25),
             '"Budi (0812-xxxx)"\n        ▼\n"[NAMA] ([KONTAK])"', size=11.5, color=UMB_BLUE, bold=True, align=PP_ALIGN.CENTER, font_name=FONT_MONO, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s13, Inches(0.9), Inches(5.3), Inches(3.25), Inches(0.9),
             "Patuh penuh UU PDP No. 27/2022.", size=10.5, color=INK_PRIMARY, bold=True)

    # Tengah: The Golden Rule Satgas PPKS (Highlighted Red Alert Card)
    add_rect(s13, Inches(4.65), Inches(1.55), Inches(4.03), Inches(4.95), CORAL_SOFT, CORAL, border_pt=2.2)
    add_rect(s13, Inches(4.65), Inches(1.55), Inches(4.03), Inches(0.52), CORAL, rounded=False)
    add_text(s13, Inches(4.8), Inches(1.62), Inches(3.73), Inches(0.38), "THE GOLDEN RULE: SATGAS PPKS", size=12, color=TEXT_WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s13, Inches(4.95), Inches(2.3), Inches(3.43), Inches(0.45), "🔒 KUNCI MUTLAK AUTO-REPLY", size=14, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
    add_text(s13, Inches(4.95), Inches(2.9), Inches(3.43), Inches(3.2),
             "Aduan pelecehan seksual atau kekerasan berbasis gender:\n\n"
             "• Pembuatan draf balasan AI DIMATIKAN TOTAL.\n"
             "• Data dienkripsi & diteruskan langsung ke psikolog / konselor manusia Satgas PPKS UMB.\n\n"
             "Tidak boleh ada respons robot pada trauma kemanusiaan.",
             size=11, color=INK_PRIMARY, bold=True)

    # Kanan: RAG Anti-Halusinasi
    add_rect(s13, Inches(8.93), Inches(1.55), Inches(3.75), Inches(4.95), CARD_WHITE, EMERALD, border_pt=1.5)
    add_rect(s13, Inches(8.93), Inches(1.55), Inches(3.75), Inches(0.1), EMERALD, rounded=False)
    add_text(s13, Inches(9.18), Inches(1.82), Inches(3.25), Inches(0.35), "3. RAG Anti-Halusinasi", size=14.5, color=EMERALD, bold=True)
    add_text(s13, Inches(9.18), Inches(2.25), Inches(3.25), Inches(1.2),
             "AI dilarang mengarang aturan atau estimasi waktu penanganan secara bebas.", size=11, color=INK_MUTED)
    add_rect(s13, Inches(9.18), Inches(3.55), Inches(3.25), Inches(1.5), EMERALD_SOFT, EMERALD, border_pt=0.8)
    add_text(s13, Inches(9.33), Inches(3.68), Inches(2.95), Inches(1.25),
             "Basis Data Vektor 128-Dim\n10 Dokumen SOP Resmi UMB\n(< 15 ms Retrieval)", size=11, color=EMERALD, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s13, Inches(9.18), Inches(5.3), Inches(3.25), Inches(0.9),
             "Menjamin akuntabilitas hukum & akurasi SLA.", size=10.5, color=INK_PRIMARY, bold=True)

    add_footer(s13, "Lukman", "Teknologi AI yang aman, transparan, dan tetap berpihak pada manusia")
    set_notes(s13, """[PEMBICARA: LUKMAN]
Dari sisi etika, kami menegakkan tiga penjaga utama: Pertama, sanitasi Zero PII di browser sehingga identitas seperti nama dan nomor HP disamarkan sebelum dikirim ke jaringan. Kedua, Golden Rule untuk Satgas PPKS—untuk laporan pelecehan atau kekerasan, balasan AI dikunci mutlak dan langsung ditangani psikolog manusia. Ketiga, RAG berbasis 10 dokumen SOP resmi UMB mencegah AI berhalusinasi mengarang aturan kampus.""")

    # =========================================================================
    # SLIDE 14: ROADMAP, KESIMPULAN ILMIAH & Q&A (DEEP ACADEMIC NAVY)
    # =========================================================================
    s14 = create_slide(prs, NAVY_HERO)
    add_header(s14, "06 // Penutup & Roadmap", "Roadmap Lanjutan, Kesimpulan Ilmiah & Sesi Tanya Jawab", 14, dark=True)

    # Roadmap Horizontal 3 Langkah
    add_text(s14, Inches(0.65), Inches(1.42), Inches(12.0), Inches(0.3), "ROADMAP PENGEMBANGAN LANJUTAN:", size=10.5, color=AMBER_GOLD, bold=True, font_name=FONT_MONO)
    rm_items = [
        ("01. Integrasi WhatsApp Bot", "Menghubungkan backend ke WhatsApp Business API resmi UMB."),
        ("02. Voice Note (Whisper)", "Transkripsi suara keluhan mahasiswa secara otomatis."),
        ("03. Cross-Campus Benchmark", "Uji generalisasi model di universitas lain via rilis Kaggle."),
    ]
    rx = 0.65
    for rt, rd in rm_items:
        add_rect(s14, Inches(rx), Inches(1.78), Inches(3.85), Inches(1.05), NAVY_CARD, AMBER_GOLD, border_pt=1.0)
        add_text(s14, Inches(rx + 0.18), Inches(1.88), Inches(3.5), Inches(0.28), rt, size=11.5, color=AMBER_GOLD, bold=True)
        add_text(s14, Inches(rx + 0.18), Inches(2.2), Inches(3.5), Inches(0.55), rd, size=10, color=INK_LIGHT)
        rx += 4.09

    # 3 Kesimpulan Ilmiah
    concls = [
        ("KESIMPULAN 01", "IndoBERT Lokal (100% F1) mengalahkan Cloud LLM (61,63%) dengan latensi sub-3ms & biaya Rp 0,-.", TECH_BLUE),
        ("KESIMPULAN 02", "Subword WordPiece Tokenization kebal terhadap 6 gaya bahasa ekstrem tanpa stemming destruktif.", EMERALD),
        ("KESIMPULAN 03", "Proyek KARMA Kelompok 4 tuntas 100% melintasi data, model, & aplikasi siap implementasi.", AMBER_GOLD),
    ]
    cy = 3.05
    for ctag, ctxt, ccol in concls:
        add_rect(s14, Inches(0.65), Inches(cy), Inches(12.03), Inches(0.68), NAVY_CARD, ccol, border_pt=1.2)
        add_rect(s14, Inches(0.65), Inches(cy), Inches(0.12), Inches(0.68), ccol, rounded=False)
        add_text(s14, Inches(0.95), Inches(cy + 0.15), Inches(1.9), Inches(0.38), ctag, size=10.5, color=ccol, bold=True, font_name=FONT_MONO, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s14, Inches(2.9), Inches(cy + 0.12), Inches(9.5), Inches(0.44), ctxt, size=12, color=TEXT_WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        cy += 0.82

    # Q & A Hero Box
    add_rect(s14, Inches(0.65), Inches(5.62), Inches(12.03), Inches(1.15), NAVY_CARD, TEXT_WHITE, border_pt=1.2)
    add_text(s14, Inches(0.9), Inches(5.68), Inches(11.5), Inches(0.58),
             "Q & A   —   TERIMA KASIH!", size=30, color=AMBER_GOLD, bold=True, align=PP_ALIGN.CENTER)
    add_text(s14, Inches(0.9), Inches(6.28), Inches(11.5), Inches(0.38),
             "Kelompok 4 (Yoga • Haikal • Lukman)  —  Silakan Ajukan Pertanyaan Terbaik Anda", size=12.5, color=TEXT_WHITE, bold=True, align=PP_ALIGN.CENTER)

    add_footer(s14, "Yoga, Haikal, & Lukman", "Kelompok 4 Urutan 1 • Universitas Mercu Buana 2026", dark=True)
    set_notes(s14, """[PEMBICARA: YOGA & TIM]
Sebagai penutup, riset kami membuktikan bahwa fine-tuning IndoBERT lokal jauh lebih cepat, murah, aman, dan akurat dibanding bergantung pada Cloud LLM. Seluruh 5 rubrik tugas dari data 44k hingga aplikasi web sudah rampung 100%. Kami Kelompok 4 membuka sesi tanya jawab dan siap mendemokan sistem secara langsung. Terima kasih!""")

    output_path = "presentation/KARMA_Presentasi_Kelompok_4_NLP.pptx"
    prs.save(output_path)
    print(f"[SUKSES] PPTX Editorial Akademik tersimpan di: {output_path} ({len(prs.slides)} slide)")


if __name__ == "__main__":
    build_presentation()
