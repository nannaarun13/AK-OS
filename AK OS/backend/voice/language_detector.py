try:
    from langdetect import detect
except Exception:
    detect = None

def get_language(text):

    try:
        if detect is None:
            return "en"
        return detect(text)

    except Exception:
        return "en"
