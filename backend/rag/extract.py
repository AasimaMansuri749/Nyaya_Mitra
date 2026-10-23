"""Step 2 - turn every source document into plain text.

    python -m rag.extract            # tiers 1 and 2
    python -m rag.extract --tiers 1 2 3

Output: data/extracted/<id>.txt  (pages are separated by a form-feed "\f" so the
chunker can later tell which page a chunk came from).

PDF engine: PyMuPDF if installed, otherwise the `pdftotext` command-line tool.
Plain .txt files are copied; the CSV is turned into one readable paragraph per row.
"""
import argparse
import csv
import shutil
import subprocess
import sys

from . import config
from .manifest import active

try:                      # preferred engine
    import fitz           # PyMuPDF
except ImportError:
    fitz = None


def source_path(entry):
    root = {"corpus": config.CORPUS_DIR, "text": config.TEXT_DIR, "curated": config.CURATED_DIR}[entry["root"]]
    return root / entry["path"]


def pdf_to_text(path):
    """Return the PDF's text with pages separated by \\f."""
    if fitz is not None:
        with fitz.open(path) as doc:
            return "\f".join(page.get_text("text") for page in doc)
    exe = shutil.which("pdftotext")
    if not exe:
        sys.exit("Need PyMuPDF (pip install pymupdf) or the pdftotext tool to read PDFs.")
    out = subprocess.run([exe, "-enc", "UTF-8", str(path), "-"],
                         capture_output=True, check=True)
    return out.stdout.decode("utf-8", errors="replace")


def csv_to_text(path):
    """One paragraph per row, so each synthetic case becomes its own searchable unit."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    paras = []
    for r in rows:
        facts = "; ".join(f"{k.replace('_', ' ')}: {v}" for k, v in r.items())
        paras.append(facts)
    return "\n\n".join(paras)


def extract_one(entry):
    path = source_path(entry)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return pdf_to_text(path)
    if suffix == ".csv":
        return csv_to_text(path)
    return path.read_text(encoding="utf-8", errors="replace")


def main(tiers):
    config.EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"PDF engine: {'PyMuPDF' if fitz else 'pdftotext'}")
    print(f"{'id':<38}{'chars':>10}  note")
    for entry in active(tiers):
        path = source_path(entry)
        if not path.exists():
            print(f"{entry['id']:<38}{'-':>10}  MISSING FILE: {path}")
            continue
        text = extract_one(entry)
        (config.EXTRACTED_DIR / f"{entry['id']}.txt").write_text(text, encoding="utf-8")
        pages = text.count("\f") + 1
        flag = "  <-- very little text, maybe scanned" if len(text) / pages < 200 else ""
        print(f"{entry['id']:<38}{len(text):>10}  {pages} pages{flag}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiers", type=int, nargs="+", default=[1, 2])
    main(ap.parse_args().tiers)
