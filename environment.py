def front_distance_in_room(x, y, heading, room_size):
    if heading == 0:
        return room_size - x
    elif heading == 90:
        return room_size - y
    elif heading == 180:
        return x
    elif heading == 270:
        return y
    else:
        raise ValueError("Heading must be 0, 90, 180, or 270 degrees.")


def read_sensors(x, y, heading, room_size):
    left_heading = (heading + 90) % 360
    right_heading = (heading - 90) % 360

    front_distance = front_distance_in_room(x, y, heading, room_size)
    left_distance = front_distance_in_room(x, y, left_heading, room_size)
    right_distance = front_distance_in_room(x, y, right_heading, room_size)

    sensors = {
        "front": front_distance,
        "left": left_distance,
        "right": right_distance
    }
    return sensors


def get_state(sensors):
    front_clear = sensors["front"] > 10
    left_clear = sensors["left"] > 10
    right_clear = sensors["right"] > 10
    return front_clear, left_clear, right_clear


def turn_heading(heading, action):
    if action == "left":
        return (heading + 90) % 360
    elif action == "right":
        return (heading - 90) % 360
    elif action == "forward":
        return heading
    else:
        raise ValueError("Action must be forward, left, or right.")


def forward_position(x, y, heading, step_size):
    if heading == 0:
        x = x + step_size
    elif heading == 90:
        y = y + step_size
    elif heading == 180:
        x = x - step_size
    elif heading == 270:
        y = y - step_size
    else:
        raise ValueError("Heading must be 0, 90, 180, or 270 degrees.")
    return x, y


def hits_wall(x, y, room_size):
    if 0 < x < room_size and 0 < y < room_size:
        return False
    else:
        return True


def room_step(x, y, heading, action, room_size):
    if action == "forward":
        new_x, new_y = forward_position(x, y, heading, 2)
        collision = hits_wall(new_x, new_y, room_size)

        if collision:
            return x, y, heading, True
        else:
            return new_x, new_y, heading, False
    else:
        new_heading = turn_heading(heading, action)
        return x, y, new_heading, False
