import requests

try:
    r = requests.post('http://127.0.0.1:7002/shutdown', timeout=5)
    print('shutdown:', r.status_code, r.text)
except Exception as e:
    print('shutdown request failed:', e)
