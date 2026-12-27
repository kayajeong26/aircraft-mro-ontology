import json
import os
from pypdf import PdfReader

PDF_PATH = os.path.join("aircraft-mro-ontology", "data", "raw_pdfs", "amt_powerplant_handbook.pdf")
OUT_JSON = os.path.join("aircraft-mro-ontology", "data", "extracted", "turbine_sections.json")

SECTIONS = [
    {"id": "ch1_gas_turbine", "title": "Chapter 1: Gas Turbine Engines (Construction & Systems)", "start_page": 57, "end_page": 82},
    {"id": "ch10_turbine_maintenance", "title": "Chapter 10: Turbine Engine Inspection, Repair & Troubleshooting", "start_page": 368, "end_page": 433},
]


def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    reader = PdfReader(PDF_PATH)

    result = {
        "source": "FAA-H-8083-32B Aviation Maintenance Technician Handbook - Powerplant",
        "sections": [],
    }

    for sec in SECTIONS:
        pages = []
        for p in range(sec["start_page"], sec["end_page"] + 1):
            text = reader.pages[p - 1].extract_text() or ""
            pages.append({"page": p, "text": text.strip()})
        result["sections"].append({
            "id": sec["id"],
            "title": sec["title"],
            "start_page": sec["start_page"],
            "end_page": sec["end_page"],
            "page_count": len(pages),
            "pages": pages,
        })
        total_chars = sum(len(x["text"]) for x in pages)
        print(f"Extracted {sec['id']} (p.{sec['start_page']}-{sec['end_page']}, {len(pages)} pages, {total_chars:,} chars)")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Saved to {OUT_JSON}")


if __name__ == "__main__":
    main()
