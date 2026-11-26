import fitz
import pytest

from app.rag.pdf_processor import (
    EmptyPDFError,
    InvalidPDFError,
    PDFTooLargeError,
    extract_pdf_text,
)
from app.rag.chunking import create_chunks


def make_pdf_bytes(page_texts):
    document = fitz.open()
    for text in page_texts:
        page = document.new_page()
        page.insert_text((72, 72), text)
    result = document.tobytes()
    document.close()
    return result


def test_extract_pdf_text_preserves_page_numbers():
    pdf_bytes = make_pdf_bytes(["Payment clause is on page one.", "Termination clause is on page two."])
    result = extract_pdf_text(pdf_bytes)

    assert result["total_pages"] == 2
    assert result["pages"][0]["page_number"] == 1
    assert "Payment clause" in result["pages"][0]["text"]
    assert result["pages"][1]["page_number"] == 2
    assert "Termination clause" in result["pages"][1]["text"]


def test_rejects_non_pdf_bytes():
    with pytest.raises(InvalidPDFError):
        extract_pdf_text(b"this is not a PDF")


def test_rejects_empty_upload():
    with pytest.raises(InvalidPDFError):
        extract_pdf_text(b"")


def test_rejects_file_over_size_limit():
    pdf_bytes = make_pdf_bytes(["A valid PDF page."])
    with pytest.raises(PDFTooLargeError):
        extract_pdf_text(pdf_bytes, max_file_size=10)


def test_rejects_image_only_or_empty_text_pdf():
    document = fitz.open()
    document.new_page()
    pdf_bytes = document.tobytes()
    document.close()

    with pytest.raises(EmptyPDFError):
        extract_pdf_text(pdf_bytes)


def test_chunking_preserves_page_reference_and_overlap():
    text = ("Payment is due within thirty days. " * 60).strip()
    chunks = create_chunks(
        [{"page_number": 4, "text": text}],
        chunk_size=700,
        overlap=80,
    )

    assert len(chunks) >= 2
    assert all(chunk["page_number"] == 4 for chunk in chunks)
    assert all(len(chunk["text"]) <= 700 for chunk in chunks)
    assert chunks[0]["chunk_id"] == "page-4-chunk-1"
    assert chunks[1]["start_char"] < chunks[0]["end_char"]


def test_chunking_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        create_chunks([{"page_number": 1, "text": "Some text"}], chunk_size=100, overlap=100)
