def read_pdf(path):
    try:
        from pypdf import PdfReader
    except Exception as exc:
        raise RuntimeError("pypdf not available") from exc

    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        piece = page.extract_text()
        if piece:
            text += piece
    return text