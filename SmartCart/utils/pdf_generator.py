from io import BytesIO

def generate_pdf(html_content):
    """Converts HTML content into a PDF file stored in memory.

    This performs a lazy import of xhtml2pdf to avoid import-time
    failures if the environment's reportlab/xhtml2pdf packages are
    incompatible. If conversion cannot be performed, return None so
    callers can handle the failure gracefully.
    """

    try:
        from xhtml2pdf import pisa
    except Exception:
        return None

    pdf_file = BytesIO()

    # Convert HTML to PDF
    try:
        pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)
    except Exception:
        return None

    if pisa_status.err:
        return None

    pdf_file.seek(0)
    return pdf_file