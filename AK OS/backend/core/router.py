from core.brain import brain


async def route_prompt(prompt):

    return brain.think(prompt)