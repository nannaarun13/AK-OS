def load_pdf(path):
    try:
        from pypdf import PdfReader
    except Exception as exc:
        raise RuntimeError("pypdf is not installed or failed to import") from exc

    reader = PdfReader(path)

    text = ""
    for page in reader.pages:
        text_piece = page.extract_text()
        if text_piece:
            text += text_piece

    return text