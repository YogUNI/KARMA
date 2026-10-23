import csv
import json
import re
from pathlib import Path

BIRO_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "biro"

VALID_BIROS = {"BSP", "BAP", "BPM", "BTI", "BAK", "BIMA", "PPKS"}
VALID_CATEGORIES = {"FAS", "AKD", "DSN", "ADM", "KEU", "KMH", "KSJ"}
VALID_PRIORITIES = {"Rendah", "Sedang", "Tinggi"}

def test_validate_all_biro_datasets():
    csv_files = list(BIRO_DIR.glob("dataset_*.csv"))
    assert len(csv_files) == 7, f"Harus ada tepat 7 file dataset biro, ditemukan: {len(csv_files)}"

    total_rows = 0
    for file in csv_files:
        with open(file, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            if file.name in ("dataset_bsp_sarpras.csv", "dataset_bap_akademik.csv", "dataset_bpm_mutudosen.csv", "dataset_bti_teknologi.csv", "dataset_bak_keuangan.csv", "dataset_bima_kemahasiswaan.csv"):
                assert len(rows) >= 4000, f"{file.name} harus memiliki minimal 4000 baris data, ditemukan: {len(rows)}"
            else:
                assert len(rows) >= 30, f"{file.name} harus memiliki minimal 30 baris data, ditemukan: {len(rows)}"

            for row in rows:
                total_rows += 1
                # 1. Validasi Kolom Wajib
                assert row["id"], f"ID kosong di {file.name}"
                assert row["text_raw"], f"text_raw kosong di {row['id']}"
                assert row["text_masked"], f"text_masked kosong di {row['id']}"
                assert row["core_subject"], f"core_subject kosong di {row['id']}"
                assert row["evidence_span"], f"evidence_span kosong di {row['id']}"

                # 2. Validasi Biro & Kategori
                assert row["target_biro"] in VALID_BIROS, f"Biro tidak valid {row['target_biro']} di {row['id']}"
                assert row["topic_category"] in VALID_CATEGORIES, f"Kategori tidak valid {row['topic_category']} di {row['id']}"
                assert row["priority"] in VALID_PRIORITIES, f"Prioritas tidak valid {row['priority']} di {row['id']}"

                # 3. Validasi Evidence Span (harus ada dalam text_raw atau text_masked)
                assert (row["evidence_span"].lower() in row["text_raw"].lower() or 
                        row["evidence_span"].lower() in row["text_masked"].lower()), \
                        f"Evidence span '{row['evidence_span']}' tidak cocok di teks {row['id']}"

                # 4. Validasi entities_json (harus valid JSON)
                entities = json.loads(row["entities_json"])
                assert isinstance(entities, dict), f"entities_json bukan dict di {row['id']}"

    assert total_rows >= 210, f"Total data minimal 210, ditemukan: {total_rows}"
