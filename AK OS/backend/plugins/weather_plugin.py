def run(command):

    lower = command.lower()

    if "weather" in lower:

        return (
            "Weather plugin activated"
        )

    return None