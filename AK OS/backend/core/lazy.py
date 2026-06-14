from typing import Callable, Any
import threading


class LazyProxy:
    """Simple thread-safe lazy initialization proxy for singleton-like objects.

    Usage:
        proxy = LazyProxy(MyClass)
        proxy.do_work()  # instantiates MyClass() on first access
    """

    def __init__(self, factory: Callable[[], Any]):
        if not callable(factory):
            raise TypeError("factory must be callable")
        self._factory = factory
        self._instance = None
        self._lock = threading.RLock()

    def _get(self):
        if self._instance is None:
            with self._lock:
                if self._instance is None:
                    self._instance = self._factory()
        return self._instance

    def __getattr__(self, item: str) -> Any:
        inst = self._get()
        return getattr(inst, item)

    def __call__(self, *args, **kwargs):
        inst = self._get()
        if callable(inst):
            return inst(*args, **kwargs)
        raise TypeError("Underlying object is not callable")

    def __repr__(self):
        if self._instance is None:
            return f"<LazyProxy uninitialized factory={self._factory}>"
        return repr(self._instance)
