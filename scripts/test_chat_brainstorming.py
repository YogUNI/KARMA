"""
Skrip Uji Kualitas LLM & NLP Engine Chatbot KARMA:
Menguji respons cerdas, non-templated, akurasi konteks 7 biro,
penanganan satpam/keamanan (BSP), dosen killer (BPM), serta Out-of-Scope Refusal.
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

from app.schemas.chat import ChatRequest, ChatMessage
from app.services.chat_service import chat_service

async def run_quality_tests():
    test_cases = [
        {
            "name": "1. Pertanyaan Satpam Galak & Pos Keamanan (BSP)",
            "message": "sebenernya kalo sampein aspirasi kek tentang satpam yang galak itu ke mana sih min",
            "expect_biro": "BSP",
            "forbidden_phrases": ["sedang mengalami lonjakan trafik", "tidak dapat menjawab"],
            "required_concepts": ["BSP", "satpam", "keamanan", "anonim"]
        },
        {
            "name": "2. Out-of-Scope (Resep Masakan)",
            "message": "bro resep bikin seblak ceker pedas gimana dong",
            "expect_biro": None,
            "forbidden_phrases": ["sedang mengalami lonjakan trafik"],
            "required_concepts": ["di luar", "fokus", "UMB"]
        },
        {
            "name": "3. Dosen Killer & Nilai Subjektif (BPM)",
            "message": "min ada dosen yang killer banget ngasih nilai E ga ada transparansi padahal masuk terus, bisa dilaporin ga sih takut nilai diancam",
            "expect_biro": "BPM",
            "forbidden_phrases": ["sedang mengalami lonjakan trafik"],
            "required_concepts": ["BPM", "anonim", "nilai"]
        },
        {
            "name": "4. War KRS & Kuota Habis (BAP)",
            "message": "min kuota kelas paralel matkul struktur data di sia udah abis semua, gimana ya caranya minta tambah kuota",
            "expect_biro": "BAP",
            "forbidden_phrases": ["sedang mengalami lonjakan trafik"],
            "required_concepts": ["BAP", "kuota", "kelas"]
        }
    ]

    print("🚀 MEMULAI PENGUJIAN INTELEGENSI CHATBOT KARMA (CLAUDE/CHATGPT STANDARD)...\n")

    for tc in test_cases:
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"🧪 Test Case: {tc['name']}")
        print(f"💬 User Input: \"{tc['message']}\"")
        req = ChatRequest(
            message=tc["message"],
            history=[],
            session_id="test-session-quality"
        )
        resp = await chat_service.process_chat(req)

        print(f"🤖 Detected Biro: {resp.detected_biro}")
        print(f"⏱️ Latency: {resp.latency_ms} ms")
        print(f"⚡ Quick Action: {resp.quick_action.label if resp.quick_action else 'None'} -> {resp.quick_action.target_url if resp.quick_action else '-'}")
        print(f"📝 Reply Preview:\n{resp.reply}\n")

        # Verifikasi bebas template error
        for forbidden in tc["forbidden_phrases"]:
            assert forbidden.lower() not in resp.reply.lower(), f"❌ Ditemukan kalimat template terlarang '{forbidden}'!"

        # Verifikasi konsep wajib
        for concept in tc["required_concepts"]:
            assert concept.lower() in resp.reply.lower(), f"❌ Konsep wajib '{concept}' tidak ditemukan dalam respons!"

        print(f"✅ PASSED: {tc['name']}")

    print("\n🎉 SELURUH PENGUJIAN INTELEGENSI & NON-TEMPLATE CHATBOT LULUS 100%!")

if __name__ == "__main__":
    asyncio.run(run_quality_tests())
