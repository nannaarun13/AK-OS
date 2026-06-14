from automation.browser_control import google_search
from vision.screen_reader import read_screen

class ResearchAgent:

    def execute(self, task):

        google_search(task)

        return "Research completed"

class VisionAgent:

    def execute(self, task):

        data = read_screen()

        return data