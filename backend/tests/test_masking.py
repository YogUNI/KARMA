import csv
import os
import pytest
from app.services.masking import mask_complaint


def test_basic_masking_entities():
    # 1. NIM
    res_nim = mask_complaint("NIM saya 41521010045 mohon dicek KRS.")
    assert "[NIM]" in res_nim.text_masked
    assert "41521010045" not in res_nim.text_masked

    # 2. Telepon
    res_phone = mask_complaint("Hubungi saya di 0812-3456-7890 ya pak.")
    assert "[TELP]" in res_phone.text_masked
    assert "0812-3456-7890" not in res_phone.text_masked

    # 3. Email
    res_email = mask_complaint("Kirim bukti ke mahasiswa.umb@mercubuana.ac.id segera.")
    assert "[EMAIL]" in res_email.text_masked
    assert "mahasiswa.umb@mercubuana.ac.id" not in res_email.text_masked

    # 4. URL
    res_url = mask_complaint("Lihat screenshot di https://drive.google.com/file/d/123/view.")
    assert "[URL]" in res_url.text_masked
    assert "https://drive.google.com" not in res_url.text_masked

    # 5. Dosen dengan Gelar
    res_dosen = mask_complaint("Kemarin kelas Dr. Ir. Suharyanto tidak ada kabar.")
    assert "Dr. Ir. DOSEN_1" in res_dosen.text_masked
    assert "Suharyanto" not in res_dosen.text_masked

    # 6. Nama Mahasiswa
    res_nama = mask_complaint("Nama saya Yoga Gusti dari prodi Teknik Informatika.")
    assert "[NAMA]" in res_nama.text_masked
    assert "Yoga Gusti" not in res_nama.text_masked


def test_tricky_cases_do_not_mutate():
    # Nominal Uang (Rp 5.500.000) TIDAK boleh disensor jadi NIM/TELP
    text_nominal = "Tagihan UKT saya Rp 12.500.000 dan jadwalnya kelas 3.2."
    res = mask_complaint(text_nominal)
    assert res.text_masked == text_nominal

    # Tahun dan Tanggal tidak boleh disensor
    text_tahun = "Semester genap tahun 2026 tanggal 12 Oktober."
    res_tahun = mask_complaint(text_tahun)
    assert res_tahun.text_masked == text_tahun

    # Teks umum tanpa data pribadi tidak boleh berubah sama sekali
    text_polos = "AC di Gedung D202 mati total dan bau gosong tolong diperbaiki."
    res_polos = mask_complaint(text_polos)
    assert res_polos.text_masked == text_polos


def test_same_lecturer_same_index():
    # Nama dosen yang sama dalam satu teks harus mendapat indeks DOSEN yang sama
    text = "Bu Dewi Lestari jarang masuk. Kemarin Bu Dewi Lestari juga telat 1 jam."
    res = mask_complaint(text)
    assert "Bu DOSEN_1" in res.text_masked
    assert "DOSEN_2" not in res.text_masked
    assert res.text_masked.count("Bu DOSEN_1") == 2


def test_run_synthetic_dataset_sample():
    csv_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "data", "synthetic", "masking_test_cases_v1.csv")
    )
    if not os.path.exists(csv_path):
        pytest.skip("Synthetic dataset tidak ditemukan.")

    passed_count = 0
    total_cases = 0

    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_cases += 1
            raw_text = row["raw_text"]
            expected = row["expected_masked"]
            result = mask_complaint(raw_text).text_masked

            # Evaluasi kecocokan
            if result.strip() == expected.strip():
                passed_count += 1

    accuracy = (passed_count / total_cases) * 100
    print(f"\n[EVALUASI MASKING SYNTHETIC] {passed_count}/{total_cases} kasus cocok ({accuracy:.1f}%)")
    assert accuracy >= 90.0, f"Akurasi masking ({accuracy:.1f}%) di bawah ambang 90%"
