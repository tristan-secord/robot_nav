import uuid
from robot_nav.robot_state import RobotState, Orientation


def test_robot_state_stores_all_fields():
    customer_id = uuid.uuid4()
    state = RobotState(customer_id=customer_id, x=3, y=5, orientation=Orientation.NORTH)
    assert state.customer_id == customer_id
    assert state.x == 3
    assert state.y == 5
    assert state.orientation == Orientation.NORTH


def test_orientation_enum_has_all_directions():
    assert Orientation.NORTH
    assert Orientation.SOUTH
    assert Orientation.EAST
    assert Orientation.WEST


def test_robot_state_accepts_each_orientation():
    customer_id = uuid.uuid4()
    for orientation in Orientation:
        state = RobotState(customer_id=customer_id, x=0, y=0, orientation=orientation)
        assert state.orientation == orientation


def test_robot_state_accepts_grid_corners():
    customer_id = uuid.uuid4()
    for x, y in [(0, 0), (9, 0), (0, 9), (9, 9)]:
        state = RobotState(customer_id=customer_id, x=x, y=y, orientation=Orientation.NORTH)
        assert state.x == x
        assert state.y == y
