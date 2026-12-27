import os
import urllib.request

PDF_URL = "https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf"
OUT_PATH = os.path.join("aircraft-mro-ontology", "data", "raw_pdfs", "amt_powerplant_handbook.pdf")


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    if os.path.exists(OUT_PATH) and os.path.getsize(OUT_PATH) > 100_000:
        print(f"Already downloaded: {OUT_PATH} ({os.path.getsize(OUT_PATH)} bytes)")
        return

    print(f"Downloading {PDF_URL} -> {OUT_PATH} ...")
    req = urllib.request.Request(PDF_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as resp, open(OUT_PATH, "wb") as f:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            f.write(chunk)
    print(f"Done! Saved {os.path.getsize(OUT_PATH):,} bytes to {OUT_PATH}")


if __name__ == "__main__":
    main()
