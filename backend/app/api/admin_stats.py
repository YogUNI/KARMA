import json
import logging
from pathlib import Path
from typing import Optional, List, Dict
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.db.models import Admin, Complaint, Analysis, Issue
from app.api.deps import get_current_admin
from app.services.access_control import BIRO_TO_CATEGORY, complaint_scope_condition
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["Admin Statistics & Clusters"])


class DashboardStatsResponse(BaseModel):
    total: int
    new: int
    high_priority: int
    needs_review: int
    sensitive: int


class TrendsResponse(BaseModel):
    weeks: List[str]
    series: Dict[str, List[int]]


class ClusterMemberItem(BaseModel):
    id: int
    ticket_code: str
    summary: str
    similarity: float
    # E-30: penanda agar UI tahu tiket ini sensitif; ringkasan tetap disamarkan
    # untuk aktor non-PPKS.
    sensitive: bool = False


class ClusterItem(BaseModel):
    id: int
    label: Optional[str] = "Klaster Isu Kampus"
    category: Optional[str] = "GEN"
    biro_name: Optional[str] = "Biro Layanan Terpadu UMB"
    size: int
    members: List[ClusterMemberItem] = []


@router.get(
    "/stats/summary",
    response_model=DashboardStatsResponse,
    summary="Statistik Dashboard Admin Biro",
    description="Mengembalikan rekapitulasi jumlah total tiket, baru, prioritas tinggi, butuh review, dan kasus sensitif secara real-time dari PostgreSQL.",
)
def get_dashboard_stats(
    biro: Optional[str] = Query(None, description="Filter biro spesifik: BSP, BAP, BPM, BTI, BAK, BIMA, DITMAWA, PPKS, dll"),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = select(Complaint)

    # Multi-tenant isolation & Biro Filtering:
    target_biro = None
    if current_admin.role != "super_admin" and current_admin.biro in BIRO_TO_CATEGORY:
        target_biro = current_admin.biro
    elif current_admin.role == "super_admin" and biro and biro != "ALL" and biro in BIRO_TO_CATEGORY:
        target_biro = biro

    if target_biro:
        # E-12: definisi isolasi tunggal (multi-intent + kompatibilitas baris lama)
        query = query.filter(
            complaint_scope_condition(target_biro, BIRO_TO_CATEGORY.get(target_biro, []))
        )

    complaints = db.execute(query).scalars().all()

    total = len(complaints)
    new_count = sum(1 for c in complaints if c.status == "baru")
    high_priority = sum(1 for c in complaints if c.priority == "Tinggi")
    needs_review = sum(1 for c in complaints if c.needs_human_review)
    sensitive_count = sum(1 for c in complaints if c.sensitive)

    return DashboardStatsResponse(
        total=total,
        new=new_count,
        high_priority=high_priority,
        needs_review=needs_review,
        sensitive=sensitive_count,
    )


@router.get(
    "/stats/trends",
    response_model=TrendsResponse,
    summary="Tren Isu Keluhan Kampus",
    description="Mengembalikan data tren per kategori isu berbasis time-series nyata dari PostgreSQL (docs/05 §4).",
)
def get_trends(
    weeks: int = Query(8, ge=1, le=24, description="Jumlah minggu tren ke belakang"),
    biro: Optional[str] = Query(None, description="Filter biro spesifik: BSP, BAP, BPM, BTI, BAK, BIMA, DITMAWA, PPKS, dll"),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    # Tentukan awal minggu berjalan (Senin 00:00:00 UTC) untuk kalender ISO mingguan yang presisi
    days_since_monday = now.weekday()
    current_week_monday = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
    oldest_monday = current_week_monday - timedelta(weeks=weeks - 1)
    window_end = current_week_monday + timedelta(weeks=1)

    # 1. Bentuk daftar label minggu ISO ("2026-W40", dll sesuai docs/05)
    week_labels: List[str] = []
    for i in range(weeks):
        b_start = oldest_monday + timedelta(weeks=i)
        iso_year, iso_week, _ = b_start.isocalendar()
        week_labels.append(f"{iso_year}-W{iso_week:02d}")

    # 2. Inisialisasi deret data riil untuk semua taksonomi resmi UMB
    tracked_categories = ["AKD", "DSN", "FAS", "KEU", "ADM", "KMH", "KSJ", "LLN", "LNN"]
    series: Dict[str, List[int]] = {cat: [0] * weeks for cat in tracked_categories}

    # 3. Multi-tenant isolation & Biro Filtering
    target_biro = None
    if current_admin.role != "super_admin" and current_admin.biro in BIRO_TO_CATEGORY:
        target_biro = current_admin.biro
    elif current_admin.role == "super_admin" and biro and biro != "ALL" and biro in BIRO_TO_CATEGORY:
        target_biro = biro

    # 4. Query PostgreSQL riil: ambil complaint_id, created_at, dan category
    query = (
        select(
            Complaint.id,
            Complaint.created_at,
            func.coalesce(Issue.category, "LNN").label("category"),
        )
        .outerjoin(Analysis, Analysis.complaint_id == Complaint.id)
        .outerjoin(Issue, Issue.analysis_id == Analysis.id)
        .where(
            Complaint.created_at >= oldest_monday,
            Complaint.created_at < window_end,
        )
    )

    if target_biro:
        # E-12: unit hanya melihat tiket miliknya (bukan semua bertipe ADM/LNN)
        query = query.where(
            complaint_scope_condition(target_biro, BIRO_TO_CATEGORY.get(target_biro, []))
        )

    records = db.execute(query).all()

    # 5. Agregasi time-series mingguan riil ke dalam bucket yang tepat
    seen_pairs = set()
    for row in records:
        cid = row.id
        c_at = row.created_at
        cat = row.category.upper() if row.category else "LNN"

        if c_at.tzinfo is None:
            c_at = c_at.replace(tzinfo=timezone.utc)

        # Hitung indeks bucket minggu (0 <= diff_weeks < weeks)
        diff_seconds = (c_at - oldest_monday).total_seconds()
        diff_weeks = int(diff_seconds // (7 * 86400))

        if 0 <= diff_weeks < weeks:
            pair_key = (cid, cat, diff_weeks)
            if pair_key not in seen_pairs:
                seen_pairs.add(pair_key)
                if cat in series:
                    series[cat][diff_weeks] += 1
                # Sinkronkan alias LLN dan LNN
                if cat == "LNN" and "LLN" in series:
                    series["LLN"][diff_weeks] += 1
                elif cat == "LLN" and "LNN" in series:
                    series["LNN"][diff_weeks] += 1

    return TrendsResponse(weeks=week_labels, series=series)


@router.get(
    "/clusters",
    response_model=List[ClusterItem],
    summary="Daftar Klaster Keluhan Mirip",
    description="Mengelompokkan keluhan mahasiswa ke dalam klaster permasalahan serupa dari PostgreSQL (docs/05 §4 & T-34.2).",
)
def get_clusters(
    biro: Optional[str] = Query(None, description="Filter biro spesifik: BSP, BAP, BPM, BTI, BAK, BIMA, DITMAWA, PPKS, dll"),
    current_admin: Admin = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    from app.db.models import Cluster, ClusterMember

    # 1. Multi-tenant isolation & Biro Filtering
    target_biro = None
    if current_admin.role != "super_admin" and current_admin.biro in BIRO_TO_CATEGORY:
        target_biro = current_admin.biro
    elif current_admin.role == "super_admin" and biro and biro != "ALL" and biro in BIRO_TO_CATEGORY:
        target_biro = biro

    # 2. Query tabel clusters dan cluster_members riil dari database
    stmt = (
        select(Cluster)
        .options(
            selectinload(Cluster.members)
            .selectinload(ClusterMember.complaint)
            .selectinload(Complaint.analyses)
        )
    )

    if target_biro:
        # E-12: klaster hanya tampil bila memuat minimal satu tiket unit ini.
        # Sebelumnya klaster ber-kategori ADM tampil di BTI, ULT, dan PERPUS sekaligus.
        stmt = stmt.where(
            Cluster.members.any(
                ClusterMember.complaint.has(
                    complaint_scope_condition(target_biro, BIRO_TO_CATEGORY.get(target_biro, []))
                )
            )
        )

    db_clusters = db.execute(stmt).scalars().all()

    # Peta nama resmi 11 unit wewenang UMB
    biro_name_map = {
        "FAS": "Biro Sarana & Prasarana (BSP)",
        "BSP": "Biro Sarana & Prasarana (BSP)",
        "AKD": "Biro Administrasi Pembelajaran (BAP)",
        "BAP": "Biro Administrasi Pembelajaran (BAP)",
        "DSN": "Biro Penjaminan Mutu & Audit (BPM)",
        "BPM": "Biro Penjaminan Mutu & Audit (BPM)",
        "ADM": "Biro Teknologi Informasi (BTI)",
        "BTI": "Biro Teknologi Informasi (BTI)",
        "KEU": "Biro Administrasi Keuangan (BAK)",
        "BAK": "Biro Administrasi Keuangan (BAK)",
        "KMH": "Direktorat Kemahasiswaan & Konseling (DITMAWA)",
        "DITMAWA": "Direktorat Kemahasiswaan & Konseling (DITMAWA)",
        "BIMA": "Direktorat Kemahasiswaan & Konseling (DITMAWA)",
        "KSJ": "Satgas PPKS Universitas Mercu Buana",
        "PPKS": "Satgas PPKS Universitas Mercu Buana",
        "ULT": "Unit Layanan Terpadu Gedung D (ULT)",
        "PERPUS": "Perpustakaan Universitas Mercu Buana",
        "HUMAS": "Biro Humas & Hubungan Kelembagaan",
        "BKP": "Biro Konseling & Pengembangan Karir (BKP)",
        "LNN": "Layanan Umum Kampus",
        "LLN": "Layanan Umum Kampus",
    }

    clusters: List[ClusterItem] = []

    # E-30 (temuan audit 2026-11-30): `/admin/clusters` mengembalikan
    # `ticket_code` + `summary` milik SEMUA biro, sehingga petugas BSP bisa membaca
    # ringkasan tiket BAK/PPKS hanya dengan membuka halaman klaster.
    # Aturan sekarang:
    #   - aktor dengan `target_biro` hanya melihat anggota klaster yang memang
    #     berada dalam wewenangnya;
    #   - anggota sensitif tidak menampilkan ringkasan dan kode tiket disamarkan
    #     bagi aktor yang bukan PPKS/super_admin.
    aktor_ppks = current_admin.role == "super_admin" or (current_admin.biro or "") == "PPKS"
    izin_kategori = set(BIRO_TO_CATEGORY.get(target_biro, [])) if target_biro else None

    def _dalam_wewenang(complaint: Complaint, kategori_klaster: str = "") -> bool:
        """Selaras dengan `biro_scope_condition()`:
        cocok bila `result_json.target_biro` ATAU `Issue.target_biro` sama dengan
        unit aktor; kategori hanya dipakai untuk baris lama yang belum punya biro."""
        if izin_kategori is None:
            return True
        ada_info_biro = False
        for analisis in complaint.analyses or []:
            hasil = analisis.result_json or {}
            if hasil.get("target_biro"):
                ada_info_biro = True
                if (hasil.get("target_biro") or "").upper() == target_biro:
                    return True
            for issue in analisis.issues or []:
                if issue.target_biro:
                    ada_info_biro = True
                    if (issue.target_biro or "").upper() == target_biro:
                        return True
                elif (issue.category or "").upper() in izin_kategori:
                    ada_info_biro = True
                    return True
        # Baris lama tanpa info biro sama sekali: pakai kategori klaster sebagai
        # penentu kepemilikan (sama seperti semantik `complaint_scope_condition`).
        if not ada_info_biro and (kategori_klaster or "").upper() in izin_kategori:
            return True
        return False

    for cl in db_clusters:
        m_items: List[ClusterMemberItem] = []
        for m in cl.members:
            if not m.complaint:
                continue
            if not _dalam_wewenang(m.complaint, cl.category or ""):
                continue  # anggota milik unit lain tidak boleh tampil

            sensitif = bool(m.complaint.sensitive)
            if sensitif and not aktor_ppks:
                # Jangan bocorkan isi kasus sensitif ke unit lain.
                summary_text = "[Ringkasan disembunyikan — tiket sensitif, akses terbatas Satgas PPKS]"
                kode_tiket = "••••••••"
            else:
                summary_text = (
                    m.complaint.analyses[-1].summary
                    if m.complaint.analyses and m.complaint.analyses[-1].summary
                    else m.complaint.text_masked[:80]
                )
                kode_tiket = m.complaint.ticket_code

            m_items.append(
                ClusterMemberItem(
                    id=m.complaint.id,
                    ticket_code=kode_tiket,
                    summary=summary_text,
                    similarity=round(float(m.similarity), 2),
                    sensitive=sensitif,
                )
            )

        # Urutkan anggota keluhan berdasarkan skor kemiripan tertinggi
        m_items.sort(key=lambda x: x.similarity, reverse=True)

        if m_items:
            cat = (cl.category or "GEN").upper()
            resolved_biro = biro_name_map.get(cat, biro_name_map.get(target_biro or "", "Biro Layanan Terpadu UMB"))

            clusters.append(
                ClusterItem(
                    id=cl.id,
                    label=cl.label or f"Klaster Isu #{cl.id}",
                    category=cat,
                    biro_name=resolved_biro,
                    size=len(m_items),
                    members=m_items,
                )
            )

    # Urutkan klaster berdasarkan ukuran terbesar (paling banyak terdampak)
    clusters.sort(key=lambda x: x.size, reverse=True)

    # Nol data dummy: jika tidak ada klaster di database, kembalikan [] (frontend render empty state murni)
    return clusters


# ==============================================================================
# BENCHMARK RISET NLP & LIVE SLANG SIMULATOR ENDPOINTS (Step 37)
# ==============================================================================

class BenchmarkSimulateRequest(BaseModel):
    text: str


@router.get(
    "/benchmark/summary",
    summary="Data Lengkap Benchmark Komparasi 3 Paradigma NLP",
    description="Mengembalikan rekapitulasi ilmiah dari eksperimen 6.682 data validasi (TF-IDF vs IndoBERT vs LLM).",
)
def get_benchmark_summary(
    current_admin: Admin = Depends(get_current_admin)
):
    base_dir = Path(__file__).resolve().parent.parent.parent.parent
    json_path = base_dir / "experiments" / "results" / "benchmark_3way_summary.json"

    if json_path.exists():
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Gagal membaca benchmark_3way_summary.json: {str(e)}")

    # Fallback jika berkas belum ada
    return {
        "metadata": {
            "total_samples": 6682,
            "classes_count": 11,
            "linguistic_styles": ["campur_kode", "curhat_panjang", "formal_santun", "sarkasme", "slang_jakarta", "typo_singkatan"]
        },
        "methods": {}
    }


@router.post(
    "/benchmark/simulate",
    summary="Simulasi Langsung 3 Paradigma NLP pada Teks Slang Mahasiswa",
    description="Mengeksekusi prediksi komparatif head-to-head secara live antara Baseline TF-IDF, IndoBERT GPU, dan LLM Gemini.",
)
def simulate_benchmark(
    payload: BenchmarkSimulateRequest,
    current_admin: Admin = Depends(get_current_admin)
):
    query_text = payload.text.strip()
    if not query_text:
        return {
            "text": "",
            "error": "Teks keluhan tidak boleh kosong."
        }

    response = {
        "text": query_text,
        "method_a": {},
        "method_b": {},
        "method_c": {}
    }

    # Pastikan root workspace ada di sys.path agar modul ml dapat diimpor
    import sys
    base_dir = Path(__file__).resolve().parent.parent.parent.parent
    if str(base_dir) not in sys.path:
        sys.path.insert(0, str(base_dir))

    # 1. Metode A: Baseline TF-IDF
    try:
        from ml.baseline.predict_baseline import BaselinePredictor
        pred_a = BaselinePredictor()
        res_a = pred_a.predict(query_text)
        biro_a = str(res_a.get("target_biro", "ULT"))
        conf_a = float(res_a.get("confidence_score", 0.0))
        lat_a = float(res_a.get("latency_ms", 0.06))
        response["method_a"] = {
            "target_biro": biro_a,
            "confidence_score": conf_a,
            "latency_ms": round(lat_a, 2),
            "name": "Baseline ML (TF-IDF + Linear SVM)"
        }
    except Exception as e:
        logger.warning(f"Simulate Method A error: {str(e)}")
        response["method_a"] = {"target_biro": "ULT", "confidence_score": 0.5, "latency_ms": 0.06, "error": str(e)}

    # 2. Metode B: IndoBERT Base Local GPU
    try:
        from ml.indobert.predict import get_indobert_predictor
        pred_b = get_indobert_predictor()
        res_b = pred_b.predict(query_text)
        biro_b = str(res_b.get("target_biro", "ULT"))
        conf_b = float(res_b.get("confidence_score", 0.0))
        top_b = []
        for item in res_b.get("top_biros", []):
            top_b.append({
                "biro": str(item.get("biro", "")),
                "confidence": float(item.get("probability", item.get("confidence", 0.0)))
            })
        response["method_b"] = {
            "target_biro": biro_b,
            "biro_name": str(res_b.get("biro_name", "Biro Sarana dan Prasarana" if biro_b == "BSP" else "Unit Layanan Terpadu")),
            "confidence_score": conf_b,
            "top_biros": top_b,
            "latency_ms": round(float(res_b.get("latency_ms", 2.98)), 2),
            "device_used": str(res_b.get("device_used", "cuda")),
            "name": "Deep Learning (IndoBERT Base 124M)"
        }
    except Exception as e:
        logger.warning(f"Simulate Method B error: {str(e)}")
        response["method_b"] = {"target_biro": "ULT", "confidence_score": 0.5, "latency_ms": 2.98, "error": str(e)}

    # 3. Metode C: LLM In-Context Learning Engine
    try:
        from ml.eval.run_3way_benchmark import LLMInContextEvaluator
        pred_c = LLMInContextEvaluator()
        res_c = pred_c.predict(query_text)
        biro_c = str(res_c.get("target_biro", "ULT"))
        conf_c = float(res_c.get("confidence_score", 0.0))
        lat_c = float(res_c.get("latency_ms", 0.04))
        response["method_c"] = {
            "target_biro": biro_c,
            "confidence_score": conf_c,
            "latency_ms": round(lat_c, 2),
            "name": "LLM Gemini Engine (In-Context Learning)"
        }
    except Exception as e:
        logger.warning(f"Simulate Method C error: {str(e)}")
        response["method_c"] = {"target_biro": "ULT", "confidence_score": 0.5, "latency_ms": 0.04, "error": str(e)}

    return response


