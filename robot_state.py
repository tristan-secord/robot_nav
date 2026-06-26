import uuid
from enum import Enum
from pydantic import BaseModel


class Orientation(str, Enum):
    NORTH = "NORTH"
    SOUTH = "SOUTH"
    EAST = "EAST"
    WEST = "WEST"


class RobotState(BaseModel):
    customer_id: uuid.UUID
    x: int
    y: int
    orientation: Orientation
