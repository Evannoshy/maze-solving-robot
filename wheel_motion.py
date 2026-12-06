from practice import centre_speed, turn_rate, update_heading


def calculate_turn_duration(left_speed, right_speed, wheel_spacing, target_angle):
    turn_rate_calculations = turn_rate(left_speed, right_speed, wheel_spacing)
    duration = target_angle / turn_rate_calculations
    return duration


def run_calculations():
    left_speed = -10
    right_speed = 10
    wheel_spacing = 12
    target_angle = 90

    duration = calculate_turn_duration(
        left_speed, right_speed, wheel_spacing, target_angle
    )

    speed = centre_speed(left_speed, right_speed)
    centre_travel = speed * duration
    turn_rate_calculations = turn_rate(left_speed, right_speed, wheel_spacing)
    turn_angle = update_heading(0, turn_rate_calculations, duration)

    print("Duration:", duration)
    print("Centre speed:", speed)
    print("Centre travel:", centre_travel)
    print("Turn angle:", turn_angle)
    print("Positive turn = left; negative turn = right.")


if __name__ == "__main__":
    run_calculations()
