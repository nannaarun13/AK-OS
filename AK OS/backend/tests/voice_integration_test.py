import requests
import time

BASE = "http://127.0.0.1:7002"


def check_status():
    r = requests.get(f"{BASE}/voice/status", timeout=5)
    print("/voice/status ->", r.status_code)
    print(r.json())


def test_tts():
    payload = {"text": "Integration test from AK OS"}
    r = requests.post(f"{BASE}/voice/speak", json=payload, timeout=5)
    print("/voice/speak ->", r.status_code, r.text)


if __name__ == "__main__":
    print("Waiting 1s for server readiness...")
    time.sleep(1)
    try:
        check_status()
        test_tts()
        print("Integration test completed.")
    except Exception as e:
        print("Integration test failed:", e)
