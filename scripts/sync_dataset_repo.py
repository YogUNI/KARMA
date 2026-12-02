import shutil
import subprocess
import sys
from pathlib import Path
from huggingface_hub import HfApi

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# SCRIPT SINKRONISASI DATASET PUBLIK & GATEWAY SANITASI OTOMATIS (ADR-015)
# Repositori Target:
# 1. Hugging Face Hub: YogaSWD/indonesian-campus-complaints
# 2. GitHub Dataset: YogUNI/indonesian-campus-complaints
# ==============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
HF_REPO_ID = "YogaSWD/indonesian-campus-complaints"
GITHUB_REPO_URL = "https://github.com/YogUNI/indonesian-campus-complaints.git"
PUBLIC_STAGING_DIR = PROJECT_ROOT / "data" / "public_export"

BIRO_DIR = PROJECT_ROOT / "data" / "biro"
DICT_DIR = PROJECT_ROOT / "data" / "dictionaries"


def run_sanitization_gateway():
    """
    Memanggil pipeline sanitasi penuh (ADR-015 Protocol):
    1. Zero Real/Synthetic Names & Zero NIM Digits di text_raw dan text_masked.
    2. Generalisasi entitas institusi UMB -> Universitas / Kampus Indonesia (Opsi B).
    3. Pembangkitan master 44.5K CSV, 80/20 train/val splits, dan leksikon tersanitasi.
    4. Audit kepatuhan privasi otomatis (assert raw_nim == 0, assert umb == 0).
    """
    print("\n[GATEWAY 1/3] Menjalankan Sanitization & Privacy Audit Gateway (ADR-015)...")
    from scripts.sanitize_public_dataset import run_full_sanitization_pipeline
    success = run_full_sanitization_pipeline()
    if not success:
        raise RuntimeError("Sanitization gateway gagal memverifikasi integritas privasi dataset!")
    print(" -> Gateway sanitasi tervalidasi 100% aman untuk rilis publik.")


def prepare_staging_directory():
    """Menyiapkan kelengkapan dokumentasi Dataset Card & JSONL di staging publik."""
    print("\n[GATEWAY 2/3] Menyiapkan Dataset Card dan Metadata Publik (HF & GitHub)...")

    # 1. Salin JSONL SFT Tuning (gemini_train.jsonl & gemini_val.jsonl) jika ada
    staging_jsonl_dir = PUBLIC_STAGING_DIR / "jsonl"
    staging_jsonl_dir.mkdir(parents=True, exist_ok=True)
    jsonl_train_src = PROJECT_ROOT / "data" / "jsonl" / "gemini_train.jsonl"
    jsonl_val_src = PROJECT_ROOT / "data" / "jsonl" / "gemini_val.jsonl"
    if jsonl_train_src.exists():
        shutil.copy2(jsonl_train_src, staging_jsonl_dir / "gemini_train.jsonl")
        shutil.copy2(jsonl_val_src, staging_jsonl_dir / "gemini_val.jsonl")
        print(" -> Copied SFT tuning JSONL datasets (gemini_train.jsonl & gemini_val.jsonl)")

    # 2. Buat Dataset Card (README.md) berstandar internasional jika belum ada
    readme_path = PUBLIC_STAGING_DIR / "README.md"
    if not readme_path.exists() or readme_path.stat().st_size < 1000:
        dataset_card_content = generate_dataset_card()
        with open(readme_path, mode="w", encoding="utf-8") as f:
            f.write(dataset_card_content)
        print(" -> Generated world-class Hugging Face Dataset Card (README.md)")
    else:
        print(" -> Preserved existing publication-grade Dataset Card (README.md)")


def generate_dataset_card():
    """Menghasilkan dokumentasi Dataset Card profesional dalam format YAML + Markdown (Opsi B - Benchmark Nasional Perguruan Tinggi Indonesia)."""
    return """---
language:
- id
license: cc-by-4.0
size_categories:
- 10K<n<100K
task_categories:
- text-classification
- feature-extraction
tags:
- nlp
- indonesian
- campus-complaints
- student-aspirations
- informal-indonesian
- higher-education
- sentiment-analysis
- named-entity-recognition
configs:
- config_name: default
  data_files:
  - split: train
    path: train.csv
  - split: validation
    path: val.csv
---

# 🎓 Indonesian Campus Complaints & Aspirations Corpus (44.5K)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Language: Indonesian](https://img.shields.io/badge/Language-Indonesian-blue.svg)](https://huggingface.co/languages/id)
[![Kaggle Benchmark](https://img.shields.io/badge/Kaggle-Dataset-blue.svg)](https://www.kaggle.com/datasets/yogagustirachmadi/indonesian-campus-complaints)
[![GitHub Repository](https://img.shields.io/badge/GitHub-Dataset%20Repo-black.svg)](https://github.com/YogUNI/indonesian-campus-complaints)

## 📌 Dataset Summary

**Indonesian Campus Complaints & Aspirations Corpus** is a massive, fine-grained, 11-column multi-task benchmark capturing the full linguistic complexity of contemporary informal Indonesian in higher education. 

Originating from research on automated higher-education grievance triage in Indonesia, this corpus provides **37,867 meticulously curated records, verified PII-free by the v2 sanitization gateway (2026-12-01)** covering real-world student interactions across **11 universal university bureaus**: South Jakarta slang (*slang Jaksel / Gen-Z*), SMS/WhatsApp chat abbreviations, QWERTY fat-finger typos, code-switching (*English-Indonesian*), polite formal administrative Indonesian, and academic sarcasm.

---

## 🛡️ Privacy & Sanitization Gateway (ADR-015 Protocol)

This public release adheres strictly to ethical NLP research standards and the Indonesian Personal Data Protection Law (UU PDP No. 27/2022):
- **100% Zero Real/Synthetic PII**: All student names, Student ID Numbers (NIM), and telephone digits are strictly stripped. Complaints flow naturally and informally straight into the issue.
- **Generalized Campus Infrastructure**: Campus entities and digital services are generalized to standard Indonesian university infrastructure (`universitas`, `kampus`, `portal akademik kampus`, `sistem akademik kampus`).
- **Sterilized Sensitive Cases (PPKS)**: Content regarding sexual violence is strictly sterilized to formal procedural reporting inquiries, bystander protection policies, and counseling access. No graphic trauma narratives exist.


---

## 🏗️ Ground Truth Data Annotation Schema (11 Columns)

Each record in the dataset is annotated across 11 standardized ground truth columns:

| Column Name | Type | Description | Example |
|---|---|---|---|
| `id` | String | Unique standard ticket identifier | `BSP-0001` |
| `text_raw` | String | Raw complaint text containing informal vocabulary and synthetic PII | `"Sore min sarpras, ac d d102 mati dr kmrn tlg bgt d bnerin gerah bgt"` |
| `text_masked` | String | Sanitized complaint text with deterministic privacy masking tokens | `"Sore min sarpras, ac d d102 mati dr kmrn tlg bgt d bnerin gerah bgt"` |
| `target_biro` | String | Responsible campus operational unit / bureau | `BSP` (Biro Sarana dan Prasarana) |
| `topic_category` | String | Standard taxonomy category code | `FAS` (Fasilitas & Sarana Prasarana) |
| `core_subject` | String | Synthesized, single-sentence core problem summary | `Pendingin ruangan (AC) di D-102 rusak tidak dingin dan ruangan pengap` |
| `entities_json` | JSON String | Extracted campus entities, buildings, rooms, and issue taxonomy | `{"biro": "BSP", "lokasi_spesifik": "D-102", "jenis_isu": "ac_rusak"}` |
| `evidence_span` | String | Exact verbatim span from the text supporting the classification | `ac bocor` |
| `priority` | String | Actionable triage urgency level | `Tinggi`, `Sedang`, `Rendah` |
| `emotion` | String | Affective emotion / sentiment state of the student | `kecewa`, `frustrasi`, `panik_kesal`, `jijik_kecewa` |
| `linguistic_style` | String | Linguistic register / style category | `slang_jakarta`, `typo_singkatan`, `formal_santun`, `curhat_panjang`, `sarkasme`, `campur_kode` |

---

## 📚 Integrated Authentic Dictionaries (10.372+ Entries)

The dataset is enriched with authentic normalization dictionaries located in the `dictionaries/` folder:
- **`karma_kamus_singkatan_slang.csv`** (10,372 entries): Slang Gen-Z, QWERTY typos, consonant abbreviations, and 740+ bureau-specific authentic phrases.
- **`karma_aturan_pola_normalisasi.csv`** (62 regex rules): Text deformation and vowel-omission normalization rules.
- **`karma_pola_imbuhan_informal.csv`** (498 patterns): Informal affixation patterns (*-in, nge-, di-...-in*).
- **`karma_leksikon_sensitif.csv`** (1,037 entries): Mental health, bullying, and safety lexicon (*Academic Research Only*).

---

## 🚀 Quickstart: Loading the Dataset in Python

You can load this dataset with one line of code using the Hugging Face `datasets` library:

```python
from datasets import load_dataset

# Load full campus complaints dataset
dataset = load_dataset("YogaSWD/indonesian-campus-complaints")

print(dataset["train"][0])
```

---

## 🔒 Ethics, Privacy, and Responsible AI

1. **Zero Real PII**: No real student identities, National Student IDs (NIM), private phone numbers, or actual personal emails exist in this dataset. All personal details are either synthetically generated or deterministic anonymization tokens (`[NAMA]`, `[NIM]`, `[NO_HP]`).
2. **Harm Reduction**: Explicit or graphic descriptions of sexual violence/trauma are strictly excluded. Sensitive cases focus on procedural policy inquiries, counseling access, and institutional support mechanisms.
3. **Research-Only**: This corpus is distributed under the **Creative Commons Attribution 4.0 International (CC-BY-4.0)** license.

---

## ✍️ Citation & Authors

If you use this dataset or the accompanying dictionaries in your research, please cite:

```bibtex
@dataset{karma_indonesian_campus_complaints_2026,
  author    = {Yoga Gusti Rachmadi and Haikal and Lukman},
  title     = {Indonesian Campus Complaints & Aspirations Corpus: A Multi-Label Fine-Grained Benchmark for Informal Indonesian NLP},
  year      = {2026},
  publisher = {Hugging Face},
  institution = {Universitas Mercu Buana (UMB)},
  url       = {https://huggingface.co/datasets/YogaSWD/indonesian-campus-complaints}
}
```
"""


def upload_to_huggingface():
    """Mengunggah folder staging publik langsung ke Hugging Face Hub."""
    print(f"\n[GATEWAY 3a/3] Mengunggah Dataset ke Hugging Face ({HF_REPO_ID})...")

    api = HfApi()
    user = api.whoami()
    print(f" -> Terautentikasi sebagai: {user['name']} ({user.get('email', '')})")

    api.upload_folder(
        folder_path=str(PUBLIC_STAGING_DIR),
        repo_id=HF_REPO_ID,
        repo_type="dataset",
        commit_message="chore(dataset): v2 sanitized export - 37.867 baris, tanpa split test, 0 PII (diverifikasi 2026-12-01)",
        # WAJIB: hapus berkas lama di repo HF yang tidak ada lagi di staging,
        # terutama indonesian_campus_complaints_44k.csv yang memuat 44 nama.
        delete_patterns="*",
        ignore_patterns=[".git", ".git/**", ".git*"],
    )
    print(f" -> [OK] Berhasil disinkronkan ke Hugging Face: https://huggingface.co/datasets/{HF_REPO_ID}")


def upload_to_github():
    """Mengunggah folder staging publik langsung ke GitHub Repository."""
    print(f"\n[GATEWAY 3b/3] Mengunggah Dataset ke GitHub ({GITHUB_REPO_URL})...")

    git_dir = PUBLIC_STAGING_DIR / ".git"
    if not git_dir.exists():
        subprocess.run(["git", "init"], cwd=PUBLIC_STAGING_DIR, check=True)
        subprocess.run(["git", "branch", "-M", "main"], cwd=PUBLIC_STAGING_DIR, check=True)
        subprocess.run(["git", "remote", "add", "origin", GITHUB_REPO_URL], cwd=PUBLIC_STAGING_DIR, check=True)

    subprocess.run(["git", "add", "."], cwd=PUBLIC_STAGING_DIR, check=True)

    diff_check = subprocess.run(["git", "status", "--porcelain"], cwd=PUBLIC_STAGING_DIR, capture_output=True, text=True)
    if diff_check.stdout.strip():
        subprocess.run(
            ["git", "commit", "-m", "feat(dataset): v2 sanitized export (37.867 baris, tanpa split test)"],
            cwd=PUBLIC_STAGING_DIR,
            check=True,
        )
        # `credential.helper=` mengosongkan helper sistem (helper-selector) yang
        # menggantung tanpa TTY, lalu pakai manager secara eksplisit.
        subprocess.run(
            ["git", "-c", "credential.helper=", "-c", "credential.helper=manager", "push", "origin", "main"],
            cwd=PUBLIC_STAGING_DIR,
            check=True,
        )
        print(" -> [OK] Berhasil disinkronkan ke GitHub: https://github.com/YogUNI/indonesian-campus-complaints")
    else:
        print(" -> [OK] GitHub repository sudah up to date.")


def main():
    try:
        # URUTAN PENTING (E-06): prepare menyalin JSONL MENTAH dari data/jsonl/ ke
        # staging, jadi sanitasi WAJIB dijalankan SESUDAHNYA agar hasil salinan
        # ikut dibersihkan (kalau dibalik, JSONL ber-[NAMA]/[NIM] akan terbit).
        prepare_staging_directory()
        run_sanitization_gateway()
        upload_to_huggingface()
        upload_to_github()

        print("\n" + "=" * 70)
        print("🚀 [SUKSES TOTAL] Dataset berhasil disinkronkan ke 2 Repositori Publik!")
        print(f"1. Hugging Face: https://huggingface.co/datasets/{HF_REPO_ID}")
        print("2. GitHub Repo : https://github.com/YogUNI/indonesian-campus-complaints")
        print("=" * 70 + "\n")
    except Exception as e:
        print(f"\n[ERROR] Gagal melakukan sinkronisasi dataset: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
