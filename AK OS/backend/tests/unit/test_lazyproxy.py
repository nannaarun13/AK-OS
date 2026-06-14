import threading
from core.lazy import LazyProxy


class Counter:
    def __init__(self):
        self.count = 0

    def inc(self):
        self.count += 1
        return self.count


def test_lazyproxy_single_thread():
    proxy = LazyProxy(Counter)
    assert repr(proxy).startswith("<LazyProxy")
    assert proxy.inc() == 1
    assert proxy.inc() == 2


def test_lazyproxy_thread_safe():
    proxy = LazyProxy(Counter)

    def worker():
        for _ in range(100):
            proxy.inc()

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # 5 threads * 100 increments = 500
    assert proxy.count == 500
