"""
Skrip Verifikasi Integritas Step 25 & 26:
Menguji kelengkapan berkas prompt chatbot_v1.txt, karma_faq.json, dan chatbot_fewshot_v1.json (12 skenario).
"""

import json
import sys
from pathlib import Path

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8')

def test_chatbot_assets():
    root = Path(__file__).resolve().parent.parent
    prompts_dir = root / "prompts"
    knowledge_dir = prompts_dir / "knowledge"

    # 1. Periksa berkas prompt utama
    prompt_file = prompts_dir / "chatbot_v1.txt"
    assert prompt_file.exists(), "prompts/chatbot_v1.txt harus ada!"
    prompt_text = prompt_file.read_text(encoding="utf-8")
    assert len(prompt_text) > 5000, "Prompt teks harus komprehensif (>5000 karakter)!"
    print(f"✅ prompts/chatbot_v1.txt terverifikasi ({len(prompt_text)} karakter)")

    # Periksa pilar-pilar penting dalam prompt
    required_keywords = [
        "KARMA AI Assistant",
        "DYNAMIC TONE MIRRORING",
        "MESIN DEKODER MORFOLOGI",
        "KAMUS NORMALISASI SINGKATAN",
        "BSP", "BAP", "BPM", "BTI", "BAK", "BIMA", "PPKS",
        "OUT-OF-SCOPE REFUSAL",
        "ZERO SPECULATION",
        "PROTOKOL DARURAT KASUS SENSITIF",
        "DEKOMPOSISI MULTI-MASALAH",
        "FORMAT OUTPUT RESMI"
    ]
    for kw in required_keywords:
        assert kw in prompt_text, f"Keyword penting '{kw}' wajib ada di prompt!"
    print("✅ Seluruh 13 komponen wajib guardrail, morfologi & multi-issue ada di prompt")

    # 2. Periksa karma_faq.json
    faq_file = knowledge_dir / "karma_faq.json"
    assert faq_file.exists(), "karma_faq.json harus ada!"
    with open(faq_file, "r", encoding="utf-8") as f:
        faq_data = json.load(f)
    assert "system_identity" in faq_data
    assert "privacy_and_security" in faq_data
    assert "workflow_steps" in faq_data
    assert "sla_resolution_time" in faq_data
    assert "operating_hours" in faq_data
    assert "emergency_ppks_hotline" in faq_data
    assert "top_faqs" in faq_data
    assert len(faq_data["top_faqs"]) >= 10, "Harus ada minimal 10 FAQ terpopuler!"
    print(f"✅ prompts/knowledge/karma_faq.json valid JSON dengan {len(faq_data)} seksi & {len(faq_data['top_faqs'])} Top FAQ")

    # 3. Periksa chatbot_fewshot_v1.json (12 skenario)
    fewshot_file = prompts_dir / "chatbot_fewshot_v1.json"
    assert fewshot_file.exists(), "chatbot_fewshot_v1.json harus ada!"
    with open(fewshot_file, "r", encoding="utf-8") as f:
        fewshot_data = json.load(f)
    assert len(fewshot_data) >= 12, "Harus ada minimal 12 skenario fewshot!"
    
    scenarios = [item["scenario"] for item in fewshot_data]
    print(f"✅ prompts/chatbot_fewshot_v1.json valid dengan {len(fewshot_data)} skenario:")
    for s in scenarios:
        print(f"   • {s}")

    # Validasi cakupan 7 biro di fewshot
    detected_biros = {item["assistant_output"]["detected_biro"] for item in fewshot_data}
    all_7_biros = {"BSP", "BAP", "BPM", "BTI", "BAK", "BIMA", "PPKS"}
    assert all_7_biros.issubset(detected_biros), f"Seluruh 7 biro wajib terwakili di fewshot! Ditemukan: {detected_biros}"
    print("✅ Seluruh 7 biro resmi UMB (BSP, BAP, BPM, BTI, BAK, BIMA, PPKS) terwakili di fewshot")

    # Validasi tone user
    tones = {item["assistant_output"]["user_tone"] for item in fewshot_data}
    assert {"santai", "formal", "panik_marah", "sarkas"}.issubset(tones), "Seluruh variasi tone wajib ada!"
    print("✅ Seluruh 4 variasi user tone (santai, formal, panik_marah, sarkas) terwakili")

    # Validasi quick action types
    action_types = {item["assistant_output"]["quick_action"]["type"] for item in fewshot_data if item["assistant_output"]["quick_action"]}
    assert {"create_complaint", "track_ticket", "contact_ppks"}.issubset(action_types)
    print("✅ Seluruh quick action types (create_complaint, track_ticket, contact_ppks) tervalidasi")

if __name__ == "__main__":
    test_chatbot_assets()
    print("\n🎉 AUDIT STEP 25 & STEP 26 LULUS 100% SECARA MAKSIMAL DAN PARIPURNA!")
