"""Validate DTDL v3 JSON-LD interfaces and sample twin graph integrity."""

import json
import re
import sys
from pathlib import Path

DTMI_PATTERN = re.compile(r"^dtmi:[A-Za-z0-9_:]+;[1-9][0-9]*$")
VALID_CONTENT_TYPES = {"Property", "Telemetry", "Relationship", "Component", "Command"}

ROOT_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT_DIR / "ontology" / "model"
SAMPLE_FILE = ROOT_DIR / "ontology" / "samples" / "hl8022_twin_graph.json"


def validate_models() -> dict:
    interfaces = {}
    model_files = sorted(MODEL_DIR.glob("*.json"))
    if not model_files:
        raise ValueError(f"No DTDL model files found in {MODEL_DIR}")

    for path in model_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("@context") != "dtmi:dtdl:context;3":
            raise ValueError(f"{path.name}: @context must be dtmi:dtdl:context;3")
        if data.get("@type") != "Interface":
            raise ValueError(f"{path.name}: @type must be Interface")
        dtmi = data.get("@id", "")
        if not DTMI_PATTERN.match(dtmi):
            raise ValueError(f"{path.name}: invalid DTMI '{dtmi}'")
        if dtmi in interfaces:
            raise ValueError(f"Duplicate DTMI '{dtmi}'")

        for item in data.get("contents", []):
            ctype = item.get("@type")
            if ctype not in VALID_CONTENT_TYPES:
                raise ValueError(f"{path.name}: invalid content @type '{ctype}'")
            if not item.get("name"):
                raise ValueError(f"{path.name}: content item missing 'name'")

        interfaces[dtmi] = data

    # Verify extends and relationship targets resolve to known interfaces
    for dtmi, data in interfaces.items():
        ext = data.get("extends")
        if ext:
            ext_list = ext if isinstance(ext, list) else [ext]
            for parent_id in ext_list:
                if parent_id not in interfaces:
                    raise ValueError(f"{dtmi}: unresolved extends target '{parent_id}'")
        for item in data.get("contents", []):
            if item.get("@type") == "Relationship":
                target = item.get("target")
                if target and target not in interfaces:
                    raise ValueError(f"{dtmi}.{item['name']}: unresolved target '{target}'")

    return interfaces


def validate_sample(interfaces: dict) -> int:
    sample = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
    twins = sample.get("twins", [])
    rels = sample.get("relationships", [])

    twin_ids = set()
    for twin in twins:
        tid = twin.get("$dtId")
        model_id = twin.get("$metadata", {}).get("$model")
        if not tid or model_id not in interfaces:
            raise ValueError(f"Sample twin '{tid}' references unknown model '{model_id}'")
        twin_ids.add(tid)

    for rel in rels:
        src = rel.get("$sourceId")
        dst = rel.get("$targetId")
        if src not in twin_ids or dst not in twin_ids:
            raise ValueError(f"Sample relationship {src} -> {dst} references missing twin ID")

    return len(twins)


def main() -> int:
    interfaces = validate_models()
    twin_count = validate_sample(interfaces)
    print(f"DTDL validation passed: {len(interfaces)} interfaces, {twin_count} sample twins.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
