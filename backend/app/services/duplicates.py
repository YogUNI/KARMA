import logging
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.db.models import Complaint, Embedding, Cluster, ClusterMember, Analysis, Issue
from app.services.embeddings import compute_text_embedding, cosine_similarity

logger = logging.getLogger(__name__)


def get_or_create_complaint_embedding(
    complaint_id: int,
    text: str,
    db: Session,
) -> Embedding:
    """
    Mengambil atau membuat vektor embedding untuk keluhan tertentu dan menyimpannya di DB.
    """
    stmt = select(Embedding).where(Embedding.complaint_id == complaint_id)
    emb = db.execute(stmt).scalar_one_or_none()

    if emb:
        return emb

    vector = compute_text_embedding(text)
    emb = Embedding(
        complaint_id=complaint_id,
        model_name=settings.EMBEDDING_MODEL,
        dim=len(vector),
        vector=vector,
    )
    db.add(emb)
    db.flush()
    return emb


def find_similar_complaints(
    complaint_id: int,
    vector: List[float],
    db: Session,
    limit: int = 5,
    min_threshold: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """
    Mencari keluhan lain yang terbuka/aktif dengan kemiripan kosinus tinggi (docs/06 §4).
    Mengembalikan daftar keluhan serupa beserta skor kemiripannya.
    """
    threshold = min_threshold if min_threshold is not None else settings.DUP_THRESHOLD_LOW

    # Ambil keluhan terbuka selain dirinya sendiri yang sudah punya vektor embedding
    stmt = (
        select(Complaint)
        .options(
            selectinload(Complaint.embedding),
            selectinload(Complaint.analyses).selectinload(Analysis.issues),
        )
        .where(
            Complaint.id != complaint_id,
            Complaint.status != "selesai",
        )
    )
    candidates = db.execute(stmt).scalars().all()

    results: List[Dict[str, Any]] = []
    for cand in candidates:
        if not cand.embedding or not cand.embedding.vector:
            continue

        sim = cosine_similarity(vector, cand.embedding.vector)
        if sim >= threshold:
            label = "duplikat" if sim >= settings.DUP_THRESHOLD_HIGH else "mirip"
            results.append({
                "complaint_id": cand.id,
                "ticket_code": cand.ticket_code,
                "similarity": sim,
                "label": label,
                "status": cand.status,
                "summary": cand.analyses[-1].summary if cand.analyses else cand.text_masked[:100],
            })

    # Urutkan berdasarkan similarity tertinggi
    results.sort(key=lambda x: x["similarity"], reverse=True)
    return results[:limit]


def assign_or_create_cluster(
    complaint: Complaint,
    vector: List[float],
    similar_list: List[Dict[str, Any]],
    db: Session,
) -> Optional[Cluster]:
    """
    Pengelompokan klaster isu secara inkremental (docs/06 §4.5):
    - Jika ada keluhan yang kemiripannya >= DUP_THRESHOLD_HIGH:
      - Jika keluhan target sudah punya klaster, gabungkan keluhan ini ke klaster tersebut.
      - Jika belum punya klaster, buat klaster baru yang menampung keduanya.
    - Jika tidak ada kemiripan tinggi, keluhan berdiri sendiri tanpa membuat klaster prematur.
    """
    high_sim_items = [item for item in similar_list if item["similarity"] >= settings.DUP_THRESHOLD_HIGH]
    if not high_sim_items:
        return None

    top_match = high_sim_items[0]
    target_id = top_match["complaint_id"]
    top_sim = top_match["similarity"]

    # Cari apakah target_id sudah ada di dalam suatu klaster
    stmt_member = select(ClusterMember).where(ClusterMember.complaint_id == target_id)
    existing_membership = db.execute(stmt_member).scalar_one_or_none()

    category = None
    if complaint.analyses and complaint.analyses[-1].issues:
        category = complaint.analyses[-1].issues[0].category

    if existing_membership:
        # Bergabung ke klaster yang sudah ada
        cluster_id = existing_membership.cluster_id
        # Cek apakah keluhan saat ini sudah tercatat
        stmt_self = select(ClusterMember).where(
            ClusterMember.cluster_id == cluster_id,
            ClusterMember.complaint_id == complaint.id,
        )
        if not db.execute(stmt_self).scalar_one_or_none():
            member = ClusterMember(
                cluster_id=cluster_id,
                complaint_id=complaint.id,
                similarity=top_sim,
            )
            db.add(member)
        return existing_membership.cluster

    # Jika target belum punya klaster, buat klaster baru
    summary_hint = complaint.analyses[-1].summary if complaint.analyses else complaint.text_masked[:60]
    new_cluster = Cluster(
        label=f"Klaster Isu: {summary_hint[:80]}",
        category=category or "GEN",
    )
    db.add(new_cluster)
    db.flush()

    # Masukkan kedua keluhan (target dan complaint saat ini) sebagai anggota
    m1 = ClusterMember(
        cluster_id=new_cluster.id,
        complaint_id=target_id,
        similarity=top_sim,
    )
    m2 = ClusterMember(
        cluster_id=new_cluster.id,
        complaint_id=complaint.id,
        similarity=1.0,
    )
    db.add_all([m1, m2])
    db.flush()
    return new_cluster
