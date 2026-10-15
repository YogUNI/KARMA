"""
Skrip Verifikasi Integritas Step 25:
Menguji kelengkapan berkas prompt chatbot_v1.txt, karma_faq.json, dan chatbot_fewshot_v1.json.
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
    assert len(prompt_text) > 1000, "Prompt teks harus komprehensif!"
    print(f"✅ prompts/chatbot_v1.txt terverifikasi ({len(prompt_text)} karakter)")

    # Periksa pilar-pilar penting dalam prompt
    required_keywords = [
        "KARMA AI Assistant",
        "DYNAMIC TONE MIRRORING",
        "MESIN DEKODER MORFOLOGI",
        "BSP", "BAP", "BPM", "BTI", "BAK", "BIMA", "PPKS",
        "OUT-OF-SCOPE REFUSAL",
        "ZERO SPECULATION",
        "PROTOKOL DARURAT KASUS SENSITIF",
        "FORMAT OUTPUT RESMI"
    ]
    for kw in required_keywords:
        assert kw in prompt_text, f"Keyword penting '{kw}' wajib ada di prompt!"
    print("✅ Seluruh 11 komponen wajib guardrail & morfologi ada di prompt")

    # 2. Periksa karma_faq.json
    faq_file = knowledge_dir / "karma_faq.json"
    assert faq_file.exists(), "karma_faq.json harus ada!"
    with open(faq_file, "r", encoding="utf-8") as f:
        faq_data = json.load(f)
    assert "system_identity" in faq_data
    assert "privacy_and_security" in faq_data
    assert "workflow_steps" in faq_data
    assert "sla_resolution_time" in faq_data
    assert "emergency_ppks_hotline" in faq_data
    print(f"✅ prompts/knowledge/karma_faq.json valid JSON dengan {len(faq_data)} seksi utama")

    # 3. Periksa chatbot_fewshot_v1.json
    fewshot_file = prompts_dir / "chatbot_fewshot_v1.json"
    assert fewshot_file.exists(), "chatbot_fewshot_v1.json harus ada!"
    with open(fewshot_file, "r", encoding="utf-8") as f:
        fewshot_data = json.load(f)
    assert len(fewshot_data) >= 8, "Minimal harus ada 8 skenario fewshot!"
    
    scenarios = [item["scenario"] for item in fewshot_data]
    print(f"✅ prompts/chatbot_fewshot_v1.json valid dengan {len(fewshot_data)} skenario:")
    for s in scenarios:
        print(f"   • {s}")

    # Periksa struktur output assistant di setiap fewshot
    for item in fewshot_data:
        out = item["assistant_output"]
        assert "reply" in out
        assert "detected_biro" in out
        assert "user_tone" in out
        assert "suggested_followups" in out
        assert "quick_action" in out
    print("✅ Seluruh skenario fewshot memiliki struktur JSON yang presisi")

if __name__ == "__main__":
    test_chatbot_assets()
    print("\n🎉 STEP 25 VERIFIKASI 100% SUKSES DAN MEMENUHI SELURUH SYARAT!")
