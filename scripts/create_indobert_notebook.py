"""
Script Pembangkit Notebook Pelatihan GPU Lokal IndoBERT (Step 2.3).
Menghasilkan notebooks/indobert_local_gpu.ipynb dengan struktur cell yang valid dan lengkap.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
NOTEBOOK_FILE = NOTEBOOKS_DIR / "indobert_local_gpu.ipynb"

def create_notebook():
    cells = []
    
    # -------------------------------------------------------------
    # Cell 1: Markdown Header & Context
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# 🎓 Proyek KARMA: Fine-Tuning IndoBERT Base pada Dedicated GPU Lokal\n",
            "\n",
            "> **Platform Keluhan Akademik dan Respons Mahasiswa Otomatis (KARMA) — Universitas Mercu Buana (UMB)**  \n",
            "> **Mata Kuliah:** Natural Language Processing (NLP) | **Target Rilis:** Desember 2026  \n",
            "> **Tim Pengembang:** Yoga (Fullstack Lead), Haikal (Data & ML Engineer), Lukman (NLP/Platform Engineer)  \n",
            "\n",
            "---\n",
            "\n",
            "### 📌 Latar Belakang & Ketetapan Arsitektur (ADR-016 & ADR-017)\n",
            "Notebook ini dirancang untuk melakukan **Supervised Fine-Tuning (SFT)** model deep learning **IndoBERT** (`indobenchmark/indobert-base-p1`) secara mandiri pada hardware lokal developer via **Antigravity IDE**:\n",
            "- **Dedicated GPU:** NVIDIA GeForce RTX 4060 Laptop GPU (8GB GDDR6 VRAM, Arsitektur Ada Lovelace, Tensor Cores Generasi ke-4, CUDA 12.8).\n",
            "- **Prosesor (CPU):** 12th Gen Intel Core i7-12650H (10 Cores, 16 Threads).\n",
            "- **Optimasi:** Mixed Precision `fp16=True` untuk efisiensi komputasi VRAM dan akselerasi pelatihan.\n",
            "- **Integritas Data Uji (Aturan Wajib #1):** Notebook ini strictly HANYA memuat `train.csv` (31.185 baris) dan `val.csv` (6.682 baris). Data uji `test_locked/test.csv` tetap terkunci kriptografis SHA-256.\n",
            "\n",
            "### 🎯 Tujuan Utama\n",
            "Membangun model klasifikasi deep learning lokal mandiri yang mampu mengenali dan mendisposisikan teks keluhan mahasiswa kampus UMB ke dalam **11 Biro Resmi UMB** secara akurat, tahan terhadap variasi bahasa informal (*slang*, *typo*, *santun*, *curhat*, *sarkasme*, *campur kode*), dan memiliki latensi inferensi cepat (< 10 ms)."
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 2: Hardware Diagnostics (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 1: Verifikasi Hardware & Akselerasi GPU (CUDA)\n",
            "import os\n",
            "import sys\n",
            "import torch\n",
            "import transformers\n",
            "import accelerate\n",
            "\n",
            "print(\"=\"*70)\n",
            "print(\"🔍 DIAGNOSTIK LINGKUNGAN HARDWARE & LIBRARY DEEP LEARNING\")\n",
            "print(\"=\"*70)\n",
            "print(f\"Python Version       : {sys.version.split()[0]}\")\n",
            "print(f\"PyTorch Version      : {torch.__version__}\")\n",
            "print(f\"Transformers Version : {transformers.__version__}\")\n",
            "print(f\"Accelerate Version   : {accelerate.__version__}\")\n",
            "\n",
            "is_cuda = torch.cuda.is_available()\n",
            "print(f\"CUDA Tersedia        : {is_cuda}\")\n",
            "\n",
            "if is_cuda:\n",
            "    device_name = torch.cuda.get_device_name(0)\n",
            "    vram_bytes = torch.cuda.get_device_properties(0).total_memory\n",
            "    vram_gb = vram_bytes / (1024**3)\n",
            "    print(f\"Active GPU Device    : {device_name}\")\n",
            "    print(f\"Dedicated VRAM       : {vram_gb:.2f} GB GDDR6\")\n",
            "    print(f\"CUDA Capability      : {torch.cuda.get_device_capability(0)}\")\n",
            "    torch.cuda.empty_cache()\n",
            "    print(\"Status Akselerasi    : ✅ SIAP TRAINING DENGAN MIXED PRECISION FP16 (RTX 4060)\")\n",
            "else:\n",
            "    print(\"Status Akselerasi    : ⚠️ CUDA TIDAK TERDETEKSI, AKAN MENGGUNAKAN CPU\")\n",
            "print(\"=\"*70)"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 3: Hyperparameter & Seed Setup (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 2: Konfigurasi Hyperparameter & Seed Reproducibility\n",
            "import random\n",
            "import numpy as np\n",
            "from pathlib import Path\n",
            "from transformers import set_seed\n",
            "\n",
            "SEED = 42\n",
            "set_seed(SEED)\n",
            "random.seed(SEED)\n",
            "np.random.seed(SEED)\n",
            "torch.manual_seed(SEED)\n",
            "if torch.cuda.is_available():\n",
            "    torch.cuda.manual_seed_all(SEED)\n",
            "\n",
            "# Hyperparameter Pelatihan Lokal\n",
            "MODEL_NAME = \"indobenchmark/indobert-base-p1\"\n",
            "BATCH_SIZE = 32          # 32 sangat optimal dan lega untuk VRAM 8GB RTX 4060\n",
            "EPOCHS = 4              # 4 epoch adalah golden standard untuk fine-tuning BERT\n",
            "LEARNING_RATE = 2e-5    # Standar laju pembelajaran AdamW untuk BERT\n",
            "MAX_LENGTH = 128        # Mencakup 98% panjang teks keluhan mahasiswa UMB\n",
            "WEIGHT_DECAY = 0.01     # Regularisasi untuk mencegah memorisasi kaku\n",
            "WARMUP_RATIO = 0.1      # 10% step awal untuk pemanasan gradien\n",
            "\n",
            "# Direktori Data & Output (Otomatis Mendeteksi Root Proyek)\n",
            "if Path(\"data/splits/train.csv\").exists():\n",
            "    BASE_DIR = Path(\".\").resolve()\n",
            "elif Path(\"../data/splits/train.csv\").exists():\n",
            "    BASE_DIR = Path(\"..\").resolve()\n",
            "else:\n",
            "    BASE_DIR = Path.cwd()\n",
            "TRAIN_CSV = BASE_DIR / \"data\" / \"splits\" / \"train.csv\"\n",
            "VAL_CSV = BASE_DIR / \"data\" / \"splits\" / \"val.csv\"\n",
            "WEIGHTS_DIR = BASE_DIR / \"ml\" / \"indobert\" / \"weights\" / \"best_model\"\n",
            "RESULTS_DIR = BASE_DIR / \"experiments\" / \"results\"\n",
            "\n",
            "WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)\n",
            "RESULTS_DIR.mkdir(parents=True, exist_ok=True)\n",
            "\n",
            "print(f\"[*] Base Checkpoint : {MODEL_NAME}\")\n",
            "print(f\"[*] Epochs          : {EPOCHS}\")\n",
            "print(f\"[*] Batch Size      : {BATCH_SIZE}\")\n",
            "print(f\"[*] Learning Rate   : {LEARNING_RATE}\")\n",
            "print(f\"[*] Max Length      : {MAX_LENGTH}\")\n",
            "print(f\"[*] Seed            : {SEED}\")\n",
            "print(f\"[*] Save Weights to : {WEIGHTS_DIR}\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 4: Load & Audit Dataset (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 3: Memuat dan Memverifikasi Dataset Masif 11 Biro UMB\n",
            "import pandas as pd\n",
            "\n",
            "# 11 Biro Resmi UMB\n",
            "OFFICIAL_BIROS = [\n",
            "    \"BAK\", \"BAP\", \"BIMA\", \"BKP\", \"BPM\", \"BSP\", \n",
            "    \"BTI\", \"HUMAS\", \"PERPUS\", \"PPKS\", \"ULT\"\n",
            "]\n",
            "\n",
            "print(f\"[*] Membaca Train set: {TRAIN_CSV}\")\n",
            "df_train = pd.read_csv(TRAIN_CSV)\n",
            "print(f\"[*] Membaca Val set  : {VAL_CSV}\")\n",
            "df_val = pd.read_csv(VAL_CSV)\n",
            "\n",
            "# Filter hanya biro resmi dan teks tersamar (Aturan Wajib #4)\n",
            "df_train = df_train.dropna(subset=[\"text_masked\", \"target_biro\"])\n",
            "df_val = df_val.dropna(subset=[\"text_masked\", \"target_biro\"])\n",
            "df_train = df_train[df_train[\"target_biro\"].isin(OFFICIAL_BIROS)]\n",
            "df_val = df_val[df_val[\"target_biro\"].isin(OFFICIAL_BIROS)]\n",
            "\n",
            "print(f\"\\n📊 DISTRIBUSI DATASET RESMI:\")\n",
            "print(f\"  - Total Baris Latih (Train Set)     : {len(df_train):,} baris\")\n",
            "print(f\"  - Total Baris Validasi (Val Set)    : {len(df_val):,} baris\")\n",
            "print(f\"  - Jumlah Kelas Disposisi Biro       : {len(OFFICIAL_BIROS)} Biro\")\n",
            "\n",
            "# Pemetaan Dua Arah: Biro <-> ID Integer (0-10)\n",
            "label2id = {biro: idx for idx, biro in enumerate(sorted(OFFICIAL_BIROS))}\n",
            "id2label = {idx: biro for biro, idx in label2id.items()}\n",
            "\n",
            "print(\"\\nPemetaan Kelas:\")\n",
            "for biro, idx in label2id.items():\n",
            "    train_count = (df_train['target_biro'] == biro).sum()\n",
            "    val_count = (df_val['target_biro'] == biro).sum()\n",
            "    print(f\"  ID {idx:2d} -> `{biro:6s}`: Train={train_count:,} baris, Val={val_count} baris\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 5: Tokenizer & PyTorch Dataset (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 4: Tokenizer & PyTorch Dataset Class\n",
            "from transformers import AutoTokenizer\n",
            "from torch.utils.data import Dataset\n",
            "\n",
            "print(f\"[*] Menginisialisasi Tokenizer dari: {MODEL_NAME}...\")\n",
            "tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)\n",
            "print(f\"    - Ukuran Kosakata Tokenizer: {tokenizer.vocab_size:,} token\")\n",
            "\n",
            "class KarmaIndoBertDataset(Dataset):\n",
            "    \"\"\"PyTorch Dataset untuk tokenisasi dinamis teks keluhan UMB.\"\"\"\n",
            "    def __init__(self, texts, labels, tokenizer, max_length=128):\n",
            "        self.texts = list(texts)\n",
            "        self.labels = list(labels)\n",
            "        self.tokenizer = tokenizer\n",
            "        self.max_length = max_length\n",
            "\n",
            "    def __len__(self):\n",
            "        return len(self.texts)\n",
            "\n",
            "    def __getitem__(self, idx):\n",
            "        text = str(self.texts[idx])\n",
            "        encoding = self.tokenizer(\n",
            "            text,\n",
            "            truncation=True,\n",
            "            padding=\"max_length\",\n",
            "            max_length=self.max_length,\n",
            "            return_tensors=\"pt\"\n",
            "        )\n",
            "        item = {key: val.squeeze(0) for key, val in encoding.items()}\n",
            "        if self.labels is not None:\n",
            "            item[\"labels\"] = torch.tensor(self.labels[idx], dtype=torch.long)\n",
            "        return item\n",
            "\n",
            "# Siapkan Dataset\n",
            "train_texts = df_train[\"text_masked\"].tolist()\n",
            "train_labels = [label2id[b] for b in df_train[\"target_biro\"]]\n",
            "val_texts = df_val[\"text_masked\"].tolist()\n",
            "val_labels = [label2id[b] for b in df_val[\"target_biro\"]]\n",
            "\n",
            "train_dataset = KarmaIndoBertDataset(train_texts, train_labels, tokenizer, max_length=MAX_LENGTH)\n",
            "val_dataset = KarmaIndoBertDataset(val_texts, val_labels, tokenizer, max_length=MAX_LENGTH)\n",
            "print(f\"[+] Dataset PyTorch berhasil disiapkan: {len(train_dataset):,} sampel train, {len(val_dataset):,} sampel val.\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 6: Model Architecture Initialization (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 5: Inisialisasi Model IndoBERT dengan Kepala 11 Kelas Disposisi\n",
            "from transformers import AutoModelForSequenceClassification\n",
            "\n",
            "print(f\"[*] Memuat bobot pretrained {MODEL_NAME}...\")\n",
            "model = AutoModelForSequenceClassification.from_pretrained(\n",
            "    MODEL_NAME,\n",
            "    num_labels=len(OFFICIAL_BIROS),\n",
            "    id2label=id2label,\n",
            "    label2id=label2id,\n",
            "    ignore_mismatched_sizes=True\n",
            ")\n",
            "\n",
            "# Kunci metadata konfigurasi\n",
            "model.config.num_labels = len(OFFICIAL_BIROS)\n",
            "model.config.id2label = id2label\n",
            "model.config.label2id = label2id\n",
            "\n",
            "total_params = sum(p.numel() for p in model.parameters())\n",
            "trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)\n",
            "print(f\"[+] Model berhasil diinisialisasi!\")\n",
            "print(f\"    - Total Parameter Model    : {total_params:,} (~{total_params/1e6:.1f} Juta)\")\n",
            "print(f\"    - Parameter yang Dilatih   : {trainable_params:,}\")\n",
            "print(f\"    - Arsitektur Output Layer  : Linear(in_features=768, out_features=11)\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 7: Compute Metrics (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 6: Fungsi Evaluasi Metrik Ilmiah (Compute Metrics)\n",
            "from sklearn.metrics import accuracy_score, precision_recall_fscore_support\n",
            "\n",
            "def compute_metrics(eval_pred):\n",
            "    \"\"\"Menghitung metrik validasi di setiap akhir epoch.\"\"\"\n",
            "    logits, labels = eval_pred\n",
            "    preds = np.argmax(logits, axis=1)\n",
            "    \n",
            "    acc = accuracy_score(labels, preds)\n",
            "    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(\n",
            "        labels, preds, average=\"macro\", zero_division=0\n",
            "    )\n",
            "    p_weight, r_weight, f1_weight, _ = precision_recall_fscore_support(\n",
            "        labels, preds, average=\"weighted\", zero_division=0\n",
            "    )\n",
            "    \n",
            "    return {\n",
            "        \"accuracy\": float(acc),\n",
            "        \"macro_f1\": float(f1_macro),\n",
            "        \"macro_precision\": float(p_macro),\n",
            "        \"macro_recall\": float(r_macro),\n",
            "        \"weighted_f1\": float(f1_weight)\n",
            "    }\n",
            "\n",
            "print(\"[+] Fungsi compute_metrics siap (mengevaluasi Accuracy, Macro-F1, Precision, Recall).\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 8: TrainingArguments & Trainer Setup (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 7: Konfigurasi TrainingArguments & Inisialisasi Trainer\n",
            "from transformers import Trainer, TrainingArguments, EarlyStoppingCallback\n",
            "\n",
            "total_steps = (len(train_dataset) // BATCH_SIZE) * EPOCHS\n",
            "warmup_steps = max(10, int(total_steps * WARMUP_RATIO))\n",
            "checkpoints_tmp = BASE_DIR / \"ml\" / \"indobert\" / \"weights\" / \"checkpoints_tmp\"\n",
            "\n",
            "training_args = TrainingArguments(\n",
            "    output_dir=str(checkpoints_tmp),\n",
            "    eval_strategy=\"epoch\",\n",
            "    save_strategy=\"epoch\",\n",
            "    learning_rate=LEARNING_RATE,\n",
            "    per_device_train_batch_size=BATCH_SIZE,\n",
            "    per_device_eval_batch_size=BATCH_SIZE * 2,\n",
            "    num_train_epochs=EPOCHS,\n",
            "    weight_decay=WEIGHT_DECAY,\n",
            "    warmup_steps=warmup_steps,\n",
            "    load_best_model_at_end=True,\n",
            "    metric_for_best_model=\"macro_f1\",\n",
            "    greater_is_better=True,\n",
            "    logging_steps=max(10, len(train_dataset) // (BATCH_SIZE * 4)),\n",
            "    save_total_limit=1,\n",
            "    fp16=torch.cuda.is_available(),   # Mixed precision FP16 aktif di GPU RTX 4060\n",
            "    seed=SEED,\n",
            "    report_to=\"none\"\n",
            ")\n",
            "\n",
            "trainer = Trainer(\n",
            "    model=model,\n",
            "    args=training_args,\n",
            "    train_dataset=train_dataset,\n",
            "    eval_dataset=val_dataset,\n",
            "    compute_metrics=compute_metrics,\n",
            "    callbacks=[EarlyStoppingCallback(early_stopping_patience=2)]\n",
            ")\n",
            "\n",
            "print(\"[+] Hugging Face Trainer berhasil dikonfigurasi dengan Early Stopping (patience=2).\")\n",
            "print(f\"    - Total Training Steps : {total_steps:,} steps\")\n",
            "print(f\"    - Warmup Steps         : {warmup_steps:,} steps\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 9: Execute Training (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 8: Eksekusi Pelatihan Fine-Tuning pada GPU Lokal\n",
            "import time\n",
            "\n",
            "print(\"=\"*70)\n",
            "print(f\"🔥 MEMULAI FINE-TUNING INDOBERT ({EPOCHS} EPOCHS) PADA GPU RTX 4060...\")\n",
            "print(\"=\"*70)\n",
            "\n",
            "start_time = time.time()\n",
            "train_output = trainer.train()\n",
            "training_time = time.time() - start_time\n",
            "\n",
            "print(\"\\n\" + \"=\"*70)\n",
            "print(f\"🎉 PELATIHAN SELESAI TUNTAS DALAM {training_time:.2f} DETIK ({training_time/60:.2f} MENIT)!\")\n",
            "print(f\"Total Flops / Throughput : {train_output.metrics.get('train_samples_per_second', 0):.2f} sampel/detik\")\n",
            "print(\"=\"*70)"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 10: Training Curves Visualization (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 9: Visualisasi Kurva Loss & Macro-F1 Per Epoch\n",
            "import matplotlib.pyplot as plt\n",
            "\n",
            "history = trainer.state.log_history\n",
            "epochs_logged = []\n",
            "train_losses = []\n",
            "val_losses = []\n",
            "val_macro_f1s = []\n",
            "val_accuracies = []\n",
            "\n",
            "for entry in history:\n",
            "    if 'loss' in entry and 'epoch' in entry:\n",
            "        epochs_logged.append(entry['epoch'])\n",
            "        train_losses.append(entry['loss'])\n",
            "    if 'eval_macro_f1' in entry:\n",
            "        val_macro_f1s.append(entry['eval_macro_f1'])\n",
            "        val_losses.append(entry['eval_loss'])\n",
            "        val_accuracies.append(entry['eval_accuracy'])\n",
            "\n",
            "fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n",
            "\n",
            "# Subplot 1: Loss Curve\n",
            "if len(val_losses) > 0:\n",
            "    axes[0].plot(range(1, len(val_losses) + 1), val_losses, marker='o', color='#e74c3c', label='Validation Loss')\n",
            "axes[0].set_title(\"Kurva Loss Pelatihan IndoBERT\", fontsize=13, fontweight='bold')\n",
            "axes[0].set_xlabel(\"Epoch\")\n",
            "axes[0].set_ylabel(\"Cross-Entropy Loss\")\n",
            "axes[0].grid(True, linestyle='--', alpha=0.6)\n",
            "axes[0].legend()\n",
            "\n",
            "# Subplot 2: Macro-F1 & Accuracy\n",
            "if len(val_macro_f1s) > 0:\n",
            "    axes[1].plot(range(1, len(val_macro_f1s) + 1), [f * 100 for f in val_macro_f1s], marker='s', color='#2ecc71', label='Validation Macro-F1 (%)')\n",
            "    axes[1].plot(range(1, len(val_accuracies) + 1), [a * 100 for a in val_accuracies], marker='^', color='#3498db', label='Validation Accuracy (%)')\n",
            "axes[1].set_title(\"Kurva Performa Validasi (Macro-F1 & Akurasi)\", fontsize=13, fontweight='bold')\n",
            "axes[1].set_xlabel(\"Epoch\")\n",
            "axes[1].set_ylabel(\"Skor (%)\")\n",
            "axes[1].grid(True, linestyle='--', alpha=0.6)\n",
            "axes[1].legend()\n",
            "\n",
            "plt.tight_layout()\n",
            "plt.show()"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 11: Confusion Matrix & Breakdown per Style (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 10: Evaluasi Mendalam & Plot Confusion Matrix 11x11\n",
            "from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, classification_report\n",
            "\n",
            "print(\"[*] Mengevaluasi model terbaik pada 6.682 sampel Validation Set...\")\n",
            "predictions_out = trainer.predict(val_dataset)\n",
            "preds = np.argmax(predictions_out.predictions, axis=1)\n",
            "y_true = predictions_out.label_ids\n",
            "\n",
            "target_names = [id2label[i] for i in range(len(OFFICIAL_BIROS))]\n",
            "print(\"\\nClassification Report Resmi:\")\n",
            "print(classification_report(y_true, preds, target_names=target_names, digits=4))\n",
            "\n",
            "# Plot Confusion Matrix 11x11\n",
            "cm = confusion_matrix(y_true, preds)\n",
            "fig, ax = plt.subplots(figsize=(10, 8))\n",
            "disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=target_names)\n",
            "disp.plot(ax=ax, cmap=\"Blues\", values_format='d', colorbar=True)\n",
            "plt.title(\"Confusion Matrix 11 Biro UMB (IndoBERT Validation Set)\", fontsize=14, fontweight='bold')\n",
            "plt.xticks(rotation=45)\n",
            "plt.tight_layout()\n",
            "plt.show()"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 12: Save Model Artifacts (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 11: Ekspor Bobot Model & Pencatatan Hasil Resmi\n",
            "import json\n",
            "\n",
            "print(f\"[*] Menyimpan checkpoint bobot terbaik ke: {WEIGHTS_DIR}...\")\n",
            "trainer.save_model(str(WEIGHTS_DIR))\n",
            "tokenizer.save_pretrained(str(WEIGHTS_DIR))\n",
            "\n",
            "# Simpan pemetaan kelas\n",
            "with open(WEIGHTS_DIR / \"label2id.json\", \"w\", encoding=\"utf-8\") as f:\n",
            "    json.dump(label2id, f, indent=2)\n",
            "with open(WEIGHTS_DIR / \"id2label.json\", \"w\", encoding=\"utf-8\") as f:\n",
            "    json.dump(id2label, f, indent=2)\n",
            "\n",
            "print(\"[+] Berkas model berhasil disimpan:\")\n",
            "for f in WEIGHTS_DIR.iterdir():\n",
            "    size_mb = f.stat().st_size / (1024**2)\n",
            "    print(f\"    - {f.name:25s} : {size_mb:.2f} MB\")"
        ]
    })
    
    # -------------------------------------------------------------
    # Cell 13: Live Interactive Demo Playground (Code)
    # -------------------------------------------------------------
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# Cell 12: Playground Inferensi Interaktif Cepat (Live Test Keluhan Baru)\n",
            "import torch.nn.functional as F\n",
            "\n",
            "def predict_complaint(text, top_k=3):\n",
            "    \"\"\"Prediksi disposisi keluhan secara real-time pada GPU RTX 4060.\"\"\"\n",
            "    t0 = time.time()\n",
            "    inputs = tokenizer(text, return_tensors=\"pt\", truncation=True, max_length=128)\n",
            "    if torch.cuda.is_available():\n",
            "        inputs = {k: v.cuda() for k, v in inputs.items()}\n",
            "        model.cuda()\n",
            "        \n",
            "    model.eval()\n",
            "    with torch.no_grad():\n",
            "        outputs = model(**inputs)\n",
            "        probs = F.softmax(outputs.logits, dim=-1)[0]\n",
            "        \n",
            "    top_probs, top_indices = torch.topk(probs, top_k)\n",
            "    latency = (time.time() - t0) * 1000\n",
            "    \n",
            "    results = []\n",
            "    for p, idx in zip(top_probs, top_indices):\n",
            "        results.append({\"biro\": id2label[idx.item()], \"confidence\": p.item()})\n",
            "        \n",
            "    return results, latency\n",
            "\n",
            "# Uji Sampel Multi-Gaya Bahasa Mahasiswa UMB\n",
            "test_prompts = [\n",
            "    (\"Slang Jaksel\", \"Jujurly ac di d302 mati total gerah parah bgt min tolong bgt difix secepatnya\"),\n",
            "    (\"Typo WA\", \"min bap tlg bgt nilai krs semester 4 gw ilang dr khs sia padahal udh ikut uas\"),\n",
            "    (\"Formal Santun\", \"Selamat pagi Bapak/Ibu, mohon informasi terkait prosedur legalisir ijazah dan transkrip nilai di ULT Gedung D.\"),\n",
            "    (\"Curhat Emosional\", \"Gue udah bayar spp cicilan 2 via virtual account bank bca tapi di portal bak masih ketulis belum lunas, panik bgt mau sidang skripsi minggu depan\")\n",
            "]\n",
            "\n",
            "print(\"=\"*70)\n",
            "print(\"⚡ UJI INFERENSI NYATA MODEL INDOBERT (BERBAGAI RAGAM BAHASA)\")\n",
            "print(\"=\"*70)\n",
            "for style, text in test_prompts:\n",
            "    res, lat = predict_complaint(text)\n",
            "    print(f\"\\n[Gaya: {style}]\")\n",
            "    print(f\"Teks: '{text}'\")\n",
            "    print(f\"Disposisi Utama: {res[0]['biro']} (Confidence: {res[0]['confidence']*100:.2f}%, Latensi: {lat:.2f} ms)\")\n",
            "    print(f\"Top 3: {', '.join([f'{r[\"biro\"]} ({r[\"confidence\"]*100:.1f}%)' for r in res])}\")"
        ]
    })
    
    notebook_dict = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.13.5"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }
    
    with open(NOTEBOOK_FILE, "w", encoding="utf-8") as f:
        json.dump(notebook_dict, f, indent=2, ensure_ascii=False)
        
    print(f"[SUCCESS] Notebook berhasil dibuat: {NOTEBOOK_FILE}")
    print(f"Total cell: {len(cells)} (1 Markdown Header + 12 Code Cells)")

if __name__ == "__main__":
    create_notebook()
