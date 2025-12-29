import os
import json
import random
import time

class LLMClient:
    def __init__(self):
        self.mock_mode = os.getenv("MOCK_LLM", "true").lower() == "true"
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY")

    def translate_segment(self, segment_id: str, text: str, glossary_map: dict = None) -> dict:
        if self.mock_mode:
            time.sleep(0.5) # Simulate latency

            # Simple simulation of Glossary Tagging
            # If text contains "nerveux", we pretend it was tagged [[TERM:NERVEUX:SG]]
            # and translated to "nervous"
            glossary_applied = False
            notes = "Mock translation generated."

            translated_text = text
            if "nerveux" in text.lower():
                translated_text = translated_text.replace("nerveux", "nervous").replace("Nerveux", "Nervous")
                notes += " Glossary term 'nerveux' applied."
                glossary_applied = True

            translated_text = f"[MOCK] {translated_text}"

            return {
                "segment_id": segment_id,
                "translation_en": translated_text,
                "notes": notes,
                "placeholder_check": {
                    "missing_placeholders": [],
                    "extra_placeholders": []
                }
            }
        else:
            # TODO: Implement actual OpenAI call
            # 1. Apply Glossary Tags to `text`
            # 2. Call OpenAI
            # 3. De-tag (replace placeholders)
            return {
                "segment_id": segment_id,
                "translation_en": f"[REAL TRANSLATION NOT IMPLEMENTED] {text}",
                "notes": "API call not implemented yet.",
                "placeholder_check": {}
            }

    def review_segment(self, segment_id: str, source_fr: str, translation_en: str) -> dict:
        if self.mock_mode:
            time.sleep(0.5)
            # Randomly generate an issue
            has_issue = random.choice([True, False])
            issues = []
            if has_issue:
                issues.append({
                    "type": "style",
                    "severity": "minor",
                    "source_quote": source_fr[:20] if len(source_fr) > 20 else source_fr,
                    "problem": "Style could be more formal.",
                    "suggested_fix": "Consider rephrasing."
                })

            return {
                "segment_id": segment_id,
                "risk": "low" if not issues else "medium",
                "issues": issues,
                "suggested_translation_en": translation_en + " (Improved)" if issues else None
            }
        else:
             # TODO: Implement actual Gemini call
             return {
                "segment_id": segment_id,
                "risk": "unknown",
                "issues": [],
                "suggested_translation_en": None
             }

llm_client = LLMClient()
