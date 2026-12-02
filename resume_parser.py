"""
resume_parser.py
----------------
Extracts text from an uploaded PDF (resume or job description).

The extraction loop is the same as the notebook (Step 6.3 / Step 8.5):
read every page with pypdf and join the text. The differences are:
    * It accepts an uploaded file object (from Streamlit) instead of a
      hardcoded "/content/..." path.
    * It checks for invalid, empty, password-protected and scanned PDFs and
      raises a PDFExtractionError with a friendly message.
"""

from pypdf import PdfReader


class PDFExtractionError(Exception):
    """Raised when text cannot be extracted from a PDF."""


def extract_text_from_pdf(pdf_file, label="PDF"):
    """Return all text from a PDF.

    Parameters
    ----------
    pdf_file : file-like object or str
        A Streamlit UploadedFile, any binary file object, or a file path.
    label : str
        Used in error messages, e.g. "resume" or "job description".
    """
    if pdf_file is None:
        raise PDFExtractionError(f"No {label} file was provided.")

    # Streamlit re-runs the script often, so always start reading from the beginning.
    if hasattr(pdf_file, "seek"):
        pdf_file.seek(0)

    # --- Open the PDF -------------------------------------------------------
    try:
        reader = PdfReader(pdf_file)
    except Exception as error:
        raise PDFExtractionError(
            f"The {label} could not be read. Please upload a valid, "
            f"uncorrupted PDF file. (Details: {error})"
        )

    # Encryption must be checked BEFORE the pages are accessed.
    if reader.is_encrypted:
        try:
            # works for PDFs that have only an owner password (no open password)
            if not reader.decrypt(""):
                raise ValueError("password required")
        except Exception:
            raise PDFExtractionError(
                f"The {label} is password-protected. Please remove the "
                "password and upload it again."
            )

    try:
        number_of_pages = len(reader.pages)
    except Exception as error:
        raise PDFExtractionError(
            f"The {label} could not be read. Please upload a valid, "
            f"uncorrupted PDF file. (Details: {error})"
        )

    if number_of_pages == 0:
        raise PDFExtractionError(f"The {label} PDF has no pages.")

    # --- Extract the text (same logic as the notebook) ----------------------
    text = ""

    try:
        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"
    except Exception as error:
        raise PDFExtractionError(
            f"Text extraction failed for the {label}. (Details: {error})"
        )

    if not text.strip():
        raise PDFExtractionError(
            f"No readable text was found in the {label}. It may be a scanned "
            "image. Please upload a text-based PDF (one where you can select "
            "and copy the text)."
        )

    return text
