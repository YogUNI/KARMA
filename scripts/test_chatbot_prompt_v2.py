"""
Skrip Verifikasi Integritas Sub-Step C-2:
Menguji kelengkapan dan validitas berkas:
1. prompts/chatbot_v2.txt (Katalog 11 Biro Resmi UMB & Dynamic Tone Mirroring)
2. prompts/chatbot_fewshot_v2.json (14 Skenario Multi-Turn 11 Biro UMB)
3. prompts/knowledge/karma_faq.json (Direktori 11 Biro & 16 Top FAQs)
"""

import json
import sys
from pathlib import Path

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8')

def test_chatbot_assets_v2():
    root = Path(__file__).resolve().parent.parent
    prompts_dir = root / "prompts"
    knowledge_dir = prompts_dir / "knowledge"

    print("=" * 70)
    print("🔍 AUDIT INTEGRITAS ASSETS CHATBOT V2 (SUB-STEP C-2)")
    print("=" * 70)

    # 1. Periksa berkas prompt utama v2
    prompt_file = prompts_dir / "chatbot_v2.txt"
    assert prompt_file.exists(), "prompts/chatbot_v2.txt harus ada!"
    prompt_text = prompt_file.read_text(encoding="utf-8")
    assert len(prompt_text) > 4000, f"Prompt teks harus komprehensif! Ukuran: {len(prompt_text)}"
    print(f"✅ prompts/chatbot_v2.txt terverifikasi ({len(prompt_text)} karakter)")

    # Periksa 11 Biro Resmi UMB di dalam prompt v2
    all_11_biros = {
        "BSP", "BAP", "ULT", "BPM", "BTI", "BAK",
        "DITMAWA", "PPKS", "HUMAS", "PERPUS", "BKP"
    }
    for biro in all_11_biros:
        assert biro in prompt_text, f"Biro resmi '{biro}' wajib tercantum di prompts/chatbot_v2.txt!"
    print(f"✅ Seluruh 11 Biro Resmi UMB {all_11_biros} tercakup di prompt v2")

    # Periksa prinsip-prinsip penting
    core_principles = [
        "KARMA AI Assistant",
        "Sobat Kampus UMB",
        "DYNAMIC TONE MIRRORING",
        "DILARANG KERAS FORMAT MAKALAH",
        "OUT-OF-SCOPE REFUSAL",
        "FORMAT OUTPUT RESMI",
        "Zero Real PII",
    ]
    for cp in core_principles:
        assert cp in prompt_text, f"Prinsip penting '{cp}' wajib ada di prompt v2!"
    print("✅ Seluruh guardrails, Dynamic Tone Mirroring, dan anti-template valid")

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
    assert "bureau_directory" in faq_data
    assert "top_faqs" in faq_data

    faq_biros = set(faq_data["bureau_directory"].keys())
    assert all_11_biros.issubset(faq_biros), f"11 Biro wajib ada di FAQ directory! Ditemukan: {faq_biros}"
    assert len(faq_data["top_faqs"]) >= 15, f"Minimal 15 Top FAQ! Ditemukan: {len(faq_data['top_faqs'])}"
    print(f"✅ prompts/knowledge/karma_faq.json valid JSON ({len(faq_biros)} biro & {len(faq_data['top_faqs'])} Top FAQ)")

    # 3. Periksa chatbot_fewshot_v2.json (14 skenario)
    fewshot_file = prompts_dir / "chatbot_fewshot_v2.json"
    assert fewshot_file.exists(), "chatbot_fewshot_v2.json harus ada!"
    with open(fewshot_file, "r", encoding="utf-8") as f:
        fewshot_data = json.load(f)
    assert len(fewshot_data) >= 14, f"Harus ada minimal 14 skenario fewshot! Ditemukan: {len(fewshot_data)}"

    scenarios = [item["scenario"] for item in fewshot_data]
    print(f"✅ prompts/chatbot_fewshot_v2.json valid dengan {len(fewshot_data)} skenario multi-turn:")
    for s in scenarios:
        biro = next((item["assistant_output"]["detected_biro"] for item in fewshot_data if item["scenario"] == s), None)
        print(f"   • {s:<35} -> Biro: {str(biro)}")

    # Validasi cakupan 11 biro di fewshot
    detected_biros = {
        item["assistant_output"]["detected_biro"]
        for item in fewshot_data
        if item["assistant_output"]["detected_biro"] is not None
    }
    assert all_11_biros.issubset(detected_biros), (
        f"Seluruh 11 biro wajib terwakili di fewshot! Ditemukan: {detected_biros}, Kurang: {all_11_biros - detected_biros}"
    )
    print(f"✅ Seluruh 11 biro resmi UMB ({len(all_11_biros)} unit) terwakili di fewshot v2")

    # Validasi variasi tone
    tones = {item["assistant_output"]["user_tone"] for item in fewshot_data}
    assert {"santai", "formal", "panik_marah", "sarkas"}.issubset(tones), f"Tone kurang! Ditemukan: {tones}"
    print(f"✅ Seluruh 4 variasi user tone ({tones}) terwakili")

    # Validasi quick action types
    action_types = {
        item["assistant_output"]["quick_action"]["type"]
        for item in fewshot_data
        if item["assistant_output"]["quick_action"]
    }
    assert {"create_complaint", "contact_ppks"}.issubset(action_types)
    print(f"✅ Quick actions tervalidasi ({action_types})")

if __name__ == "__main__":
    test_chatbot_assets_v2()
    print("\n🎉 AUDIT SUB-STEP C-2 LULUS 100% PARIPURNA (11 BIRO RESMI UMB TERVERIFIKASI)!")
