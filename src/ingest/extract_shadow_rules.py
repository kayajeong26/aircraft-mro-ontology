import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = ROOT_DIR.parent

load_dotenv(ROOT_DIR / ".env")
load_dotenv()

RAW_DIR = ROOT_DIR / "data" / "tacit_raw"
OUT_JSON = ROOT_DIR / "data" / "extracted" / "scm_shadow_rules.json"

SHADOW_PROMPT = """You are an Aviation MRO Supply Chain Strategist (Palantir Deployment Strategist style).
Analyze the following field discussions (Reddit mechanics via search_web_index) and MRO industry articles.
Extract concrete "Field Supply Chain Shadow Rules" (암묵지 / 현실 병목 규칙) that MUST be modeled in our Synthetic Supply Chain Ontology (Layer 2) and AI Agent (Layer 3) so it reflects real aviation MRO reality.

Return ONLY JSON matching this schema:
{
  "shadow_rules": [
    {
      "id": "rule_snake_case",
      "category": "LeadTime | Compliance_8130 | Alternate_PMA_USM | Broker_Risk | Consumables_CureTime | MEL_Deferral | Cost_AOG",
      "title": "Concise Korean title",
      "field_reality": "1-2 sentence Korean explanation of what actually happens in the field",
      "ontology_modeling_spec": "Concrete rule/attribute to add to Layer 2 data & Layer 3 agent logic (in Korean)",
      "sources": ["filename1", "filename2"]
    }
  ]
}

TEXT:
"""


def main():
    docs = []
    for p in sorted(RAW_DIR.glob("*.md")):
        txt = p.read_text(encoding="utf-8")
        if "blocked by network security" in txt.lower() or len(txt) < 300:
            continue
        docs.append(f"=== SOURCE: {p.stem} ===\n{txt[:4500]}")
        print(f"[INCLUDE] {p.name} ({len(txt):,} chars)")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found")

    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=SHADOW_PROMPT + "\n\n".join(docs),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )

    rules = json.loads(resp.text)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(rules, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(rules.get('shadow_rules', []))} merged shadow rules to {OUT_JSON}")


if __name__ == "__main__":
    main()
