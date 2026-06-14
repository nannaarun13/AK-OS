agents = {}

def register(name, obj):
    agents[name] = obj

def get(name):
    return agents.get(name)