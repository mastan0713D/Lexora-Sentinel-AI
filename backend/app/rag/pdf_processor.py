"""
PDF extraction utilities for the Contract Review Agent.

This module accepts PDF bytes, validates the file, extracts page text,
and preserves the original 1-based PDF page numbers.
"""

from typing import Any

import fitz  # PyMuPDF


class PDFProcessingError(Exception):
    """Base exception for PDF processing failures."""


class InvalidPDFError(PDFProcessingError):
    """Raised when the uploaded file is not a readable PDF."""


class EmptyPDFError(PDFProcessingError):
    """Raised when the PDF has no extractable text (often a scanned PDF)."""


class PDFTooLargeError(PDFProcessingError):
    """Raised when the uploaded PDF exceeds the configured size limit."""


def extract_pdf_text(
    pdf_bytes: bytes,
    max_file_size: int = 10 * 1024 * 1024,
) -> dict[str, Any]:
    """
    Validate a PDF and extract text page by page.

    Args:
        pdf_bytes: Raw bytes received from an uploaded PDF.
        max_file_size: Maximum allowed file size in bytes (default 10 MB).

    Returns:
        {
            "total_pages": int,
            "pages": [{"page_number": int, "text": str}, ...],
            "full_text": str
        }

    Notes:
        Page numbers are 1-based, matching the page numbers shown in PDF viewers.
        Scanned/image-only PDFs return EmptyPDFError; OCR is not implemented here.
    """
    if not isinstance(pdf_bytes, (bytes, bytearray)) or not pdf_bytes:
        raise InvalidPDFError("The uploaded file is empty or is not valid PDF data.")

    if len(pdf_bytes) > max_file_size:
        raise PDFTooLargeError(
            f"PDF is too large. Maximum allowed size is {max_file_size} bytes."
        )

    # A normal PDF starts with the %PDF- signature.
    if not bytes(pdf_bytes).lstrip().startswith(b"%PDF-"):
        raise InvalidPDFError("Unsupported file. Please upload a valid PDF.")

    try:
        document = fitz.open(stream=bytes(pdf_bytes), filetype="pdf")
    except Exception as exc:
        raise InvalidPDFError("The PDF is corrupted or cannot be opened.") from exc

    try:
        if document.needs_pass:
            raise InvalidPDFError("Password-protected PDFs are not supported.")

        pages = []
        all_page_text = []

        for page_index in range(len(document)):
            page = document.load_page(page_index)
            page_text = page.get_text("text").strip()

            # Keep each page even if that page has no selectable text.
            pages.append({
                "page_number": page_index + 1,
                "text": page_text,
            })

            if page_text:
                all_page_text.append(page_text)

        full_text = "\n\n".join(all_page_text).strip()

        if not full_text:
            raise EmptyPDFError(
                "No selectable text was found. This may be a scanned PDF; "
                "OCR support is not included in this phase."
            )

        return {
            "total_pages": len(document),
            "pages": pages,
            "full_text": full_text,
        }
    finally:
        document.close()
