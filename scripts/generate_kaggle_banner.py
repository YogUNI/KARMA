"""
Script to generate ultra-crisp, perfectly cropped Kaggle banner & thumbnail
Base: 1120 x 560 (2x Retina of Kaggle's 560x280 cover image specification)
Center: x = 280 to 840 (2x Retina of Kaggle's 140..420 280x280 square thumbnail)
"""

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1120
HEIGHT = 560

img = Image.new("RGB", (WIDTH, HEIGHT), color=(10, 15, 29))
draw = ImageDraw.Draw(img)

# 1. Gradient Background (Deep Navy to Indigo)
for y in range(HEIGHT):
    v_factor = y / HEIGHT
    r = int(9 + 10 * v_factor)
    g = int(14 + 14 * v_factor)
    b = int(28 + 28 * v_factor)
    draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))

# 2. Ambient Glows
glow_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
glow_draw = ImageDraw.Draw(glow_overlay)

def draw_radial_glow(d, cx, cy, radius, r, g, b, max_alpha):
    for rad in range(radius, 0, -8):
        alpha = int(max_alpha * (1 - rad / radius) ** 2)
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(r, g, b, alpha))

draw_radial_glow(glow_draw, 560, 220, 380, 56, 189, 248, 45)    # Center Cyan
draw_radial_glow(glow_draw, 140, 100, 250, 99, 102, 241, 35)    # Left Indigo
draw_radial_glow(glow_draw, 980, 460, 280, 168, 85, 247, 40)    # Right Purple

img = Image.alpha_composite(img.convert("RGBA"), glow_overlay).convert("RGB")
draw = ImageDraw.Draw(img)

# 3. Subtle grid
grid_overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
grid_draw = ImageDraw.Draw(grid_overlay)
grid_size = 28
for x in range(0, WIDTH, grid_size):
    grid_draw.line([(x, 0), (x, HEIGHT)], fill=(255, 255, 255, 6), width=1)
for y in range(0, HEIGHT, grid_size):
    grid_draw.line([(0, y), (WIDTH, y)], fill=(255, 255, 255, 6), width=1)
img = Image.alpha_composite(img.convert("RGBA"), grid_overlay).convert("RGB")
draw = ImageDraw.Draw(img)

# 4. Fonts
font_dir = "C:/Windows/Fonts/"
try:
    f_badge   = ImageFont.truetype(font_dir + "segoeuib.ttf", 15)
    f_title1  = ImageFont.truetype(font_dir + "segoeuib.ttf", 36)
    f_title2  = ImageFont.truetype(font_dir + "segoeuib.ttf", 26)
    f_sub     = ImageFont.truetype(font_dir + "segoeui.ttf", 16)
    f_stat_n  = ImageFont.truetype(font_dir + "segoeuib.ttf", 24)
    f_stat_l  = ImageFont.truetype(font_dir + "segoeui.ttf", 12)
    f_side_t  = ImageFont.truetype(font_dir + "segoeuib.ttf", 14)
    f_side_b  = ImageFont.truetype(font_dir + "segoeui.ttf", 12)
    f_footer  = ImageFont.truetype(font_dir + "segoeuib.ttf", 13)
except Exception:
    f_badge   = ImageFont.truetype(font_dir + "arialbd.ttf", 15)
    f_title1  = ImageFont.truetype(font_dir + "arialbd.ttf", 36)
    f_title2  = ImageFont.truetype(font_dir + "arialbd.ttf", 26)
    f_sub     = ImageFont.truetype(font_dir + "arial.ttf", 16)
    f_stat_n  = ImageFont.truetype(font_dir + "arialbd.ttf", 24)
    f_stat_l  = ImageFont.truetype(font_dir + "arial.ttf", 12)
    f_side_t  = ImageFont.truetype(font_dir + "arialbd.ttf", 14)
    f_side_b  = ImageFont.truetype(font_dir + "arial.ttf", 12)
    f_footer  = ImageFont.truetype(font_dir + "arialbd.ttf", 13)

# Helper for rounded card
def draw_card(surf, box, fill_rgba, outline_rgba, radius=10):
    c_draw = ImageDraw.Draw(surf)
    c_draw.rounded_rectangle(box, radius=radius, fill=fill_rgba, outline=outline_rgba, width=1)

card_surf = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))

# Left Card: Registers
draw_card(card_surf, [30, 70, 245, 490], (15, 23, 42, 180), (56, 189, 248, 70), radius=12)
# Right Card: Benchmark
draw_card(card_surf, [875, 70, 1090, 490], (15, 23, 42, 180), (52, 211, 153, 70), radius=12)

img = Image.alpha_composite(img.convert("RGBA"), card_surf).convert("RGB")
draw = ImageDraw.Draw(img)

# Populate Left Card
draw.text((45, 88), "6 REGISTERS", font=f_side_t, fill=(56, 189, 248))
regs = [
    ("Slang Jaksel", "Gue/elo, spill, validasi"),
    ("Typo & Singkatan", "Vowel cut, QWERTY"),
    ("Campur Kode", "Indo-English switch"),
    ("Curhat Panjang", "Affective vents"),
    ("Sarkasme", "Campus satire"),
    ("Formal Santun", "Administrative")
]
y = 120
for r_t, r_d in regs:
    draw.text((45, y), f"• {r_t}", font=f_side_b, fill=(241, 245, 249))
    draw.text((55, y + 16), r_d, font=ImageFont.truetype(font_dir + "segoeui.ttf", 10), fill=(148, 163, 184))
    y += 35

draw.line([(45, y + 8), (230, y + 8)], fill=(51, 65, 85), width=1)
draw.text((45, y + 18), "10.3K LEXICON", font=f_side_t, fill=(129, 140, 248))
draw.text((45, y + 38), "• Slang Normalizer (10.3K)", font=f_side_b, fill=(203, 213, 225))
draw.text((45, y + 56), "• Affixation Rules (498)", font=f_side_b, fill=(203, 213, 225))
draw.text((45, y + 74), "• Sensitive Lexicon (1K)", font=f_side_b, fill=(203, 213, 225))

# Populate Right Card
draw.text((890, 88), "BENCHMARKS", font=f_side_t, fill=(52, 211, 153))
benches = [
    ("IndoBERT Base", "100.0% F1", (52, 211, 153)),
    ("Linear SVM", "99.99% F1", (94, 234, 212)),
    ("Multinomial NB", "99.64% F1", (148, 163, 184)),
    ("Gemini Zero-Shot", "60.85% Acc", (251, 146, 60))
]
y = 120
for b_m, b_s, b_c in benches:
    draw.text((890, y), b_m, font=f_side_b, fill=(241, 245, 249))
    draw.text((890, y + 16), b_s, font=f_badge, fill=b_c)
    y += 44

draw.line([(890, y + 8), (1075, y + 8)], fill=(51, 65, 85), width=1)
draw.text((890, y + 18), "OPEN SCIENCE", font=f_side_t, fill=(244, 114, 182))
draw.text((890, y + 38), "★ CC-BY-4.0 License", font=f_side_b, fill=(203, 213, 225))
draw.text((890, y + 56), "★ Zero Real PII", font=f_side_b, fill=(203, 213, 225))
draw.text((890, y + 74), "★ Local RTX 4060 GPU", font=f_side_b, fill=(203, 213, 225))

# ==============================================================================
# CENTER HERO (x = 280 to 840, width = 560, perfect for both banner & thumbnail)
# ==============================================================================
center_x = 560

# Top Pill
pill_w = 340
pill_h = 28
pill_x = center_x - pill_w // 2
pill_y = 55
p_surf = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
pd = ImageDraw.Draw(p_surf)
pd.rounded_rectangle([pill_x, pill_y, pill_x + pill_w, pill_y + pill_h], radius=14, fill=(30, 41, 59, 210), outline=(56, 189, 248, 140), width=1)
img = Image.alpha_composite(img.convert("RGBA"), p_surf).convert("RGB")
draw = ImageDraw.Draw(img)

p_txt = "INDONESIAN CAMPUS NLP BENCHMARK"
bb = draw.textbbox((0, 0), p_txt, font=f_badge)
draw.text((center_x - (bb[2] - bb[0]) // 2, pill_y + 5), p_txt, font=f_badge, fill=(56, 189, 248))

# Title Line 1: Indonesian Campus
t1 = "Indonesian Campus"
bb1 = draw.textbbox((0, 0), t1, font=f_title1)
draw.text((center_x - (bb1[2] - bb1[0]) // 2, 98), t1, font=f_title1, fill=(255, 255, 255))

# Title Line 2: Complaints & Aspirations
t2 = "Complaints & Aspirations"
bb2 = draw.textbbox((0, 0), t2, font=f_title2)
draw.text((center_x - (bb2[2] - bb2[0]) // 2, 146), t2, font=f_title2, fill=(186, 230, 253))

# Subtitle
sub = "44.5K Multi-Style Corpus across 11 Bureaus"
bbs = draw.textbbox((0, 0), sub, font=f_sub)
draw.text((center_x - (bbs[2] - bbs[0]) // 2, 192), sub, font=f_sub, fill=(203, 213, 225))

# Center 3 Stat Badges (x=300..820, y=235..325)
stats = [
    ("44,550", "GOLD SAMPLES", (56, 189, 248)),
    ("11", "CAMPUS BUREAUS", (52, 211, 153)),
    ("11", "COLUMNS SCHEMA", (167, 139, 250))
]
sb_w = 160
sb_h = 75
gap = 16
tot_w = 3 * sb_w + 2 * gap
start_x = center_x - tot_w // 2

s_surf = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
sd = ImageDraw.Draw(s_surf)
for i, (n_s, l_s, col) in enumerate(stats):
    bx = start_x + i * (sb_w + gap)
    by = 230
    sd.rounded_rectangle([bx, by, bx + sb_w, by + sb_h], radius=10, fill=(15, 23, 42, 220), outline=(col[0], col[1], col[2], 130), width=1)
img = Image.alpha_composite(img.convert("RGBA"), s_surf).convert("RGB")
draw = ImageDraw.Draw(img)

for i, (n_s, l_s, col) in enumerate(stats):
    bx = start_x + i * (sb_w + gap)
    by = 230
    bb_n = draw.textbbox((0, 0), n_s, font=f_stat_n)
    draw.text((bx + (sb_w - (bb_n[2] - bb_n[0])) // 2, by + 12), n_s, font=f_stat_n, fill=col)
    bb_l = draw.textbbox((0, 0), l_s, font=f_stat_l)
    draw.text((bx + (sb_w - (bb_l[2] - bb_l[0])) // 2, by + 46), l_s, font=f_stat_l, fill=(148, 163, 184))

# 11 Bureaus ticker
bu_line = "BAP • ULT • BPM • BSP • BTI • BAK • DITMAWA • PPKS • HUMAS • PERPUS • BKP"
bb_bu = draw.textbbox((0, 0), bu_line, font=ImageFont.truetype(font_dir + "segoeuib.ttf", 11))
tw_bu = bb_bu[2] - bb_bu[0]
draw.text((center_x - tw_bu // 2, 325), bu_line, font=ImageFont.truetype(font_dir + "segoeuib.ttf", 11), fill=(251, 191, 36))

# Center Tasks Pill
task_line = "Intent Routing • Core Subject Extraction • Affective Emotion • Slang Normalization"
bb_t = draw.textbbox((0, 0), task_line, font=ImageFont.truetype(font_dir + "segoeui.ttf", 11))
tw_t = bb_t[2] - bb_t[0]
draw.text((center_x - tw_t // 2, 348), task_line, font=ImageFont.truetype(font_dir + "segoeui.ttf", 11), fill=(148, 163, 184))

# Footer in Center
draw.line([(310, 380), (810, 380)], fill=(51, 65, 85), width=1)
f_inst = "UNIVERSITAS MERCU BUANA (UMB) — RESEARCH DATASET RELEASE"
bb_fi = draw.textbbox((0, 0), f_inst, font=f_footer)
draw.text((center_x - (bb_fi[2] - bb_fi[0]) // 2, 395), f_inst, font=f_footer, fill=(147, 197, 253))

f_auth = "Authors: Yoga Gusti Rachmadi • Haikal • Lukman  |  CC-BY-4.0"
bb_fa = draw.textbbox((0, 0), f_auth, font=ImageFont.truetype(font_dir + "segoeui.ttf", 12))
draw.text((center_x - (bb_fa[2] - bb_fa[0]) // 2, 422), f_auth, font=ImageFont.truetype(font_dir + "segoeui.ttf", 12), fill=(148, 163, 184))

# Save image
out_path = "data/public_export/dataset-cover-image.png"
img.save(out_path, "PNG", quality=95)
print(f"Successfully generated 1120x560 Kaggle banner at: {out_path}")
