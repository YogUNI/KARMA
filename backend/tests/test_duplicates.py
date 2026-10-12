import pytest
from app.services.embeddings import compute_text_embedding, cosine_similarity
from app.services.duplicates import (
    find_similar_complaints,
    assign_or_create_cluster,
)
from app.db.models import Complaint, Embedding, Cluster, ClusterMember, Analysis, Issue


def test_compute_text_embedding_properties():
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


def test_find_similar_complaints_logic():
    t_target = "AC ruang kelas D-202 panas sekali dan mati"
    v_target = compute_text_embedding(t_target)

    # Buat mock kandidat keluhan
    c1 = Complaint(
        id=1,
        ticket_code="TCKT0001",
        text_masked="AC di ruang kelas D202 mati dan sangat panas",
        status="baru",
    )
    c1.embedding = Embedding(
        complaint_id=1,
        model_name="test-model",
        dim=128,
        vector=compute_text_embedding(c1.text_masked),
    )
    c1.analyses = []

    c2 = Complaint(
        id=2,
        ticket_code="TCKT0002",
        text_masked="KRS mahasiswa error saat memilih kelas pemweb",
        status="baru",
    )
    c2.embedding = Embedding(
        complaint_id=2,
        model_name="test-model",
        dim=128,
        vector=compute_text_embedding(c2.text_masked),
    )
    c2.analyses = []

    class MockQuery:
        def scalars(self):
            class ScalarResult:
                def all(self):
                    return [c1, c2]
            return ScalarResult()

    class MockDBSession:
        def execute(self, stmt):
            return MockQuery()

    similar = find_similar_complaints(
        complaint_id=99,
        vector=v_target,
        db=MockDBSession(),
        limit=5,
        min_threshold=0.5,
    )

    assert len(similar) > 0
    top_result = similar[0]
    # C1 (isu AC) harus menjadi top similarity
    assert top_result["complaint_id"] == 1
    assert top_result["similarity"] > 0.6
