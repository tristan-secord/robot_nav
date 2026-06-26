import uuid
import threading
import pytest
from robot_nav.robot_state import Orientation
from robot_nav.move_robot import move_forward, turn_left, turn_right, BoundaryError


def make_customer(store, x=0, y=0, orientation=Orientation.NORTH):
    customer_id = str(uuid.uuid4())
    state = store.get_or_create(customer_id)
    updated = state.model_copy(update={"x": x, "y": y, "orientation": orientation})
    store.update(customer_id, updated)
    return customer_id


# ---------------------------------------------------------------------------
# move_forward — happy path
# ---------------------------------------------------------------------------

def test_move_forward_north_increases_y(store):
    cid = make_customer(store, x=0, y=0, orientation=Orientation.NORTH)
    result = move_forward(cid, store)
    assert result.y == 1
    assert result.x == 0


def test_move_forward_south_decreases_y(store):
    cid = make_customer(store, x=5, y=5, orientation=Orientation.SOUTH)
    result = move_forward(cid, store)
    assert result.y == 4
    assert result.x == 5


def test_move_forward_east_increases_x(store):
    cid = make_customer(store, x=3, y=3, orientation=Orientation.EAST)
    result = move_forward(cid, store)
    assert result.x == 4
    assert result.y == 3


def test_move_forward_west_decreases_x(store):
    cid = make_customer(store, x=3, y=3, orientation=Orientation.WEST)
    result = move_forward(cid, store)
    assert result.x == 2
    assert result.y == 3


def test_move_forward_persists_updated_state(store):
    cid = make_customer(store, x=0, y=0, orientation=Orientation.EAST)
    move_forward(cid, store)
    assert store.get(cid).x == 1


def test_move_forward_creates_robot_if_not_exists(store):
    cid = str(uuid.uuid4())
    result = move_forward(cid, store)
    assert result.y == 1  # created at (0,0) NORTH, moved to (0,1)


# ---------------------------------------------------------------------------
# move_forward — boundary errors
# ---------------------------------------------------------------------------

def test_move_forward_north_at_top_raises_boundary_error(store):
    cid = make_customer(store, x=0, y=9, orientation=Orientation.NORTH)
    with pytest.raises(BoundaryError):
        move_forward(cid, store)


def test_move_forward_south_at_bottom_raises_boundary_error(store):
    cid = make_customer(store, x=0, y=0, orientation=Orientation.SOUTH)
    with pytest.raises(BoundaryError):
        move_forward(cid, store)


def test_move_forward_east_at_right_edge_raises_boundary_error(store):
    cid = make_customer(store, x=9, y=0, orientation=Orientation.EAST)
    with pytest.raises(BoundaryError):
        move_forward(cid, store)


def test_move_forward_west_at_left_edge_raises_boundary_error(store):
    cid = make_customer(store, x=0, y=0, orientation=Orientation.WEST)
    with pytest.raises(BoundaryError):
        move_forward(cid, store)


def test_move_forward_boundary_leaves_position_unchanged(store):
    cid = make_customer(store, x=9, y=9, orientation=Orientation.NORTH)
    with pytest.raises(BoundaryError):
        move_forward(cid, store)
    state = store.get(cid)
    assert state.x == 9
    assert state.y == 9


# ---------------------------------------------------------------------------
# turn_left
# ---------------------------------------------------------------------------

def test_turn_left_north_becomes_west(store):
    cid = make_customer(store, orientation=Orientation.NORTH)
    result = turn_left(cid, store)
    assert result.orientation == Orientation.WEST


def test_turn_left_west_becomes_south(store):
    cid = make_customer(store, orientation=Orientation.WEST)
    result = turn_left(cid, store)
    assert result.orientation == Orientation.SOUTH


def test_turn_left_south_becomes_east(store):
    cid = make_customer(store, orientation=Orientation.SOUTH)
    result = turn_left(cid, store)
    assert result.orientation == Orientation.EAST


def test_turn_left_east_becomes_north(store):
    cid = make_customer(store, orientation=Orientation.EAST)
    result = turn_left(cid, store)
    assert result.orientation == Orientation.NORTH


def test_turn_left_does_not_change_position(store):
    cid = make_customer(store, x=4, y=6, orientation=Orientation.NORTH)
    result = turn_left(cid, store)
    assert result.x == 4
    assert result.y == 6


def test_turn_left_full_rotation_returns_to_start(store):
    cid = make_customer(store, orientation=Orientation.NORTH)
    for _ in range(4):
        turn_left(cid, store)
    assert store.get(cid).orientation == Orientation.NORTH


def test_turn_left_creates_robot_if_not_exists(store):
    cid = str(uuid.uuid4())
    result = turn_left(cid, store)
    assert result.orientation == Orientation.WEST  # created NORTH, turned left → WEST


# ---------------------------------------------------------------------------
# turn_right
# ---------------------------------------------------------------------------

def test_turn_right_north_becomes_east(store):
    cid = make_customer(store, orientation=Orientation.NORTH)
    result = turn_right(cid, store)
    assert result.orientation == Orientation.EAST


def test_turn_right_east_becomes_south(store):
    cid = make_customer(store, orientation=Orientation.EAST)
    result = turn_right(cid, store)
    assert result.orientation == Orientation.SOUTH


def test_turn_right_south_becomes_west(store):
    cid = make_customer(store, orientation=Orientation.SOUTH)
    result = turn_right(cid, store)
    assert result.orientation == Orientation.WEST


def test_turn_right_west_becomes_north(store):
    cid = make_customer(store, orientation=Orientation.WEST)
    result = turn_right(cid, store)
    assert result.orientation == Orientation.NORTH


def test_turn_right_does_not_change_position(store):
    cid = make_customer(store, x=2, y=8, orientation=Orientation.EAST)
    result = turn_right(cid, store)
    assert result.x == 2
    assert result.y == 8


def test_turn_right_full_rotation_returns_to_start(store):
    cid = make_customer(store, orientation=Orientation.NORTH)
    for _ in range(4):
        turn_right(cid, store)
    assert store.get(cid).orientation == Orientation.NORTH


def test_turn_right_creates_robot_if_not_exists(store):
    cid = str(uuid.uuid4())
    result = turn_right(cid, store)
    assert result.orientation == Orientation.EAST  # created NORTH, turned right → EAST


# ---------------------------------------------------------------------------
# concurrent — mutex correctness
# ---------------------------------------------------------------------------

def test_concurrent_moves_for_same_customer_apply_all_updates(store):
    cid = make_customer(store, x=0, y=0, orientation=Orientation.EAST)
    n = 5
    barrier = threading.Barrier(n)
    errors = []

    def do_move():
        try:
            barrier.wait()
            move_forward(cid, store)
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=do_move) for _ in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert not errors
    assert store.get(cid).x == n  # all 5 moves were applied, none lost


def test_concurrent_moves_for_different_customers_are_independent(store):
    cid1 = make_customer(store, x=0, y=0, orientation=Orientation.EAST)
    cid2 = make_customer(store, x=0, y=0, orientation=Orientation.NORTH)
    barrier = threading.Barrier(2)
    results = {}

    def move_cid1():
        barrier.wait()
        results["cid1"] = move_forward(cid1, store)

    def move_cid2():
        barrier.wait()
        results["cid2"] = move_forward(cid2, store)

    t1 = threading.Thread(target=move_cid1)
    t2 = threading.Thread(target=move_cid2)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert results["cid1"].x == 1
    assert results["cid2"].y == 1


def test_boundary_error_releases_lock(store):
    cid = make_customer(store, x=9, y=9, orientation=Orientation.NORTH)
    with pytest.raises(BoundaryError):
        move_forward(cid, store)
    # lock must be released — subsequent call must not deadlock
    result = turn_left(cid, store)
    assert result.orientation == Orientation.WEST
