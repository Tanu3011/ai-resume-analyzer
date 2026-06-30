"""
Extracts plain text from PDF and DOCX resumes.
If a PDF has no extractable text (i.e. it's a scanned/image-based PDF),
automatically falls back to OCR using pytesseract + pdf2image.
"""
import pdfplumber
from docx import Document
import os


def extract_text(filepath):
    ext = os.path.splitext(filepath)[1].lower()

    if ext == '.pdf':
        text = extract_from_pdf(filepath)
        if not text.strip():
            # No text layer found — likely a scanned PDF, try OCR
            text = extract_from_pdf_with_ocr(filepath)
        return text
    elif ext == '.docx':
        return extract_from_docx(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def extract_from_pdf(filepath):
    text = []
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text)


def extract_from_pdf_with_ocr(filepath):
    """
    OCR fallback for scanned/image-based PDFs.
    Requires: pip install pytesseract pdf2image
    Plus system binaries: Tesseract OCR and Poppler (see README for install steps).
    """
    try:
        import pytesseract
        from pdf2image import convert_from_path
    except ImportError:
        raise RuntimeError(
            "This looks like a scanned PDF (no text layer found). To read scanned "
            "resumes, install OCR support: pip install pytesseract pdf2image, plus "
            "the Tesseract OCR and Poppler system binaries. See README.md for steps."
        )

    try:
        pages = convert_from_path(filepath, dpi=300)
    except Exception as e:
        raise RuntimeError(
            "Could not convert PDF pages to images for OCR. Make sure Poppler is "
            f"installed and on your PATH. ({e})"
        )

    text = []
    for page_image in pages:
        page_text = pytesseract.image_to_string(page_image)
        if page_text:
            text.append(page_text)

    result = "\n".join(text)
    if not result.strip():
        raise RuntimeError(
            "OCR ran but found no readable text. The scan quality may be too low — "
            "try re-scanning at a higher resolution, or upload a digital (non-scanned) version."
        )
    return result


def extract_from_docx(filepath):
    doc = Document(filepath)
    text = []
    for para in doc.paragraphs:
        if para.text.strip():
            text.append(para.text)
    # Also grab text inside tables (common in resumes)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text.append(cell.text)
    return "\n".join(text)

