import json

FILE = "data/training_data.json"

def learn(user, response):

    with open(FILE, "r") as f:
        data = json.load(f)

    data.append({
        "input": user,
        "response": response
    })

    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)