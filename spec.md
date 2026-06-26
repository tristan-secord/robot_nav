# Robot Navigation Spec

## Requirements
### Functional 
- Robots navigate within 2 dimensional grid 
- Backend API for this
- In memory is fine
- Single instance is fine - no distributed issues
- X-Customer-ID header - no auth
- 1 robot : customer
- store robots current stae & handle mutations on it
- 10x10 grid (0,0) to (9,9) - (0,0)
- API 
    - POST /robots/move
        - move forward
        - turn left
        - turn right
    - GET /robot
    - Robot / customer doesnt exist - create a robot implicitly
    

### Non-Functional
- Read & Write - in memory
- Dont need to worry about distributed systems - single instance 
- highly consistent - robot to be jumping around


## Data Model
RobotState(
    customer_id: UUID
    x-coordinate: int  # 0–9
    y-coordinate: int  # 0–9
    orientation: enum(NORTH | SOUTH | EAST | WEST)
)

Default state on implicit creation: x=0, y=0, orientation=NORTH

Coordinate system:
- NORTH: y increases (toward y=9)
- SOUTH: y decreases (toward y=0)
- EAST:  x increases (toward x=9)
- WEST:  x decreases (toward x=0)

Boundary behaviour:
- Moving into a wall raises BoundaryError and leaves position unchanged

## Architecture
simple hashmap {customer_id: RobotState}
    - get(customer_id) -> Optional[RobotState]
    - get_or_create(customer_id) -> RobotState   # creates at (0,0) NORTH if absent
    - update(customer_id, state) -> None

## Service (move_robot.py)
Three functions, each accepts (customer_id, store):
    - move_forward  – advance one step in current orientation; raises BoundaryError at grid edge
    - turn_left     – rotate 90° counter-clockwise (NORTH→WEST→SOUTH→EAST→NORTH)
    - turn_right    – rotate 90° clockwise (NORTH→EAST→SOUTH→WEST→NORTH)
All three return the updated RobotState.

