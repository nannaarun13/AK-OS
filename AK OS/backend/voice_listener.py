import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from voice.voice_router import VoiceRouter


def run_voice_listener():
    router = VoiceRouter()
    return router.start()


if __name__ == "__main__":
    result = run_voice_listener()
    if result:
        print(result)
