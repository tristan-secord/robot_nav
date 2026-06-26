import pytest
from robot_nav.robot_store import RobotStore


@pytest.fixture
def store():
    return RobotStore()
