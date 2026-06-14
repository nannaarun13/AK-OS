def split_tasks(text):

    text = text.replace(" and ", "|")

    return text.split("|")