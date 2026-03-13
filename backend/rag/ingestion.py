"""PDF ingestion pipeline: PyMuPDF extraction + ChromaDB storage."""

import os
import re
import pymupdf
from pathlib import Path

from backend.config import settings
from backend.rag.chroma_client import get_collection


def extract_text_from_pdf(pdf_path: str) -> str:
    doc = pymupdf.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text() + "\n"
    doc.close()
    return text


def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> list[str]:
    chunk_size = chunk_size or settings.CHUNK_SIZE
    overlap = overlap or settings.CHUNK_OVERLAP

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        # Try to break at sentence boundary
        if end < len(text):
            last_period = chunk.rfind(". ")
            if last_period > chunk_size * 0.5:
                end = start + last_period + 2
                chunk = text[start:end]

        chunks.append(chunk.strip())
        start = end - overlap

    return [c for c in chunks if len(c.strip()) > 50]


def extract_metadata_from_filename(filename: str) -> dict:
    """Extract author and year from filename patterns like 'Author (2023) Title.pdf'."""
    meta = {"filename": filename}

    year_match = re.search(r"\((\d{4})\)", filename)
    if year_match:
        meta["year"] = year_match.group(1)

    name_part = filename.split("(")[0].strip() if "(" in filename else filename.rsplit(".", 1)[0]
    if name_part:
        meta["authors"] = name_part.strip()

    return meta


def ingest_pdf(pdf_path: str, collection_name: str) -> int:
    """Ingest a single PDF into a ChromaDB collection. Returns chunk count."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    text = extract_text_from_pdf(pdf_path)
    if not text.strip():
        print(f"  Warning: No text extracted from {path.name}")
        return 0

    chunks = chunk_text(text)
    metadata = extract_metadata_from_filename(path.name)

    collection = get_collection(collection_name)

    ids = []
    documents = []
    metadatas = []

    for i, chunk in enumerate(chunks):
        chunk_id = f"{path.stem}__chunk_{i:04d}"
        ids.append(chunk_id)
        documents.append(chunk)
        metadatas.append({**metadata, "chunk_index": i, "total_chunks": len(chunks)})

    # ChromaDB has a batch limit; insert in batches of 100
    batch_size = 100
    for start in range(0, len(ids), batch_size):
        end = start + batch_size
        collection.add(
            ids=ids[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end],
        )

    return len(chunks)


def ingest_directory(directory: str, collection_name: str) -> dict:
    """Ingest all PDFs in a directory. Returns summary."""
    dir_path = Path(directory)
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    pdf_files = sorted(dir_path.glob("*.pdf"))
    results = {"total_files": len(pdf_files), "ingested": 0, "chunks": 0, "errors": []}

    for pdf in pdf_files:
        try:
            n_chunks = ingest_pdf(str(pdf), collection_name)
            results["ingested"] += 1
            results["chunks"] += n_chunks
            print(f"  [{results['ingested']}/{results['total_files']}] {pdf.name}: {n_chunks} chunks")
        except Exception as e:
            results["errors"].append({"file": pdf.name, "error": str(e)})
            print(f"  ERROR: {pdf.name}: {e}")

    return results


if __name__ == "__main__":
    print("=" * 60)
    print("PDF Ingestion Pipeline")
    print("=" * 60)

    # Ingest CPA literature
    cpa_dir = settings.PDF_CPA_DIR
    if cpa_dir and Path(cpa_dir).exists():
        print(f"\n[1/2] Ingesting CPA literature from: {cpa_dir}")
        result = ingest_directory(cpa_dir, "cpa_literature")
        print(f"  Done: {result['ingested']} files, {result['chunks']} chunks")
        if result["errors"]:
            print(f"  Errors: {len(result['errors'])}")
    else:
        print(f"\n[1/2] CPA directory not found: {cpa_dir}")

    # Ingest Theory papers
    theory_dir = settings.PDF_THEORY_DIR
    if theory_dir and Path(theory_dir).exists():
        print(f"\n[2/2] Ingesting Theory papers from: {theory_dir}")
        result = ingest_directory(theory_dir, "theory_papers")
        print(f"  Done: {result['ingested']} files, {result['chunks']} chunks")
        if result["errors"]:
            print(f"  Errors: {len(result['errors'])}")
    else:
        print(f"\n[2/2] Theory directory not found: {theory_dir}")

    print("\nIngestion complete.")
