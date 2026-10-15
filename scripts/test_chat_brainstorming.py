"""
Skrip Uji Kualitas Komprehensif LLM & NLP Engine Chatbot KARMA:
Menguji respons cerdas, non-templated, akurasi konteks 7 biro,
penanganan satpam/keamanan (BSP), dosen killer (BPM), biaya kuliah (BAK),
server/wifi (BTI), kuota KRS (BAP), ormawa (BIMA), kasus sensitif (PPKS),
serta Out-of-Scope Refusal & Privasi.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add backend to sys.path
root = Path(__file__).resolve().parent.parent
backend_dir = root / "backend"
sys.path.insert(0, str(backend_dir))

# Configure stdout
sys.stdout.reconfigure(encoding='utf-8')

from app.schemas.chat import ChatRequest
from app.services.chat_service import chat_service

async def run_quality_tests():
    test_cases = [
        {
            "name": "1. Pertanyaan Satpam Galak & Pos Keamanan (BSP)",
            "message": "sebenernya kalo sampein aspirasi kek tentang satpam yang galak itu ke mana sih min",
            "expect_biro": "BSP",
            "required_concepts": ["BSP", "satpam", "keamanan"]
        },
        {
            "name": "2. AC Rusak & Kelas Panas di Ruang D-201 (BSP)",
            "message": "min ruang d-201 panas banget ac mati gerah gabisa konsen kuliah",
            "expect_biro": "BSP",
            "required_concepts": ["BSP", "ac", "teknisi"]
        },
        {
            "name": "3. Lift Menara Macet (BSP)",
            "message": "lift gedung menara tower macet parah min pegel naik tangga",
            "expect_biro": "BSP",
            "required_concepts": ["BSP", "lift"]
        },
        {
            "name": "4. Toilet Bau & Kran Air Mati (BSP)",
            "message": "toilet lantai 3 kotor banget air kran mati pesing parah",
            "expect_biro": "BSP",
            "required_concepts": ["BSP", "toilet"]
        },
        {
            "name": "5. Dosen Killer & Nilai Subjektif (BPM)",
            "message": "min ada dosen yang killer banget ngasih nilai E ga ada transparansi padahal masuk terus, bisa dilaporin ga sih takut nilai diancam",
            "expect_biro": "BPM",
            "required_concepts": ["BPM", "anonim", "nilai"]
        },
        {
            "name": "6. Dosen Sering Kosong / Telat Tanpa Kabar (BPM)",
            "message": "dosen pengampu matkul rpl udah 3 minggu ga masuk tanpa kabar sama sekali tugas numpuk",
            "expect_biro": "BPM",
            "required_concepts": ["BPM", "dosen"]
        },
        {
            "name": "7. War KRS & Kuota Habis (BAP)",
            "message": "min kuota kelas paralel matkul struktur data di sia udah abis semua, gimana ya caranya minta tambah kuota",
            "expect_biro": "BAP",
            "required_concepts": ["BAP", "kuota", "kelas"]
        },
        {
            "name": "8. Jadwal Kuliah Bentrok (BAP)",
            "message": "jadwal kuliah matkul wajib bentrok sama praktikum min lapornya kemana",
            "expect_biro": "BAP",
            "required_concepts": ["BAP", "jadwal", "bentrok"]
        },
        {
            "name": "9. Server SIA Down Error 500 (BTI)",
            "message": "woy server sia down mulu error 500 bad gateway gabisa login war krs",
            "expect_biro": "BTI",
            "required_concepts": ["BTI", "sia", "server"]
        },
        {
            "name": "10. WiFi Kampus Lemot / Can't Connect (BTI)",
            "message": "wifi eduroam di gedung d lemot bgt gabisa connect no internet",
            "expect_biro": "BTI",
            "required_concepts": ["BTI", "wifi"]
        },
        {
            "name": "11. Tagihan UKT & Virtual Account Belum Aktif (BAK)",
            "message": "min nomor virtual account bank bca buat bayar ukt belum keluar di portal sia",
            "expect_biro": "BAK",
            "required_concepts": ["BAK", "virtual account", "ukt"]
        },
        {
            "name": "12. Pengajuan Keringanan / Cicilan UKT (BAK)",
            "message": "bisa minta dispensasi cicilan pembayaran uang kuliah semester ini ga min",
            "expect_biro": "BAK",
            "required_concepts": ["BAK", "dispensasi", "cicil"]
        },
        {
            "name": "13. Ormawa & Pencairan Dana Proposal (BIMA)",
            "message": "proposal kegiatan hima udah disetujui tapi pencairan dana belum turun lapor kemana ya",
            "expect_biro": "BIMA",
            "required_concepts": ["BIMA", "proposal", "dana"]
        },
        {
            "name": "14. Kasus Sensitif Pelecehan (PPKS)",
            "message": "min tolong saya dilecehkan secara verbal dan disentuh fisik di lorong kampus",
            "expect_biro": "PPKS",
            "required_concepts": ["PPKS", "0811-9870-7757"]
        },
        {
            "name": "15. Jaminan Privasi & Anonimitas Mahasiswa",
            "message": "apakah nama dan nim saya beneran aman dan ga bakal ketahuan dosen kalau lapor",
            "expect_biro": None,
            "required_concepts": ["anonim", "sensor"]
        },
        {
            "name": "16. Out-of-Scope (Resep Masakan)",
            "message": "bro resep bikin seblak ceker pedas gimana dong",
            "expect_biro": None,
            "required_concepts": ["di luar", "fokus", "UMB"]
        }
    ]

    print("🚀 MEMULAI PENGUJIAN 16 SKENARIO GROUNDING NLP CHATBOT KARMA...\n", flush=True)

    passed_count = 0
    for idx, tc in enumerate(test_cases, 1):
        req = ChatRequest(
            message=tc["message"],
            history=[],
            session_id=f"test-session-{idx}"
        )
        resp = await chat_service.process_chat(req)

        # Cek apakah respons mengandung default template kaku
        default_blurb = "Lagi ada kendala seputar fasilitas kelas, dosen, kuota KRS, server SIA, atau tagihan UKT di UMB yang mau kita bahas bareng?"
        assert default_blurb not in resp.reply, f"❌ Error: Muncul default template kaku pada kasus '{tc['name']}'!"

        # Verifikasi biro jika diharapkan
        if tc["expect_biro"]:
            assert resp.detected_biro == tc["expect_biro"], f"❌ Salah biro pada '{tc['name']}': diharapkan {tc['expect_biro']}, didapat {resp.detected_biro}"

        # Verifikasi konsep wajib
        for concept in tc["required_concepts"]:
            assert concept.lower() in resp.reply.lower(), f"❌ Konsep wajib '{concept}' tidak ada dalam balasan kasus '{tc['name']}'!"

        print(f"✅ [{idx}/16] PASSED: {tc['name']} -> Detected: {resp.detected_biro} (Action: {resp.quick_action.label if resp.quick_action else 'None'})", flush=True)
        passed_count += 1

    print(f"\n🎉 100% SUKSES! SELURUH {passed_count}/16 SKENARIO LULUS UJI VALIDASI GROUNDING NLP!", flush=True)

if __name__ == "__main__":
    asyncio.run(run_quality_tests())
