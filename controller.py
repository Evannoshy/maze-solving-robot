def choose_wheel_speeds(front_distance):
    if front_distance > 10:
        return 20, 20
    elif front_distance <= 10:
        return 0, 0
