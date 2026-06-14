from vision.screenshot import capture
from vision.ocr import read_text

class VisionAgent:

    def analyze(self):

        image = capture()

        text = read_text(image)

        return text