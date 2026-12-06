from learning import choose_best_action

def choose_wheel_speeds(front_distance):
    if front_distance > 10:
        return 20, 20
    elif front_distance <= 10:
        return 0, 0


def choose_learned_wheel_speeds(q_table, distance):
    chosen_action = choose_best_action(q_table, distance)
    if chosen_action == "forward":
        return (20, 20)
    else:
        return (0, 0)
