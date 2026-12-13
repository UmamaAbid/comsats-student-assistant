"""Read every PDF in data/pdfs/ and print the page count per file."""

from pathlib import Path
from pypdf import PdfReader


def main():
    pdf_dir = Path("data/pdfs")
    if not pdf_dir.exists():
        print(f"Directory {pdf_dir} does not exist.")
        return

    pdf_files = sorted(list(pdf_dir.glob("*.pdf")))
    if not pdf_files:
        print(f"No PDF files found in {pdf_dir}.")
        return

    for pdf_path in pdf_files:
        try:
            reader = PdfReader(str(pdf_path))
            page_count = len(reader.pages)
            print(f"{pdf_path.name}: {page_count} pages")
        except Exception as e:
            print(f"Error reading {pdf_path.name}: {e}")


if __name__ == "__main__":
    main()
