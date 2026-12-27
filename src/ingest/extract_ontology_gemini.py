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

IN_JSON = ROOT_DIR / "data" / "extracted" / "turbine_sections.json"
OUT_JSON = ROOT_DIR / "data" / "extracted" / "turbine_ontology_pilot.json"

EXTRACTION_PROMPT = """You are an Aviation MRO Ontology Engineer.
Extract a structured Knowledge Graph from the following FAA Powerplant Handbook pages (Turbine Section inspection, repair, and replacement).

Extract ONLY facts explicitly supported by the text. Use this exact JSON schema:
{
  "nodes": [
    {
      "id": "snake_case_unique_id (e.g. comp_turbine_blade)",
      "type": "System | Component | FailureMode | MaintenanceTask | Tooling | InspectionCriteria",
      "name": "Standard English technical name",
      "korean_name": "Concise Korean translation",
      "details": "Key specification, tolerance, or rule (in Korean, concise)",
      "source_pages": [418, 419]
    }
  ],
  "edges": [
    {
      "source": "node_id",
      "relation": "HAS_COMPONENT | EXHIBITS_FAILURE | REQUIRES_TASK | REQUIRES_PART | REQUIRES_TOOL | HAS_CRITERIA",
      "target": "node_id",
      "evidence": "Short verbatim quote or criterion (<= 20 words) with page number"
    }
  ]
}

Guidelines:
- Capture key turbine hot-section components (e.g., Combustion Chamber Liner, Fuel Nozzle, Turbine Disc, Turbine Blade, Fir-Tree Serrations, Nozzle Inlet Guide Vane, Exhaust Section, Shroud, Locking/Retaining hardware).
- Capture failure modes (e.g., stress rupture cracks, fretting, buckling, nicks, tip curling, sulfidation, burning, creep).
- Capture inspection/repair/replacement tasks, rejection/acceptance criteria (exact inch/clearance limits), and required tools or co-required parts/materials (e.g., marking materials, borescope, micrometers, balancing).
- Keep node IDs consistent across edges. Every edge source and target must exist in nodes.

TEXT:
"""


def main():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in environment or .env")

    with open(IN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    pages = []
    for sec in data["sections"]:
        for p in sec["pages"]:
            if 415 <= p["page"] <= 422:
                pages.append(f"--- PAGE {p['page']} ---\n{p['text']}")

    combined_text = "\n\n".join(pages)
    print(f"Loaded {len(pages)} pages (p.415-422), {len(combined_text):,} chars. Calling Gemini...")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=EXTRACTION_PROMPT + combined_text,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )

    ontology = json.loads(response.text)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(ontology, f, ensure_ascii=False, indent=2)

    nodes = ontology.get("nodes", [])
    edges = ontology.get("edges", [])
    print(f"Saved ontology to {OUT_JSON}")
    print(f"Extracted {len(nodes)} nodes and {len(edges)} edges.")

    by_type = {}
    for n in nodes:
        t = n.get("type", "Unknown")
        by_type[t] = by_type.get(t, 0) + 1
    print("Node counts by type:", by_type)


if __name__ == "__main__":
    main()
