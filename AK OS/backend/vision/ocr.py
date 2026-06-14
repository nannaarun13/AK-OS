try:
    import pytesseract
    from PIL import Image
except Exception:
    pytesseract = None
    Image = None


def read_text(image_path):
    if isinstance(image_path, dict):
        return image_path

    if pytesseract is None or Image is None:
        return {
            "status": "unavailable",
            "error": "pytesseract or Pillow is not installed"
        }

    image = Image.open(image_path)
    return pytesseract.image_to_string(image)
