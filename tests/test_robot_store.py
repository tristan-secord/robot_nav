import uuid
import time
import threading
import pytest
from robot_nav.robot_state import RobotState, Orientation
from robot_nav.robot_store import RobotStore


def test_get_returns_none_for_unknown_customer(store):
    assert store.get(str(uuid.uuid4())) is None


def test_get_or_create_returns_new_robot_at_origin_facing_north(store):
    customer_id = str(uuid.uuid4())
    state = store.get_or_create(customer_id)
    assert state.x == 0
    assert state.y == 0
    assert state.orientation == Orientation.NORTH


def test_get_or_create_sets_customer_id(store):
    customer_id = str(uuid.uuid4())
    state = store.get_or_create(customer_id)
    assert str(state.customer_id) == customer_id


def test_get_or_create_returns_existing_robot_on_second_call(store):
    customer_id = str(uuid.uuid4())
    first = store.get_or_create(customer_id)
    second = store.get_or_create(customer_id)
    assert first == second


def test_get_returns_state_after_get_or_create(store):
    customer_id = str(uuid.uuid4())
    created = store.get_or_create(customer_id)
    fetched = store.get(customer_id)
    assert fetched == created


def test_update_persists_new_state(store):
    customer_id = str(uuid.uuid4())
    store.get_or_create(customer_id)
    updated = RobotState(
        customer_id=uuid.UUID(customer_id), x=5, y=7, orientation=Orientation.EAST
    )
    store.update(customer_id, updated)
    assert store.get(customer_id) == updated


def test_two_customers_are_stored_independently(store):
    id_a = str(uuid.uuid4())
    id_b = str(uuid.uuid4())
    store.get_or_create(id_a)
    store.get_or_create(id_b)

    updated_a = RobotState(
        customer_id=uuid.UUID(id_a), x=3, y=3, orientation=Orientation.SOUTH
    )
    store.update(id_a, updated_a)

    assert store.get(id_a).x == 3
    assert store.get(id_b).x == 0


# ---------------------------------------------------------------------------
# mutex
# ---------------------------------------------------------------------------

def test_lock_works_as_context_manager(store):
    cid = str(uuid.uuid4())
    with store.lock(cid):
        pass  # should not raise


def test_different_customers_have_independent_locks(store):
    cid1 = str(uuid.uuid4())
    cid2 = str(uuid.uuid4())
    results = []
    barrier = threading.Barrier(2)

    def hold_lock(cid):
        with store.lock(cid):
            barrier.wait()  # both must reach here while holding their own lock
            results.append(cid)

    t1 = threading.Thread(target=hold_lock, args=(cid1,))
    t2 = threading.Thread(target=hold_lock, args=(cid2,))
    t1.start()
    t2.start()
    t1.join(timeout=2)
    t2.join(timeout=2)

    assert len(results) == 2  # both completed — neither blocked the other


def test_same_customer_lock_serializes_concurrent_access(store):
    cid = str(uuid.uuid4())
    order = []

    def enter_and_record(label, hold_seconds):
        with store.lock(cid):
            order.append(f"{label}_enter")
            time.sleep(hold_seconds)
            order.append(f"{label}_exit")

    t1 = threading.Thread(target=enter_and_record, args=("A", 0.05))
    t2 = threading.Thread(target=enter_and_record, args=("B", 0.0))
    t1.start()
    time.sleep(0.01)  # ensure t1 acquires lock first
    t2.start()
    t1.join(timeout=2)
    t2.join(timeout=2)

    assert order == ["A_enter", "A_exit", "B_enter", "B_exit"]
