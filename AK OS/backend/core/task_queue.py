import queue


task_queue = queue.Queue()


def add_task(task):

    task_queue.put(task)

    return f"Task added:\n{task}"


def get_task():

    if task_queue.empty():

        return None

    return task_queue.get()