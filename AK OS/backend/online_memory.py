try:
    import requests
except Exception:
    requests = None

SERVER_URL = (
    "http://127.0.0.1:9000"
)

# ==========================================
# SAVE ONLINE
# ==========================================

def online_save(text):

    try:
        if requests is None:
            return {"status": "unavailable", "error": "requests is not installed"}

        response = requests.post(

            f"{SERVER_URL}/save",

            json={
                "text": text
            }

        )

        return response.json()

    except Exception as e:

        return str(e)

# ==========================================
# SEARCH ONLINE
# ==========================================

def online_search(query):

    try:
        if requests is None:
            return {"status": "unavailable", "error": "requests is not installed"}

        response = requests.get(

            f"{SERVER_URL}/search/{query}"

        )

        return response.json()

    except Exception as e:

        return str(e)

# ==========================================
# ALL MEMORY
# ==========================================

def online_memory():

    try:
        if requests is None:
            return {"status": "unavailable", "error": "requests is not installed"}

        response = requests.get(

            f"{SERVER_URL}/memory"

        )

        return response.json()

    except Exception as e:

        return str(e)
