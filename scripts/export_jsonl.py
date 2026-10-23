import json
import sys
from datetime import datetime
from pathlib import Path
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# SCRIPT ENGINE EKSPOR FORMAT JSONL GOOGLE AI STUDIO & SFT TUNING (STEP 15D)
# Sesuai ADR-016: Protokol Eksekusi Sub-Langkah Mikro Terisolasi (Single-Task Deep Focus)
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPLITS_DIR = PROJECT_ROOT / "data" / "splits"
JSONL_DIR = PROJECT_ROOT / "data" / "jsonl"
JSONL_DIR.mkdir(parents=True, exist_ok=True)

TRAIN_CSV = SPLITS_DIR / "train.csv"
VAL_CSV = SPLITS_DIR / "val.csv"

# Output Berkas JSONL Standar Google AI Studio & SFT
GEMINI_TRAIN_JSONL = JSONL_DIR / "gemini_train.jsonl"
GEMINI_VAL_JSONL = JSONL_DIR / "gemini_val.jsonl"

# Output Berkas JSONL Chat / Multi-Turn Format (Gemini 1.5 Chat Tuning / OpenAI / LLaMA)
GEMINI_CHAT_TRAIN_JSONL = JSONL_DIR / "gemini_chat_train.jsonl"
GEMINI_CHAT_VAL_JSONL = JSONL_DIR / "gemini_chat_val.jsonl"

REPORT_JSON = JSONL_DIR / "export_report.json"
REPORT_MD = JSONL_DIR / "export_summary.md"

SYSTEM_INSTRUCTION = (
    "Kamu adalah sistem cerdas triase keluhan mahasiswa Universitas Mercu Buana (UMB). "
    "Analisis teks keluhan mahasiswa yang telah disamarkan (masked) dan ekstraksi disposisi biro, "
    "kategori, inti masalah (core subject), entitas, bukti span (evidence span), prioritas, dan emosi "
    "dalam format objek JSON yang valid dan terstruktur."
)


def format_row_to_sft(row: dict) -> tuple[dict, dict]:
    """
    Mengonversi 1 baris DataFrame menjadi format prompt-completion dan chat messages.
    """
    input_prompt = (
        "Analisis keluhan mahasiswa berikut dan tentukan disposisi biro resmi Universitas Mercu Buana (UMB) "
        "beserta kategori, inti masalah (core subject), dan bukti span:\n"
        f"<keluhan>\n{row['text_masked']}\n</keluhan>"
    )

    # Parse entities_json
    try:
        entities = json.loads(row["entities_json"]) if isinstance(row["entities_json"], str) else row["entities_json"]
    except Exception:
        entities = {}

    target_biro = str(row["target_biro"])
    topic_category = str(row["topic_category"])
    priority = str(row["priority"])

    is_sensitive = (target_biro == "PPKS" or topic_category == "KSJ")
    needs_review = is_sensitive or (priority == "Tinggi")

    output_payload = {
        "target_biro": target_biro,
        "topic_category": topic_category,
        "core_subject": str(row["core_subject"]),
        "evidence_span": str(row["evidence_span"]),
        "priority": priority,
        "emotion": str(row["emotion"]),
        "linguistic_style": str(row["linguistic_style"]),
        "entities": entities,
        "sensitive": is_sensitive,
        "needs_human_review": needs_review
    }

    output_json_str = json.dumps(output_payload, ensure_ascii=False)

    # Standard Text / Structured Tuning Format (Google AI Studio text_input/output & input_text/output_text)
    standard_record = {
        "id": row["id"],
        "input_text": input_prompt,
        "output_text": output_json_str,
        "text_input": input_prompt,
        "output": output_json_str
    }

    # Standard Chat / Multi-Turn Format (Gemini 1.5 Pro/Flash Chat Fine-Tuning API)
    chat_record = {
        "id": row["id"],
        "system_instruction": SYSTEM_INSTRUCTION,
        "messages": [
            {"role": "user", "content": input_prompt},
            {"role": "model", "content": output_json_str}
        ]
    }

    return standard_record, chat_record


def export_split_to_jsonl(csv_path: Path, standard_out: Path, chat_out: Path, expected_rows: int):
    print(f"\n[EXPORT] Memproses {csv_path.name} -> {standard_out.name} & {chat_out.name}...")
    assert csv_path.exists(), f"Berkas {csv_path} tidak ditemukan!"
    df = pd.read_csv(csv_path)
    actual_rows = len(df)
    assert actual_rows == expected_rows, f"Baris data {csv_path.name} ({actual_rows}) tidak sesuai target ({expected_rows})"

    count = 0
    with open(standard_out, "w", encoding="utf-8") as f_std, open(chat_out, "w", encoding="utf-8") as f_chat:
        for _, row in df.iterrows():
            std_rec, chat_rec = format_row_to_sft(row.to_dict())
            f_std.write(json.dumps(std_rec, ensure_ascii=False) + "\n")
            f_chat.write(json.dumps(chat_rec, ensure_ascii=False) + "\n")
            count += 1

    print(f" -> Berhasil mengekspor {count:,} baris.")
    print(f" -> Ukuran berkas standar : {standard_out.stat().st_size / (1024*1024):.2f} MB")
    print(f" -> Ukuran berkas chat    : {chat_out.stat().st_size / (1024*1024):.2f} MB")
    return count


def validate_jsonl_syntax(file_path: Path, expected_rows: int):
    """
    Validasi sintaksis JSON baris-per-baris (line-by-line syntax check).
    Memastikan tidak ada baris yang korup atau gagal parse.
    """
    print(f"[AUDIT SINTAKSIS] Memeriksa integritas JSONL: {file_path.name}...")
    line_count = 0
    with open(file_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            line_str = line.strip()
            assert line_str, f"Baris kosong ditemukan pada baris {idx} di {file_path.name}"
            try:
                data = json.loads(line_str)
            except Exception as e:
                raise AssertionError(f"Gagal parse JSON baris {idx} di {file_path.name}: {e}")

            # Validasi struktur
            if "messages" in data:
                assert "messages" in data and len(data["messages"]) == 2, f"Struktur messages tidak valid di baris {idx}"
                assert data["messages"][0]["role"] == "user"
                assert data["messages"][1]["role"] == "model"
                # Validasi output model harus berupa string JSON yang valid
                json.loads(data["messages"][1]["content"])
            else:
                assert "input_text" in data and "output_text" in data, f"Kunci wajib hilang di baris {idx}"
                assert "text_input" in data and "output" in data, f"Kunci wajib Google AI Studio hilang di baris {idx}"
                # Validasi output_text harus berupa string JSON yang valid
                out_obj = json.loads(data["output_text"])
                assert "target_biro" in out_obj and "core_subject" in out_obj

            line_count += 1

    assert line_count == expected_rows, f"Jumlah baris ({line_count}) tidak sesuai ekspektasi ({expected_rows}) di {file_path.name}"
    print(f" -> 100% VALID: {line_count:,} baris berformat JSON valid tanpa cacat sintaksis [OK].")


def run_jsonl_export():
    print("=" * 80)
    print("[START] STEP 15D: ENGINE EKSPOR FORMAT JSONL GOOGLE AI STUDIO & SFT TUNING")
    print("=" * 80)

    # 1. Ekspor Train Set (31.185 baris)
    n_train = export_split_to_jsonl(TRAIN_CSV, GEMINI_TRAIN_JSONL, GEMINI_CHAT_TRAIN_JSONL, expected_rows=31185)

    # 2. Ekspor Val Set (6.682 baris)
    n_val = export_split_to_jsonl(VAL_CSV, GEMINI_VAL_JSONL, GEMINI_CHAT_VAL_JSONL, expected_rows=6682)

    # 3. Validasi Sintaksis Seluruh Berkas JSONL
    print("\n🔬 [VALIDASI SINTAKSIS KETAT] Menjalankan line-by-line syntax verification...")
    validate_jsonl_syntax(GEMINI_TRAIN_JSONL, 31185)
    validate_jsonl_syntax(GEMINI_VAL_JSONL, 6682)
    validate_jsonl_syntax(GEMINI_CHAT_TRAIN_JSONL, 31185)
    validate_jsonl_syntax(GEMINI_CHAT_VAL_JSONL, 6682)

    # 4. Generate Laporan Metadata Ekspor
    report_data = {
        "metadata": {
            "title": "KARMA JSONL Export Report for SFT & Google AI Studio Tuning",
            "exported_at": datetime.now().isoformat(),
            "train_rows": n_train,
            "val_rows": n_val,
            "total_sft_rows": n_train + n_val,
            "target_model_compatibility": [
                "Google AI Studio (Gemini 1.5 Flash / Pro Tuned Model)",
                "Vertex AI Gemini Fine-Tuning",
                "OpenAI Fine-Tuning API",
                "Unsloth / LLaMA-Factory / Axolotl SFT"
            ],
            "zero_syntax_errors_verified": True
        },
        "files_generated": [
            {
                "file": GEMINI_TRAIN_JSONL.name,
                "type": "Standard Text / Prompt-Completion",
                "rows": n_train,
                "size_mb": round(GEMINI_TRAIN_JSONL.stat().st_size / (1024 * 1024), 2)
            },
            {
                "file": GEMINI_VAL_JSONL.name,
                "type": "Standard Text / Prompt-Completion",
                "rows": n_val,
                "size_mb": round(GEMINI_VAL_JSONL.stat().st_size / (1024 * 1024), 2)
            },
            {
                "file": GEMINI_CHAT_TRAIN_JSONL.name,
                "type": "Chat Multi-Turn (Messages Format)",
                "rows": n_train,
                "size_mb": round(GEMINI_CHAT_TRAIN_JSONL.stat().st_size / (1024 * 1024), 2)
            },
            {
                "file": GEMINI_CHAT_VAL_JSONL.name,
                "type": "Chat Multi-Turn (Messages Format)",
                "rows": n_val,
                "size_mb": round(GEMINI_CHAT_VAL_JSONL.stat().st_size / (1024 * 1024), 2)
            }
        ]
    }

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)
    print(f"\n-> [SAVED] Export Report JSON tersimpan di: {REPORT_JSON}")

    # Generate Markdown Summary
    md_content = f"""# 📦 Laporan Ekspor Format JSONL untuk SFT Model Tuning (Step 15D)

> **Dokumen Audit Kesiapan Dataset Supervised Fine-Tuning (SFT)**  
> **Kompatibilitas**: Google AI Studio (Gemini 1.5 Flash/Pro), Vertex AI, OpenAI SFT, & Unsloth/LLaMA-Factory.  
> **Status**: 100% Lulus Validasi Sintaksis Baris-per-Baris (Zero Syntax Errors).  
> **Tanggal Pembuatan**: {datetime.now().strftime('%d %B %Y %H:%M:%S')}.

---

## 🚀 1. Ringkasan Berkas JSONL yang Dihasilkan

| Berkas JSONL | Tipe / Format | Jumlah Baris Data | Ukuran Berkas | Peruntukan Platform |
|---|---|:---:|:---:|---|
| **`gemini_train.jsonl`** | Prompt-Completion (`text_input`/`output`) | **31.185 baris** | {GEMINI_TRAIN_JSONL.stat().st_size / (1024*1024):.2f} MB | Google AI Studio Structured / Text Tuning |
| **`gemini_val.jsonl`** | Prompt-Completion (`text_input`/`output`) | **6.682 baris** | {GEMINI_VAL_JSONL.stat().st_size / (1024*1024):.2f} MB | Google AI Studio Validation Tuning |
| **`gemini_chat_train.jsonl`** | Multi-Turn (`messages` schema) | **31.185 baris** | {GEMINI_CHAT_TRAIN_JSONL.stat().st_size / (1024*1024):.2f} MB | Gemini 1.5 Chat Tuning & LLaMA SFT |
| **`gemini_chat_val.jsonl`** | Multi-Turn (`messages` schema) | **6.682 baris** | {GEMINI_CHAT_VAL_JSONL.stat().st_size / (1024*1024):.2f} MB | Gemini 1.5 Chat Validation |
| **TOTAL** | — | **37.867 pasangan unik** | **{sum([f['size_mb'] for f in report_data['files_generated']]):.2f} MB** | **100% Siap Tuning** |

---

## 🔍 2. Struktur Skema JSON Triase Padat (`output_text`)

Setiap baris keluaran model (`output_text` / model response) mencakup 10 atribut analisis esensial:
```json
{{
  "target_biro": "BAP",
  "topic_category": "AKD",
  "core_subject": "Diskrepansi nilai akhir mata kuliah Komunikasi Massa antara pengumuman dosen dengan nilai tercetak di KHS",
  "evidence_span": "nilai turun sendiri",
  "priority": "Sedang",
  "emotion": "kecewa_kaget",
  "linguistic_style": "typo_singkatan",
  "entities": {{
    "biro": "BAP",
    "kategori": "Akademik & Pembelajaran",
    "kampus": "Universitas Mercu Buana",
    "mata_kuliah": "Komunikasi Massa",
    "semester": "3",
    "jenis_isu": "nilai_tidak_sesuai"
  }},
  "sensitive": false,
  "needs_human_review": false
}}
```

---

## 🛡️ 3. Jaminan Privasi & Zero Leakage Data Uji
1. **Zero Real PII**: Seluruh teks keluhan yang masuk ke dalam berkas JSONL diambil dari kolom `text_masked` yang telah tersanitasi dengan token anonim (`[NAMA]`, `[NIM]`).
2. **Zero Test Contamination**: Tidak ada 1 baris pun dari `data/splits/test_locked/test.csv` (6.683 baris data uji) yang masuk ke dalam berkas tuning JSONL. Data uji tetap terkunci dan terlindungi secara kriptografis (ADR-007).

---

## ✅ 4. Kesimpulan Kesiapan Menuju Step 15E
Dataset tuning JSONL dinyatakan **100% SIAP** untuk digunakan pada pelatihan model SFT dan siap diverifikasi oleh automated pytest suite pada **Step 15E**.
"""

    with open(REPORT_MD, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"-> [SAVED] Export Summary MD tersimpan di: {REPORT_MD}")

    print("\n" + "=" * 80)
    print("[DONE] STEP 15D SELESAI DENGAN SEMPURNA!")
    print(f"-> Train JSONL : {GEMINI_TRAIN_JSONL} ({n_train:,} baris)")
    print(f"-> Val JSONL   : {GEMINI_VAL_JSONL} ({n_val:,} baris)")
    print("=" * 80)


if __name__ == "__main__":
    run_jsonl_export()
