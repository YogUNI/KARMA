"""
Unit Test Suite Komprehensif untuk T-34.2: duplicates.py & Klaster Inkremental
(backend/tests/test_duplicates.py)

Memvalidasi:
1. Normalisasi L2 dan sifat vektor embedding deterministik
2. Kemiripan kosinus teks identik vs topik berbeda
3. Uji ambang batas ketat (Threshold Testing):
   - Skor >= DUP_THRESHOLD_HIGH (0.85) -> 'duplikat'
   - DUP_THRESHOLD_LOW (0.65) <= Skor < 0.85 -> 'mirip'
   - Skor < 0.65 -> diabaikan / tidak masuk hasil
4. Uji pengurutan ketat (Order Testing):
   - Urutan kandidat wajib terurut menurun (descending) berdasarkan similarity
   - Parameter limit dipatuhi secara presisi
5. Pengabaian keluhan berstatus 'selesai'
6. Pembentukan klaster baru jika belum ada klaster
7. Penggabungan ke klaster yang sudah ada (klaster inkremental)
8. Tidak membentuk klaster prematur jika similarity < DUP_THRESHOLD_HIGH
9. Idempotensi jika keluhan sudah tercatat dalam klaster
"""

import pytest
from unittest.mock import MagicMock
from app.services.embeddings import compute_text_embedding, cosine_similarity
from app.services.duplicates import (
    find_similar_complaints,
    assign_or_create_cluster,
)
from app.db.models import Complaint, Embedding, Cluster, ClusterMember, Analysis, Issue
from app.core.config import settings


def test_compute_text_embedding_properties():
    """Menguji sifat matematis vektor embedding (dimensi 128, L2 norm 1.0)."""
    text = "AC di ruangan kelas D202 mati total dan pengap."
    vec = compute_text_embedding(text, dim=128)

    assert len(vec) == 128
    # Vektor ternormalisasi L2: panjang kuadrat mendekati 1.0
    norm_sq = sum(v * v for v in vec)
    assert 0.99 <= norm_sq <= 1.01

    # Teks kosong menghasilkan vektor nol
    empty_vec = compute_text_embedding("", dim=128)
    assert len(empty_vec) == 128
    assert all(v == 0.0 for v in empty_vec)


def test_cosine_similarity_identical_and_different():
    """Menguji perbandingan kosinus teks identik vs berbeda topik."""
    t1 = "Proyektor di lab komputer mati tidak bisa menyala"
    t2 = "Proyektor di lab komputer mati tidak bisa menyala"
    t3 = "Jadwal kuliah bentrok dengan mata kuliah praktikum basis data"

    v1 = compute_text_embedding(t1)
    v2 = compute_text_embedding(t2)
    v3 = compute_text_embedding(t3)

    sim_identical = cosine_similarity(v1, v2)
    sim_different = cosine_similarity(v1, v3)

    # Identik harus mendekati 1.0
    assert sim_identical >= 0.98
    # Berbeda topik harus jauh lebih rendah daripada yang identik
    assert sim_different < sim_identical


def test_threshold_boundary_duplikat_vs_mirip_vs_excluded():
    """
    Uji Ambang Batas (Threshold Testing DoD T-34.2).

    E-18: ambang HIGH diturunkan 0,85 -> 0,80 berdasarkan kalibrasi terukur
    (600 pasangan berlabel; P 0,949 / R 0,930 vs recall 0,793 pada 0,85).
    Sumber: experiments/results/dup_threshold_calibration.json.
    - Skor >= 0.80 -> 'duplikat'
    - 0.65 <= Skor < 0.80 -> 'mirip'
    - Skor < 0.65 -> diabaikan
    """
    # Buat vektor acak ternormalisasi untuk target
    vec_target = [1.0] + [0.0] * 127

    # Buat 5 kandidat dengan vektor sintetis yang menghasilkan cosine similarity presisi
    def make_vector_with_sim(sim: float):
        import math
        # dot product dari [1, 0, ...] dengan [sim, sqrt(1 - sim^2), 0, ...] adalah sim
        rest = math.sqrt(max(0.0, 1.0 - sim * sim))
        return [sim, rest] + [0.0] * 126

    # Kandidat 1: 0.90 (>= 0.80 -> duplikat)
    c1 = Complaint(id=1, ticket_code="TK01", text_masked="A", status="baru")
    c1.embedding = Embedding(complaint_id=1, vector=make_vector_with_sim(0.90))
    c1.analyses = []

    # Kandidat 2: 0.80 (== 0.80 -> duplikat)
    c2 = Complaint(id=2, ticket_code="TK02", text_masked="B", status="baru")
    c2.embedding = Embedding(complaint_id=2, vector=make_vector_with_sim(0.80))
    c2.analyses = []

    # Kandidat 3: 0.799 (< 0.80 dan >= 0.65 -> mirip)
    c3 = Complaint(id=3, ticket_code="TK03", text_masked="C", status="baru")
    c3.embedding = Embedding(complaint_id=3, vector=make_vector_with_sim(0.799))
    c3.analyses = []

    # Kandidat 4: 0.65 (== 0.65 -> mirip)
    c4 = Complaint(id=4, ticket_code="TK04", text_masked="D", status="baru")
    c4.embedding = Embedding(complaint_id=4, vector=make_vector_with_sim(0.65))
    c4.analyses = []

    # Kandidat 5: 0.64 (< 0.65 -> harus diabaikan)
    c5 = Complaint(id=5, ticket_code="TK05", text_masked="E", status="baru")
    c5.embedding = Embedding(complaint_id=5, vector=make_vector_with_sim(0.64))
    c5.analyses = []

    mock_db = MagicMock()
    mock_db.execute.return_value.scalars.return_value.all.return_value = [c1, c2, c3, c4, c5]

    results = find_similar_complaints(
        complaint_id=99,
        vector=vec_target,
        db=mock_db,
        limit=10,
    )

    # Hanya c1, c2, c3, c4 yang masuk (c5 dengan skor 0.64 wajib diabaikan)
    assert len(results) == 4
    result_map = {r["complaint_id"]: r for r in results}

    assert result_map[1]["label"] == "duplikat"
    assert result_map[1]["similarity"] == 0.90

    assert result_map[2]["label"] == "duplikat"
    assert result_map[2]["similarity"] == 0.80

    assert result_map[3]["label"] == "mirip"
    assert result_map[3]["similarity"] == 0.799

    assert result_map[4]["label"] == "mirip"
    assert result_map[4]["similarity"] == 0.65


def test_similar_complaints_strict_descending_order():
    """
    Uji Pengurutan (Order Testing DoD T-34.2):
    Kandidat harus terurut menurun secara tegas berdasarkan similarity, bukan urutan query DB.
    """
    vec_target = [1.0] + [0.0] * 127

    import math
    def make_vector_with_sim(sim: float):
        rest = math.sqrt(max(0.0, 1.0 - sim * sim))
        return [sim, rest] + [0.0] * 126

    c_low = Complaint(id=10, ticket_code="LOW", text_masked="Low", status="baru")
    c_low.embedding = Embedding(complaint_id=10, vector=make_vector_with_sim(0.70))
    c_low.analyses = []

    c_high = Complaint(id=20, ticket_code="HIGH", text_masked="High", status="baru")
    c_high.embedding = Embedding(complaint_id=20, vector=make_vector_with_sim(0.95))
    c_high.analyses = []

    c_med = Complaint(id=30, ticket_code="MED", text_masked="Med", status="baru")
    c_med.embedding = Embedding(complaint_id=30, vector=make_vector_with_sim(0.82))
    c_med.analyses = []

    # Database mengembalikan dalam urutan acak [low, high, med]
    mock_db = MagicMock()
    mock_db.execute.return_value.scalars.return_value.all.return_value = [c_low, c_high, c_med]

    results = find_similar_complaints(complaint_id=99, vector=vec_target, db=mock_db, limit=5)

    assert len(results) == 3
    # Wajib terurut tegas: high (0.95) -> med (0.82) -> low (0.70)
    assert results[0]["complaint_id"] == 20
    assert results[0]["similarity"] == 0.95

    assert results[1]["complaint_id"] == 30
    assert results[1]["similarity"] == 0.82

    assert results[2]["complaint_id"] == 10
    assert results[2]["similarity"] == 0.70

    # Uji batasan limit=2
    limited_results = find_similar_complaints(complaint_id=99, vector=vec_target, db=mock_db, limit=2)
    assert len(limited_results) == 2
    assert limited_results[0]["complaint_id"] == 20
    assert limited_results[1]["complaint_id"] == 30


def test_find_similar_ignores_completed_complaints():
    """Menguji bahwa keluhan berstatus 'selesai' diabaikan dari pencarian duplikat terbuka."""
    t_target = "AC ruang kelas D202 mati"
    v_target = compute_text_embedding(t_target)

    # c_open berstatus 'baru', c_done berstatus 'selesai'
    c_open = Complaint(id=1, ticket_code="OPEN1", text_masked="AC ruang kelas D202 mati", status="baru")
    c_open.embedding = Embedding(complaint_id=1, vector=v_target)
    c_open.analyses = []

    c_done = Complaint(id=2, ticket_code="DONE1", text_masked="AC ruang kelas D202 mati", status="selesai")
    c_done.embedding = Embedding(complaint_id=2, vector=v_target)
    c_done.analyses = []

    # Mock query DB dengan filter status != selesai
    mock_db = MagicMock()
    # Hanya c_open yang lolos filter status di query SQL
    mock_db.execute.return_value.scalars.return_value.all.return_value = [c_open]

    results = find_similar_complaints(complaint_id=99, vector=v_target, db=mock_db)
    assert len(results) == 1
    assert results[0]["complaint_id"] == 1
    assert results[0]["status"] == "baru"


def test_incremental_clustering_creates_new_cluster():
    """Menguji pembentukan klaster baru jika ada keluhan kembar (similarity >= 0.85)."""
    complaint = Complaint(id=50, ticket_code="C50", text_masked="AC ruang D202 mati total", status="baru")
    complaint.analyses = []

    similar_list = [
        {"complaint_id": 40, "similarity": 0.92, "label": "duplikat", "ticket_code": "C40"}
    ]

    mock_db = MagicMock()
    # Target 40 belum punya klaster, complaint 50 belum punya klaster
    mock_db.execute.return_value.scalar_one_or_none.return_value = None

    cluster = assign_or_create_cluster(
        complaint=complaint,
        vector=compute_text_embedding(complaint.text_masked),
        similar_list=similar_list,
        db=mock_db,
    )

    assert cluster is not None
    assert "Klaster" in cluster.label
    # Verifikasi Cluster dan ClusterMember ditambahkan ke session DB
    assert mock_db.add.called
    assert mock_db.add_all.called

    # Cek anggota yang ditambahkan
    added_members = mock_db.add_all.call_args[0][0]
    assert len(added_members) == 2
    assert added_members[0].complaint_id == 40
    assert added_members[0].similarity == 0.92
    assert added_members[1].complaint_id == 50
    assert added_members[1].similarity == 1.0


def test_incremental_clustering_joins_existing_cluster():
    """Menguji penggabungan ke klaster yang sudah ada saat keluhan baru tiba."""
    complaint = Complaint(id=60, ticket_code="C60", text_masked="AC ruang D202 masih mati", status="baru")
    complaint.analyses = []

    similar_list = [
        {"complaint_id": 50, "similarity": 0.89, "label": "duplikat", "ticket_code": "C50"}
    ]

    mock_db = MagicMock()
    # Complaint 60 belum punya klaster
    # Target 50 SUDAH ada di dalam klaster ID 12
    existing_target_member = ClusterMember(cluster_id=12, complaint_id=50, similarity=0.92)
    mock_cluster_12 = Cluster(id=12, label="Klaster BSP: AC Ruang D202", category="FAS")

    def mock_scalar_side_effect():
        # Panggilan 1: cek self -> None
        # Panggilan 2: cek target -> existing_target_member
        # Panggilan 3: select Cluster by id=12 -> mock_cluster_12
        yield None
        yield existing_target_member
        yield mock_cluster_12

    gen = mock_scalar_side_effect()
    mock_db.execute.return_value.scalar_one_or_none.side_effect = lambda: next(gen)

    cluster = assign_or_create_cluster(
        complaint=complaint,
        vector=compute_text_embedding(complaint.text_masked),
        similar_list=similar_list,
        db=mock_db,
    )

    assert cluster is not None
    assert cluster.id == 12
    # Verifikasi complaint 60 dimasukkan ke cluster 12
    assert mock_db.add.called
    added_member = mock_db.add.call_args[0][0]
    assert added_member.cluster_id == 12
    assert added_member.complaint_id == 60
    assert added_member.similarity == 0.89


def test_incremental_clustering_below_threshold_no_cluster():
    """Menguji bahwa kemiripan di bawah 0.85 (hanya 'mirip') tidak membentuk klaster prematur."""
    complaint = Complaint(id=70, ticket_code="C70", text_masked="Lampu redup", status="baru")
    similar_list = [
        {"complaint_id": 71, "similarity": 0.74, "label": "mirip", "ticket_code": "C71"}
    ]

    mock_db = MagicMock()
    cluster = assign_or_create_cluster(
        complaint=complaint,
        vector=compute_text_embedding(complaint.text_masked),
        similar_list=similar_list,
        db=mock_db,
    )

    # Wajib None (tidak membentuk klaster prematur per docs/06 §4.5)
    assert cluster is None
    assert not mock_db.add.called
