from enum import Enum


class EventTypes(str, Enum):
    TASK_STARTED = "task_started"
    TASK_COMPLETED = "task_completed"
    TASK_FAILED = "task_failed"
    MESSAGE = "message"
    SYSTEM = "system"


class EventBus:
    """A lightweight publish/subscribe event bus."""

    def __init__(self):
        self.listeners = {}

    def subscribe(self, event, fn):
        """Register a listener for the given event."""
        self.listeners.setdefault(event, []).append(fn)

    def unsubscribe(self, event, fn):
        """Remove a previously registered listener."""
        if event not in self.listeners:
            return

        try:
            self.listeners[event].remove(fn)
        except ValueError:
            return

        if not self.listeners[event]:
            del self.listeners[event]

    def publish(self, event, data=None):
        """Publish event data to all listeners registered for the event."""
        for fn in self.listeners.get(event, []):
            fn(data)


bus = EventBus()


def emit_event(event, source=None, data=None):
    payload = {
        "source": source,
        "data": data or {}
    }
    bus.publish(event, payload)
    return payload
