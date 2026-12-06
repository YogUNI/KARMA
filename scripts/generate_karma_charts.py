#!/usr/bin/env python3
"""
Generate high-resolution (300 DPI), clean, editorial-grade Matplotlib charts
for KARMA Kelompok 4 NLP presentation slides.
"""
import os
import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = "presentation/charts"
os.makedirs(OUT_DIR, exist_ok=True)

# Editorial Font & Style Settings
plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8

NAVY = "#1E3A8A"
BLUE = "#2563EB"
EMERALD = "#059669"
AMBER = "#D97706"
ROSE = "#DC2626"
SLATE_TEXT = "#0F172A"
SLATE_MUTED = "#475569"


def make_split_chart():
    """Slide 6: Stratified Split Donut Chart (70% / 15% / 15% SHA-256 Locked)."""
    fig, ax = plt.subplots(figsize=(5.2, 3.8), dpi=300)
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)

    sizes = [31185, 6682, 6683]
    labels = [
        "Training Set\n70% (31.185)",
        "Validation Set\n15% (6.682)",
        "Test Locked\n15% (6.683)\n[SHA-256]",
    ]
    colors = [BLUE, "#0EA5E9", EMERALD]
    explode = (0.02, 0.02, 0.08)

    wedges, texts = ax.pie(
        sizes,
        explode=explode,
        labels=labels,
        colors=colors,
        startangle=140,
        wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2.5),
        textprops=dict(color=SLATE_TEXT, fontsize=9.5, fontweight="bold"),
        labeldistance=1.18,
    )

    ax.text(0, 0.06, "44.550", ha="center", va="center", fontsize=20, fontweight="bold", color=NAVY)
    ax.text(0, -0.16, "Total Baris\n(11 Biro)", ha="center", va="center", fontsize=8.5, color=SLATE_MUTED)
    ax.axis("equal")
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/chart_split.png", dpi=300, transparent=True)
    plt.close()


def make_loss_chart():
    """Slide 8: Authentic 4-Epoch Training & Validation Loss Convergence Curve."""
    fig, ax = plt.subplots(figsize=(5.8, 3.8), dpi=300)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("#FFFFFF")

    epochs = [1, 2, 3, 4]
    train_loss = [0.005197, 0.001307, 0.000394, 0.000315]
    val_loss = [0.003316, 0.000549, 0.000301, 0.000256]

    ax.plot(epochs, train_loss, marker="o", linewidth=2.8, markersize=8, color=BLUE, label="Training Loss")
    ax.plot(epochs, val_loss, marker="s", linewidth=2.8, markersize=8, color=EMERALD, linestyle="--", label="Validation Loss")

    # Annotate exact points cleanly
    offsets_tr = [(10, 10), (16, 10), (0, 10), (0, 10)]
    offsets_va = [(-6, -18), (0, -16), (0, -15), (0, -15)]
    for x, y_tr, y_va, otr, ova in zip(epochs, train_loss, val_loss, offsets_tr, offsets_va):
        ax.annotate(f"{y_tr:.4f}", (x, y_tr), textcoords="offset points", xytext=otr, ha="center", fontsize=8.5, fontweight="bold", color=BLUE)
        ax.annotate(f"{y_va:.4f}", (x, y_va), textcoords="offset points", xytext=ova, ha="center", fontsize=8.5, fontweight="bold", color=EMERALD)

    ax.set_title("Kurva Konvergensi Loss (4 Epoch - RTX 4060)", fontsize=11.5, fontweight="bold", color=SLATE_TEXT, pad=12)
    ax.set_xlabel("Epoch Pelatihan", fontsize=9.5, fontweight="bold", color=SLATE_MUTED)
    ax.set_ylabel("Cross-Entropy Loss", fontsize=9.5, fontweight="bold", color=SLATE_MUTED)
    ax.set_xticks(epochs)
    ax.set_xticklabels([f"Epoch {e}" for e in epochs], fontsize=9, fontweight="bold", color=SLATE_TEXT)
    ax.set_xlim(0.75, 4.35)
    ax.set_ylim(-0.001, 0.0063)
    ax.grid(True, linestyle=":", alpha=0.6, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=9, loc="upper right")

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/chart_loss.png", dpi=300, transparent=True)
    plt.close()


def make_benchmark_chart():
    """Slide 9: 3-Way Scientific Benchmark Bar Chart (Macro-F1 & Accuracy)."""
    fig, ax = plt.subplots(figsize=(6.2, 3.5), dpi=300)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("#FFFFFF")

    models = ["Cloud LLM\n(Gemini In-Context)", "Klasik ML\n(TF-IDF + LinearSVC)", "KARMA Lokal\n(IndoBERT 124M)"]
    acc = [61.63, 99.99, 100.00]
    f1 = [60.85, 99.99, 100.00]

    y = np.arange(len(models))
    h = 0.34

    bars1 = ax.barh(y + h/2, acc, h, color=["#94A3B8", "#60A5FA", EMERALD])
    bars2 = ax.barh(y - h/2, f1, h, color=["#CBD5E1", BLUE, "#34D399"])

    for bar in bars1:
        w = bar.get_width()
        ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, f"Acc: {w:.2f}%", va="center", fontsize=8, fontweight="bold", color=SLATE_TEXT)
    for bar in bars2:
        w = bar.get_width()
        ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, f"F1: {w:.2f}%", va="center", fontsize=8, color=SLATE_MUTED)

    ax.set_yticks(y)
    ax.set_yticklabels(models, fontsize=9.5, fontweight="bold", color=SLATE_TEXT)
    ax.set_xlim(0, 125)
    ax.set_xlabel("Skor Evaluasi pada 6.682 Data Validasi (%)", fontsize=9, fontweight="bold", color=SLATE_MUTED)
    ax.set_title("Perbandingan Performa 3 Paradigma NLP", fontsize=11, fontweight="bold", color=SLATE_TEXT, pad=10)
    ax.grid(True, axis="x", linestyle=":", alpha=0.6, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/chart_benchmark.png", dpi=300, transparent=True)
    plt.close()


def make_robustness_chart():
    """Slide 10: 6-Style Linguistic Robustness Chart (IndoBERT vs Gemini)."""
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=300)
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("#FFFFFF")

    styles = [
        "Formal & Santun (1.088)",
        "Typo & WA (1.128)",
        "Sarkasme & Ironi (1.134)",
        "Curhat Panjang (1.100)",
        "Campur Kode (1.105)",
        "Slang Jaksel (1.127)",
    ]
    gemini_f1 = [55.66, 57.40, 59.99, 62.94, 63.61, 65.07]
    indobert_f1 = [100.0, 100.0, 100.0, 100.0, 100.0, 100.0]

    y = np.arange(len(styles))
    h = 0.36

    b1 = ax.barh(y + h/2, indobert_f1, h, label="IndoBERT Lokal (KARMA)", color=EMERALD)
    b2 = ax.barh(y - h/2, gemini_f1, h, label="Gemini In-Context LLM", color="#F87171")

    for bar in b1:
        ax.text(bar.get_width() + 1.2, bar.get_y() + bar.get_height()/2, "100%", va="center", fontsize=8, fontweight="bold", color=EMERALD)
    for bar in b2:
        w = bar.get_width()
        ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, f"{w:.1f}%", va="center", fontsize=8, fontweight="bold", color=ROSE)

    ax.set_yticks(y)
    ax.set_yticklabels(styles, fontsize=8.5, fontweight="bold", color=SLATE_TEXT)
    ax.set_xlim(0, 114)
    ax.set_xlabel("Macro-F1 Score (%)", fontsize=9, fontweight="bold", color=SLATE_MUTED)
    ax.set_title("Ketahanan Linguistik di 6 Ragam Bahasa", fontsize=10.5, fontweight="bold", color=SLATE_TEXT, pad=26)
    ax.grid(True, axis="x", linestyle=":", alpha=0.6, color="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=8, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2)

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/chart_robustness.png", dpi=300, transparent=True)
    plt.close()


if __name__ == "__main__":
    make_split_chart()
    make_loss_chart()
    make_benchmark_chart()
    make_robustness_chart()
    print("All 4 charts generated successfully in", OUT_DIR)
