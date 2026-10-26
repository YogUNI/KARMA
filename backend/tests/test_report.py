"""
Unit Test Suite untuk T-29 & T-21: Modul Pelaporan Konsolidasi & Metrik NLP
(backend/tests/test_report.py)

Memvalidasi:
1. Integritas pembacaan berkas hasil resmi (Aturan Wajib #7)
2. Struktur tabel perbandingan komparatif 3 metode NLP (TF-IDF vs IndoBERT vs Gemini)
3. Rincian metrik per 11 biro resmi UMB
4. Evaluasi ketahanan terhadap 6 ragam bahasa mahasiswa
5. Export format Markdown dan LaTeX
6. Pustaka fungsi metrik ml/eval/metrics.py
"""


from ml.eval.report import (
    get_all_experiment_results,
    generate_methods_comparison_table,
    generate_biro_breakdown_table,
    generate_linguistic_styles_table,
    generate_latex_table_methods,
    export_report_to_file,
    OFFICIAL_BIROS,
    LINGUISTIC_STYLE_NAMES
)
from ml.eval.metrics import (
    calculate_overall_metrics,
    calculate_per_class_metrics,
    calculate_per_style_metrics,
    get_confusion_matrix_dict
)


def test_load_experiment_results_integrity():
    """Memverifikasi berkas benchmark_3way_summary.json ada dan dapat dibaca."""
    results = get_all_experiment_results()
    assert "benchmark_3way" in results
    b3 = results["benchmark_3way"]
    assert b3 is not None, "benchmark_3way_summary.json wajib ada di experiments/results/"

    assert "metadata" in b3
    assert b3["metadata"]["total_samples"] == 6682
    assert len(b3["metadata"]["classes"]) == 11
    assert len(b3["metadata"]["linguistic_styles"]) == 6


def test_generate_methods_comparison_table():
    """Memverifikasi tabel komparasi 3 metode memuat ketiga paradigma."""
    data = get_all_experiment_results()["benchmark_3way"]
    table_md = generate_methods_comparison_table(data)

    assert "Metode A: Baseline ML" in table_md
    assert "Metode B: Local Deep Learning (IndoBERT" in table_md
    assert "Metode C: LLM Engine (Google Gemini" in table_md
    assert "Akurasi" in table_md
    assert "Macro-F1" in table_md
    assert "Latensi Rata-rata" in table_md


def test_generate_biro_breakdown_table_all_11_units():
    """Memverifikasi seluruh 11 unit biro resmi UMB tercakup dalam tabel rincian."""
    data = get_all_experiment_results()["benchmark_3way"]
    biro_table = generate_biro_breakdown_table(data)

    for biro in OFFICIAL_BIROS:
        assert f"`{biro}`" in biro_table, f"Biro {biro} harus ada di tabel laporan"


def test_generate_linguistic_styles_table_all_6_styles():
    """Memverifikasi seluruh 6 gaya bahasa mahasiswa tercakup dalam tabel ketahanan."""
    data = get_all_experiment_results()["benchmark_3way"]
    style_table = generate_linguistic_styles_table(data)

    for style_key in LINGUISTIC_STYLE_NAMES:
        assert f"`{style_key}`" in style_table, f"Gaya {style_key} harus ada di tabel ketahanan"


def test_generate_latex_table_methods():
    """Memverifikasi kode LaTeX tabular dihasilkan dengan sintaks yang valid."""
    data = get_all_experiment_results()["benchmark_3way"]
    latex = generate_latex_table_methods(data)

    assert "\\begin{table}" in latex
    assert "\\begin{tabular}" in latex
    assert "\\end{tabular}" in latex
    assert "\\end{table}" in latex
    assert "IndoBERT Base 124M" in latex


def test_export_report_to_file(tmp_path):
    """Memverifikasi ekspor laporan Markdown berjalan sukses tanpa error."""
    out_file = tmp_path / "test_report.md"
    saved = export_report_to_file(out_file)
    assert saved.exists()

    content = saved.read_text(encoding="utf-8")
    assert "# Laporan Ilmiah Konsolidasi Benchmark NLP" in content
    assert "6,682 sampel" in content
    assert "NVIDIA RTX 4060" in content


def test_metrics_library_functions():
    """Memverifikasi fungsi penghitungan metrik di ml/eval/metrics.py."""
    y_true = ["BSP", "BSP", "BAP", "BAK", "PPKS"]
    y_pred = ["BSP", "BSP", "BAP", "BAK", "BAP"]
    styles = ["slang_jakarta", "slang_jakarta", "formal_santun", "typo_singkatan", "campur_kode"]

    # 1. Overall Metrics
    overall = calculate_overall_metrics(y_true, y_pred)
    assert 0.0 <= overall["accuracy"] <= 1.0
    assert 0.0 <= overall["macro_f1"] <= 1.0
    assert overall["accuracy"] == 0.8  # 4/5 correct

    # 2. Per-Class Metrics
    per_cls = calculate_per_class_metrics(y_true, y_pred, classes=["BSP", "BAP", "BAK", "PPKS"])
    assert "BSP" in per_cls
    assert per_cls["BSP"]["precision"] == 1.0
    assert per_cls["BSP"]["recall"] == 1.0
    assert per_cls["BSP"]["support"] == 2

    # 3. Per-Style Metrics
    per_style = calculate_per_style_metrics(y_true, y_pred, styles)
    assert "slang_jakarta" in per_style
    assert per_style["slang_jakarta"]["accuracy"] == 1.0
    assert per_style["slang_jakarta"]["support"] == 2

    # 4. Confusion Matrix Dict
    cm_dict = get_confusion_matrix_dict(y_true, y_pred, classes=["BSP", "BAP"])
    assert "matrix" in cm_dict
    assert len(cm_dict["matrix"]) == 2
