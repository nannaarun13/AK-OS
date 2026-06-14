"""
Autonomous task scheduler for Heavy-AI-OS
Schedules recurring tasks and background workflows
"""

import asyncio
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Any

try:
    from core.logger import logger
    from core.event_bus import EventTypes, emit_event
except ImportError:
    from logger import logger
    from event_bus import EventTypes, emit_event

class Scheduler:
    """Simple background scheduler"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.running = False
        self.loop = asyncio.get_event_loop()

    def schedule(self, task_id: str, function: Callable, run_at: datetime, interval_seconds: int = None, metadata: Dict[str, Any] = None):
        """Schedule a one-time or recurring task"""
        self.tasks[task_id] = {
            "function": function,
            "run_at": run_at,
            "interval_seconds": interval_seconds,
            "metadata": metadata or {},
            "last_run": None,
            "next_run": run_at
        }
        logger.info(f"Scheduled task {task_id} at {run_at}")
        return task_id

    def cancel(self, task_id: str):
        """Cancel a scheduled task"""
        if task_id in self.tasks:
            del self.tasks[task_id]
            logger.info(f"Canceled scheduled task {task_id}")

    
    async def _run(self):
        """Internal scheduler loop"""
        self.running = True
        logger.info("Scheduler started")
        
        while self.running:
            now = datetime.now()
            for task_id, task in list(self.tasks.items()):
                if task["next_run"] <= now:
                    try:
                        logger.info(f"Running scheduled task {task_id}")
                        emit_event(EventTypes.TASK_STARTED, "scheduler", {"task_id": task_id})
                        result = task["function"]()
                        if asyncio.iscoroutine(result):
                            await result
                        task["last_run"] = now
                        emit_event(EventTypes.TASK_COMPLETED, "scheduler", {"task_id": task_id})
                    except Exception as exc:
                        logger.error(f"Scheduler task {task_id} failed: {exc}")
                        emit_event(EventTypes.TASK_FAILED, "scheduler", {"task_id": task_id, "error": str(exc)})
                    
                    if task["interval_seconds"]:
                        task["next_run"] = now + timedelta(seconds=task["interval_seconds"])
                    else:
                        del self.tasks[task_id]
            
            await asyncio.sleep(1)

    def start(self):
        """Start the scheduler"""
        if not self.running:
            self.loop.create_task(self._run())

    def stop(self):
        """Stop the scheduler"""
        self.running = False
        logger.info("Scheduler stopped")

# Global scheduler (lazy)
try:
    from core.lazy import LazyProxy

    def _make_scheduler():
        return Scheduler()

    scheduler = LazyProxy(_make_scheduler)
except Exception:
    scheduler = Scheduler()
