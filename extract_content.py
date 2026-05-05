"""
extract_content.py — One-time helper.

Reads every .html file in the PharmAvenir website folder, strips HTML tags,
and writes a structured content/data.json that powers the chatbot.

Run this whenever website content changes, then re-run build_db.py.
"""

from pathlib import Path
import json
import re
from bs4 import BeautifulSoup

# ---- CONFIG ----------------------------------------------------------------
WEBSITE_DIR = Path(
    r"C:\Users\RohitSharma\OneDrive - pharmaand GmbH\Rohit\AI Work\PharmaAvenir"
)
OUTPUT_FILE = Path(__file__).parent / "content" / "data.json"
SITE_BASE_URL = "https://rohit0994.github.io/pharmavenir"
# ----------------------------------------------------------------------------


def clean_text(text: str) -> str:
    """Collapse whitespace and strip junk."""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_page(html_path: Path) -> dict:
    """Return {page, url, title, content} for a single HTML file."""
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else html_path.stem
    body_text = clean_text(soup.get_text(separator=" "))

    return {
        "page": html_path.stem,
        "url": f"{SITE_BASE_URL}/{html_path.name}",
        "title": title,
        "content": body_text,
    }


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    pages = []
    for html_file in sorted(WEBSITE_DIR.glob("*.html")):
        page = extract_page(html_file)
        if page["content"]:
            pages.append(page)
            print(f"  + {html_file.name:30s}  {len(page['content']):>6d} chars")

    OUTPUT_FILE.write_text(json.dumps(pages, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nWrote {len(pages)} pages -> {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
