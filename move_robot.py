from robot_nav.robot_state import RobotState, Orientation
from robot_nav.robot_store import RobotStore

GRID_MIN = 0
GRID_MAX = 9

_TURN_LEFT = {
    Orientation.NORTH: Orientation.WEST,
    Orientation.WEST: Orientation.SOUTH,
    Orientation.SOUTH: Orientation.EAST,
    Orientation.EAST: Orientation.NORTH,
}

_TURN_RIGHT = {
    Orientation.NORTH: Orientation.EAST,
    Orientation.EAST: Orientation.SOUTH,
    Orientation.SOUTH: Orientation.WEST,
    Orientation.WEST: Orientation.NORTH,
}

_DELTAS = {
    Orientation.NORTH: (0, 1),
    Orientation.SOUTH: (0, -1),
    Orientation.EAST: (1, 0),
    Orientation.WEST: (-1, 0),
}


class BoundaryError(Exception):
    pass


def move_forward(customer_id: str, store: RobotStore) -> RobotState:
    with store.lock(customer_id):
        state = store.get_or_create(customer_id)
        dx, dy = _DELTAS[state.orientation]
        new_x, new_y = state.x + dx, state.y + dy

        if not (GRID_MIN <= new_x <= GRID_MAX and GRID_MIN <= new_y <= GRID_MAX):
            raise BoundaryError(
                f"Cannot move {state.orientation}: position ({state.x}, {state.y}) is at the grid boundary."
            )

        updated = state.model_copy(update={"x": new_x, "y": new_y})
        store.update(customer_id, updated)
        return updated


def turn_left(customer_id: str, store: RobotStore) -> RobotState:
    with store.lock(customer_id):
        state = store.get_or_create(customer_id)
        updated = state.model_copy(update={"orientation": _TURN_LEFT[state.orientation]})
        store.update(customer_id, updated)
        return updated


def turn_right(customer_id: str, store: RobotStore) -> RobotState:
    with store.lock(customer_id):
        state = store.get_or_create(customer_id)
        updated = state.model_copy(update={"orientation": _TURN_RIGHT[state.orientation]})
        store.update(customer_id, updated)
        return updated
