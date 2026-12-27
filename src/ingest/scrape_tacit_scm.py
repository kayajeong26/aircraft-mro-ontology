import json
import os
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_DIR = ROOT_DIR.parent

load_dotenv(ROOT_DIR / ".env")
load_dotenv()

RAW_DIR = ROOT_DIR / "data" / "tacit_raw"
OUT_JSON = ROOT_DIR / "data" / "extracted" / "scm_shadow_rules.json"

SOURCES = [
    {
        "slug": "reddit_aog_parts_1",
        "kind": "reddit",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEIU180W8vdzMOsetQJxO4ouEEX4wdvtby_HR-CjSuPondZY529TllGFcnmBAFjK6H_FeVKRGtBUEzLTB8JmwnW75vf4lHKUV1tOLOLkxcX8yPc9A1_bRLONtTU4KNiS8tPuRJjlsZjWviUV9OvQJBNmbDavWWUkaL8LLQkg5ugkBew1_8R7iuDGoS9svuZInlEj520uak-GZC7ZhFEj4MB",
    },
    {
        "slug": "reddit_aog_parts_2",
        "kind": "reddit",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFpvU5l_FfcQpl5oBkkOxuZTrzV1tVIibQmaSjjkBEtmdZ2BDFQdpWEN58Rb0-4w6Lm5zAN80OefmMjwuRLO8v_ya3WK-ecCeyw3hLl5PdoQwB2wBvbjGjwclv2wJZ113KRP8lq1autKItVlqjuHBAVeMgKbhUGnPPDbOuTu3QDBo71Zmqf1LDE2uPWubUkEw==",
    },
    {
        "slug": "reddit_brokers_8130",
        "kind": "reddit",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHOKaNCFOpjr9xE9CE14RpC_zYPZ0ri4v2HlWJZssT3xKVClgCpRtfao9ze6WOX9HO3C89DEMksjGVdsfX2n3OEz-k-BwvI6XHgWByZRhBpl3C24kGMzHCUbyMSFinYyXlC3XP0c7hOww9Kskxx_HCxKj63AFLbhOGEHfU3olVL7wJM3KLzM1pUsJppRw==",
    },
    {
        "slug": "industry_gatelesis_aog_usm",
        "kind": "article",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHGhSSLZ00-K8261rU7SUbje8bAn1r7kHK_2YCHMiwp4a5au1qMARQSpAnWaOvwbDTg765MDsfAbOafWUPTFafDm7NaZrtdvWZnMnVCMCp3F0omcpCo32HkvM7Wa8uXZ-g41dGZ__VI0nyBqPut0fFPQiByPd9LK7NOQzpgaIvvsIxPUFgoh7gh0jg=",
    },
    {
        "slug": "industry_caplogistics_8130",
        "kind": "article",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGKiaWIC0JoQqXWLWxI3Jr5yUkwE0LAHShZr7JtI6dAjmHxbcJZ0k6wz6KBAXdff9ZzxwhzuZghyzk2iovpQoCqc2oSHTnsuovvoGr1AwnQEjo0ayFN36c7GTp28rCRUPM07RNvl5atVzM4J0IQk86btbzHcQTDD9YB8_OVUhMOs5cJVf2FHyzDPWeWV8uAx_OGVD1_q-pdVQ==",
    },
    {
        "slug": "industry_apas1_pma_8130",
        "kind": "article",
        "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFQRoj45n04UvQdYceJfpIf99ZPjcEVXa7HTNTnGlW3_xUXdbJNKOoDvOHzXX-oNy52yOaCNDVaJJ4YoSh6LFEe4vOG1ZQolki9ggVc5PC-dFKkNSIfbk-nqDsD7xerWzqrb86rFbkY3dVsJUndo93m-nNenL4zE4IzqSvO5Ar6m1jBsj5qaA==",
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}


def html_to_clean_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "header"]):
        tag.decompose()
    title = soup.title.get_text(strip=True) if soup.title else ""
    text = soup.get_text(separator="\n")
    lines = [l.strip() for l in text.splitlines() if len(l.strip()) > 20]
    return f"# {title}\n\n" + "\n".join(lines[:150])


def fetch_clean_text(url: str, kind: str) -> tuple[str, str]:
    resp = requests.get(url, headers=HEADERS, allow_redirects=True, timeout=20)
    final_url = resp.url

    if kind == "reddit" and "reddit.com" in final_url:
        old_url = final_url.replace("www.reddit.com", "old.reddit.com")
        r_old = requests.get(old_url, headers=HEADERS, timeout=20)
        txt = html_to_clean_text(r_old.text)
        if len(txt) >= 300:
            return old_url, txt

        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page()
            page.goto(old_url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(2500)
            rendered_html = page.content()
            browser.close()
        return old_url, html_to_clean_text(rendered_html)

    txt = html_to_clean_text(resp.text)
    if len(txt) >= 300:
        return final_url, txt

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(final_url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)
        rendered_html = page.content()
        browser.close()
    return final_url, html_to_clean_text(rendered_html)


SHADOW_PROMPT = """You are an Aviation MRO Supply Chain Strategist (Palantir Deployment Strategist style).
Analyze the following scraped field discussions (Reddit mechanics) and MRO industry articles.
Extract concrete "Field Supply Chain Shadow Rules" (암묵지 / 현실 병목 규칙) that MUST be modeled in our Synthetic Supply Chain Ontology (Layer 2) and AI Agent (Layer 3) so it reflects real aviation MRO reality rather than naive textbook assumptions.

Return ONLY JSON matching this schema:
{
  "shadow_rules": [
    {
      "id": "rule_snake_case",
      "category": "LeadTime | Compliance_8130 | Alternate_PMA_USM | Broker_Risk | Hazmat_Logistics | Cost_AOG",
      "title": "Concise Korean title",
      "field_reality": "1-2 sentence Korean explanation of what actually happens in the field",
      "ontology_modeling_spec": "Concrete rule/attribute to add to Layer 2 data & Layer 3 agent logic (in Korean)",
      "sources": ["slug1", "slug2"]
    }
  ]
}

TEXT:
"""


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    collected = []

    for src in SOURCES:
        try:
            final_url, text = fetch_clean_text(src["url"], src["kind"])
            out_md = RAW_DIR / f"{src['slug']}.md"
            out_md.write_text(f"Source: {final_url}\n\n{text}", encoding="utf-8")
            print(f"[OK] {src['slug']} -> {len(text):,} chars ({final_url[:60]}...)")
            collected.append(f"=== SOURCE: {src['slug']} ({final_url}) ===\n{text[:4000]}")
        except Exception as e:
            print(f"[WARN] {src['slug']} failed: {e}")

    if not collected:
        raise RuntimeError("No sources could be scraped.")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found")

    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=SHADOW_PROMPT + "\n\n".join(collected),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1,
        ),
    )

    rules = json.loads(resp.text)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(rules, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(rules.get('shadow_rules', []))} shadow rules to {OUT_JSON}")


if __name__ == "__main__":
    main()
