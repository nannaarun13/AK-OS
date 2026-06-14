from ai.brain import AKBrain


class PlannerAgent:

    def __init__(self):

        self.brain = AKBrain()

    def run(self, task):

        prompt = f"""
You are AK OS Planner Agent.

Create detailed execution plans.

TASK:
{task}
"""

        return self.brain.think(prompt)