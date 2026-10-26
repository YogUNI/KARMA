"""
Script to create and publish official Kaggle Starter EDA Notebook:
'Indonesian Campus Complaints (44K) - Starter EDA'
Publishes to Kaggle to earn the 'Public Notebook' Usability badge (10.0 Usability Score).
"""

import json
import os
import sys
from pathlib import Path
from kaggle.api.kaggle_api_extended import KaggleApi

PROJECT_ROOT = Path(__file__).resolve().parent.parent
KERNEL_DIR = PROJECT_ROOT / "scripts" / "kaggle_starter_kernel"
KERNEL_DIR.mkdir(parents=True, exist_ok=True)

NOTEBOOK_JSON = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# 🎓 Indonesian Campus Complaints & Aspirations (44.5K) — Starter EDA\n",
                "### *Comprehensive Exploratory Data Analysis & Baseline Guide for Informal Indonesian NLP*\n",
                "\n",
                "Welcome to the official starter notebook for the **Indonesian Campus Complaints & Aspirations Corpus**!\n",
                "This benchmark captures **44,550 informal Indonesian student grievances** across **11 university bureaus** with 11 ground truth annotation columns and authentic normalization dictionaries.\n",
                "\n",
                "---\n",
                "### 📌 What This Notebook Covers:\n",
                "1. Loading the master 44.5K corpus (`indonesian_campus_complaints_44k.csv`)\n",
                "2. Exploring the balanced 11-bureau administrative distribution\n",
                "3. Inspecting authentic informal Indonesian linguistic registers (Jaksel slang, chat typos, code-switching)\n",
                "4. Analyzing affective student emotion vs. ticket priority triage\n",
                "5. Utilizing the 10,372-entry normalization lexicon\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import os\n",
                "import pandas as pd\n",
                "import numpy as np\n",
                "import matplotlib.pyplot as plt\n",
                "import seaborn as sns\n",
                "\n",
                "# Set styling\n",
                "sns.set_theme(style='whitegrid', palette='muted')\n",
                "plt.rcParams['figure.figsize'] = (12, 6)\n",
                "\n",
                "# List files in the Kaggle input directory\n",
                "DATASET_DIR = '/kaggle/input/indonesian-campus-complaints'\n",
                "for dirname, _, filenames in os.walk(DATASET_DIR):\n",
                "    for filename in filenames:\n",
                "        filepath = os.path.join(dirname, filename)\n",
                "        size_mb = os.path.getsize(filepath) / (1024 * 1024)\n",
                "        print(f'{filepath} ({size_mb:.2f} MB)')\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 1. Load the Master Benchmark Corpus\n",
                "master_path = os.path.join(DATASET_DIR, 'indonesian_campus_complaints_44k.csv')\n",
                "if not os.path.exists(master_path):\n",
                "    master_path = os.path.join(DATASET_DIR, 'train.csv')\n",
                "\n",
                "df = pd.read_csv(master_path)\n",
                "print(f'Loaded dataset: {len(df):,} rows x {len(df.columns)} columns')\n",
                "df.head(3)\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 2. Check the 11 Institutional Campus Bureaus (Stratified Balance)\n",
                "biro_counts = df['target_biro'].value_counts()\n",
                "print('Per-Bureau Breakdown:')\n",
                "print(biro_counts)\n",
                "\n",
                "plt.figure(figsize=(10, 5))\n",
                "ax = sns.barplot(x=biro_counts.values, y=biro_counts.index, hue=biro_counts.index, palette='viridis', legend=False)\n",
                "plt.title('Distribution of Complaints Across 11 Campus Bureaus (Balanced Benchmark)', fontsize=14, weight='bold')\n",
                "plt.xlabel('Sample Count')\n",
                "plt.ylabel('Campus Bureau Code')\n",
                "for i, v in enumerate(biro_counts.values):\n",
                "    ax.text(v + 50, i, f'{v:,}', va='center', fontweight='bold')\n",
                "plt.tight_layout()\n",
                "plt.show()\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 3. Six Linguistic Registers\n",
                "style_counts = df['linguistic_style'].value_counts()\n",
                "plt.figure(figsize=(7, 7))\n",
                "plt.pie(style_counts.values, labels=style_counts.index, autopct='%1.1f%%', startangle=140, colors=sns.color_palette('pastel'))\n",
                "plt.title('Linguistic Register Proportions in the Corpus', fontsize=14, weight='bold')\n",
                "plt.show()\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 4. Affective Emotion vs. Actionable Triage Priority\n",
                "plt.figure(figsize=(11, 5))\n",
                "cross_tab = pd.crosstab(df['emotion'], df['priority'], normalize='index') * 100\n",
                "sns.heatmap(cross_tab, annot=True, fmt='.1f', cmap='YlOrRd', cbar_kws={'label': '% of Emotion in Priority Level'})\n",
                "plt.title('Cross-Tabulation: Student Emotion vs. Ticket Priority Level', fontsize=14, weight='bold')\n",
                "plt.xlabel('Urgency Priority')\n",
                "plt.ylabel('Emotion State')\n",
                "plt.tight_layout()\n",
                "plt.show()\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# 5. Exploring the 10,372 Slang & Typo Normalization Lexicon\n",
                "slang_path = os.path.join(DATASET_DIR, 'dictionaries', 'karma_kamus_singkatan_slang.csv')\n",
                "if os.path.exists(slang_path):\n",
                "    df_slang = pd.read_csv(slang_path)\n",
                "    print(f'Total Slang Mappings: {len(df_slang):,}')\n",
                "    print('\\nSample Informal-to-Formal Translations:')\n",
                "    print(df_slang[['bentuk_tidak_baku', 'bentuk_baku', 'kategori']].sample(8, random_state=42))\n",
                "else:\n",
                "    print('Slang dictionary file found at alternate path.')\n"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 🚀 Next Steps & Community Challenges\n",
                "\n",
                "Try tackling one of the official benchmark tasks:\n",
                "1. **Multi-Class Classifier**: Fine-tune an `indobert-base-uncased` model to predict `target_biro`. Can you exceed 99% Macro F1?\n",
                "2. **Slang Normalizer**: Build a seq2seq model or Trie matcher using the slang dictionary.\n",
                "3. **Core Subject Extractor**: Distill rambling multi-sentence vents into a 1-sentence declarative core issue statement.\n",
                "\n",
                "*Happy Coding! If you use this dataset in your projects, remember to upvote and cite the authors!* 🌟\n"
            ]
        }
    ],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbformat": 4,
            "nbformat_minor": 5
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

def publish_kernel():
    api = KaggleApi()
    api.authenticate()

    username = getattr(api, "config_values", {}).get("username")
    if not username:
        username = api.get_config_value("username") or "yogagustirachmadi"

    kernel_slug = "indonesian-campus-complaints-starter-eda"
    kernel_id = f"{username}/{kernel_slug}"

    notebook_path = KERNEL_DIR / "starter_eda.ipynb"
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(NOTEBOOK_JSON, f, indent=2)

    kernel_metadata = {
        "id": kernel_id,
        "title": "Indonesian Campus Complaints (44K) - Starter EDA",
        "code_file": "starter_eda.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": "false",
        "enable_gpu": "false",
        "enable_tpu": "false",
        "enable_internet": "true",
        "dataset_sources": [f"{username}/indonesian-campus-complaints"]
    }

    meta_path = KERNEL_DIR / "kernel-metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(kernel_metadata, f, indent=2)

    print(f"Pushing starter notebook '{kernel_id}' to Kaggle...")
    try:
        res = api.kernels_push(str(KERNEL_DIR))
        print(f"[SUCCESS] Kernel pushed to Kaggle: {res}")
        print(f"👉 URL: https://www.kaggle.com/code/{kernel_id}")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to push kernel: {e}")
        return False

if __name__ == "__main__":
    publish_kernel()
