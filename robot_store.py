import uuid
import threading
from contextlib import contextmanager
from typing import Optional
from robot_nav.robot_state import RobotState, Orientation


class RobotStore:
    def __init__(self):
        self._store: dict[str, RobotState] = {}
        self._locks: dict[str, threading.Lock] = {}
        self._locks_lock = threading.Lock()  # guards _locks dict creation

    def _get_lock(self, customer_id: str) -> threading.Lock:
        with self._locks_lock:
            if customer_id not in self._locks:
                self._locks[customer_id] = threading.Lock()
            return self._locks[customer_id]

    @contextmanager
    def lock(self, customer_id: str):
        lock = self._get_lock(customer_id)
        lock.acquire()
        try:
            yield
        finally:
            lock.release()

    def get(self, customer_id: str) -> Optional[RobotState]:
        return self._store.get(customer_id)

    def get_or_create(self, customer_id: str) -> RobotState:
        if customer_id not in self._store:
            self._store[customer_id] = RobotState(
                customer_id=uuid.UUID(customer_id),
                x=0,
                y=0,
                orientation=Orientation.NORTH,
            )
        return self._store[customer_id]

    def update(self, customer_id: str, state: RobotState) -> None:
        self._store[customer_id] = state
