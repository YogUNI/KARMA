# 05 — Spesifikasi API

Base URL dev: `http://localhost:8000`. Prefix: `/api`. Format: JSON UTF-8. Dokumentasi interaktif otomatis di `/docs` (Swagger).
Auth admin: header `Authorization: Bearer <JWT>`.

## 1. Konvensi

- Error seragam:
```json
{"error": {"code": "VALIDATION_ERROR", "message": "Teks keluhan minimal 10 karakter.", "details": null}}
```
- Kode HTTP: 200/201 sukses; 400 permintaan salah; 401 tidak terautentikasi; 403 dilarang; 404 tidak ditemukan; 422 validasi; 429 batas laju; 500 galat server (pesan umum).
- Waktu ISO 8601 UTC.
- Paginasi: `?page=1&page_size=20` (maks 100). Respons: `{items, page, page_size, total}`.
- Teks yang dikembalikan ke klien selalu **teks tersamar**.

## 2. Endpoint publik

### POST `/api/complaints`
Request:
```json
{"text": "string 10-3000 karakter", "is_anonymous": true, "contact": null}
```
Respons 201:
```json
{"ticket_code": "K7M3QX2P"}
```
Perilaku: validasi → buat tiket → pipeline (mask → analisis → embedding → mirip → draf) → simpan. Jika LLM gagal: tetap 201, `needs_human_review=true`. Rate limit ketat (misal 5/menit/IP).

### GET `/api/complaints/{ticket_code}/status`
Respons 200:
```json
{"ticket_code": "K7M3QX2P", "status": "diproses", "created_at": "...", "reply": null}
```
`reply` berisi `final_text` hanya jika disetujui. 404 jika tidak ada (pesan generik).

### GET `/api/health`
`{"status": "ok"}`

## 3. Auth

### POST `/api/auth/login`
Request: `{"email": "...", "password": "..."}` → 200 `{"access_token": "...", "token_type": "bearer", "expires_in": 3600}`; 401 jika salah (pesan generik). Rate limit.

## 4. Endpoint admin (semua butuh token)

### GET `/api/admin/complaints`
Query: `status`, `category`, `priority`, `sensitive` (bool), `needs_review` (bool), `q` (kata kunci pada teks tersamar; pencarian `ILIKE` di PostgreSQL), `sort` (`priority_desc` default | `created_desc` | `created_asc`), `page`, `page_size`.
Item:
```json
{
  "id": 12, "ticket_code": "K7M3QX2P", "status": "baru",
  "priority": "Tinggi", "sensitive": false, "needs_human_review": false,
  "categories": ["DSN", "AKD"], "summary": "...", "created_at": "...",
  "similar_count": 1
}
```
Urutan prioritas: Tinggi > Sedang > Rendah > null, lalu terbaru.

### GET `/api/admin/complaints/{id}`
```json
{
  "id": 12, "ticket_code": "...", "text_masked": "...", "status": "baru",
  "priority": "Sedang", "sensitive": false, "needs_human_review": false,
  "analysis": {
    "provider": "gemini", "model_name": "...", "prompt_version": "v1",
    "confidence": 0.82, "emotion": "frustrasi", "sarcasm": true,
    "priority_reason": "...", "summary": "...",
    "issues": [
      {"category": "DSN", "detail": "...", "entities": {"dosen": "DOSEN_1", "mata_kuliah": null, "unit": null, "waktu": "3 minggu"},
       "evidence_span": "...", "evidence_ok": true}
    ],
    "missing_info": []
  },
  "similar": [{"id": 5, "ticket_code": "...", "score": 0.91, "label": "duplikat"}],
  "reply": {"draft_text": "...", "final_text": null, "approved_at": null},
  "overrides": []
}
```

### PATCH `/api/admin/complaints/{id}`
Body (semua opsional): `{"status": "...", "priority": "...", "sensitive": true, "categories": ["AKD"]}`. Setiap perubahan dicatat di `overrides` dan `audit_logs`. 200 mengembalikan detail terbaru.

### POST `/api/admin/complaints/{id}/reanalyze`
Body: `{"provider": "gemini|openai|deepseek|null", "prompt_version": "v1|null"}` → membuat analisis baru, mengembalikan detail.

### POST `/api/admin/complaints/{id}/reply-draft`
Membuat/memperbarui draf. 409 jika keluhan sensitif (`{"error":{"code":"SENSITIVE_NO_AUTOREPLY",...}}`).

### POST `/api/admin/complaints/{id}/reply`
Body: `{"final_text": "..."}` → set `final_text`, `approved_by`, `approved_at`. Boleh dipakai untuk keluhan sensitif (admin menulis manual).

### GET `/api/admin/clusters`
`[{"id": 1, "label": null, "size": 3, "members": [{"id": 5, "ticket_code": "...", "similarity": 0.9}]}]`

### GET `/api/admin/stats/summary`
`{"total": 120, "new": 14, "high_priority": 9, "needs_review": 6, "sensitive": 3}`

### GET `/api/admin/stats/trends`
Query: `weeks=8`. Respons: `{"weeks": ["2026-W40", ...], "series": {"AKD": [3,5,...], "DSN": [...], ...}}`

## 5. Status code per kasus penting

| Kasus | Respons |
|---|---|
| Teks < 10 atau > 3000 karakter | 422 `VALIDATION_ERROR` |
| Tiket tidak ada | 404 `NOT_FOUND` |
| Tanpa/salah token | 401 `UNAUTHORIZED` |
| Terlalu sering | 429 `RATE_LIMITED` (+ header `Retry-After`) |
| Draf untuk keluhan sensitif | 409 `SENSITIVE_NO_AUTOREPLY` |
| LLM gagal saat kirim | 201 (tetap sukses), `needs_human_review=true` |

## 6. Kontrak untuk frontend

- Frontend tidak pernah memanggil LLM atau memegang kunci API.
- Semua pemanggilan lewat `frontend/src/lib/api.js` (satu tempat, penanganan 401 → logout).
- Perubahan endpoint/skema = ubah dokumen ini + kode di commit yang sama + catat di `15_DECISIONS_AND_GLOSSARY.md`.
