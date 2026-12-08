import sys
from environment import read_sensors, get_state, room_step
import random

def calculate_reward(distance, action):
    if distance <= 0:
        return -100
    elif action == "stop":
        if distance > 0 and distance <= 10:
            return 10
        elif distance > 10:
            return -10
    else:
        return -0.1

def training_step(distance,action):
    finished = False
    if action == "forward":
        new_distance = distance - 2
        reward = calculate_reward(new_distance, action)
        if new_distance <= 0:
            finished = True
        return new_distance, reward, finished
    elif action == "stop":
        new_distance = distance
        reward = calculate_reward(new_distance, action)
        finished = True
        return new_distance, reward, finished

def create_q_table(max_distance):
    q_table = {}
    for i in range(max_distance + 1):
        q_table[i] = {"forward": 0.0, "stop": 0.0}
    return q_table

def choose_best_action(q_table, distance):
   #compare that distance’s
   #"forward" and "stop" scores,
   #then return the action name.
   #for a tie, choose "forward"
   scores = q_table[distance]
   forward_score = scores["forward"]
   stop_score = scores["stop"]
   if forward_score >= stop_score:
       return "forward"
   else:
       return "stop"

#func below is for exploration, i.e., randomly pick less rewarding path
def choose_action(q_table, distance, epsilon):
    if random.random() < epsilon:
        return random.choice(["forward", "stop"])
    else:
        return choose_best_action(q_table,distance)

def update_score(current_score, target, learning_rate):
    new_score = current_score + learning_rate * (target-current_score)
    return new_score

def calculate_target(q_table, new_distance, reward, finished, discount_factor):
    if finished:
        return reward
    else:
        scores = q_table[new_distance]
        forward_score = scores["forward"]
        stop_score = scores["stop"]

        best_next_score = max(forward_score, stop_score)
        target = reward + discount_factor * best_next_score
        return target

#training loop
def train(episodes):
    q_table = create_q_table(60)

    for i in range(episodes):
        distance = random.randint(1, 60)
        finished = False

        while not finished:
            action = choose_action(q_table, distance, 0.2)
            new_distance, reward, finished = training_step(distance, action)

            target = calculate_target(q_table, new_distance, reward, finished, 0.9)
            new_score = update_score(q_table[distance][action], target, 0.1)
            q_table[distance][action] = new_score

            distance = new_distance

    return q_table

#Eval
def evaluate(q_table, start_distance):
    distance = start_distance
    finished = False

    while not finished:
        action = choose_best_action(q_table, distance)

        # Take a training_step and unpack its three results.
        new_distance, reward, finished = training_step(distance, action)

        # Set distance to new_distance.
        distance = new_distance
    return distance

def choose_best_navigation_action(q_table, state):
    scores = q_table[state]
    if scores["forward"] >= max(scores["left"],scores["right"]):
        return "forward"
    elif scores["left"] >= scores["right"]:
        return "left"
    else:
        return "right"

def create_navigation_q_table():
    q_table = {}

    for front_clear in [False, True]:
        for left_clear in [False, True]:
            for right_clear in [False, True]:
                state = (front_clear, left_clear, right_clear)

                q_table[state] = {
                    "forward": 0.0,
                    "left": 0.0,
                    "right": 0.0
                }

    return q_table

def choose_navigation_action(q_table, state, epsilon):
    if random.random() < epsilon:
        return random.choice(["forward", "left", "right"])
    else:
        return choose_best_navigation_action(q_table,state)


def navigation_reward(action, collision):
    if collision:
        return -100
    elif action == "forward":
        return 1
    else:
        return -0.1


def calculate_navigation_target(q_table, new_state, reward, collision, discount_factor):
    if collision:
        return reward
    else:
        scores = q_table[new_state]
        best_next_score = max(
            scores["forward"],
            scores["left"],
            scores["right"]
        )
        target = reward + discount_factor * best_next_score
        return target


def train_navigation(episodes, room_size=60, max_steps=100):
    q_table = create_navigation_q_table()

    for episode in range(episodes):
        x = random.randint(1, room_size - 1)
        y = random.randint(1, room_size - 1)
        heading = random.choice([0, 90, 180, 270])

        for step in range(max_steps):
            # Observe the old state, then choose an action with exploration.
            sensors = read_sensors(x, y, heading, room_size)
            state = get_state(sensors)
            action = choose_navigation_action(q_table, state, 0.2)

            # Execute the action and observe the resulting state.
            new_x, new_y, new_heading, collision = room_step(
                x, y, heading, action, room_size
            )
            reward = navigation_reward(action, collision)
            new_sensors = read_sensors(new_x, new_y, new_heading, room_size)
            new_state = get_state(new_sensors)

            # Learn about the action at the OLD state, as in the stopping task.
            target = calculate_navigation_target(q_table, new_state, reward, collision, 0.9)
            current_score = q_table[state][action]
            new_score = update_score(current_score, target, 0.1)
            q_table[state][action] = new_score

            x, y, heading = new_x, new_y, new_heading
            if collision:
                break

    return q_table


def evaluate_navigation(q_table, start_x, start_y, start_heading, room_size=60, max_steps=100):
    x, y, heading = start_x, start_y, start_heading
    collision = False
    forward_steps = 0
    turns = 0
    steps = 0
    total_reward = 0

    for step in range(max_steps):
        sensors = read_sensors(x, y, heading, room_size)
        state = get_state(sensors)
        action = choose_best_navigation_action(q_table, state)

        x, y, heading, collision = room_step(x, y, heading, action, room_size)
        total_reward = total_reward + navigation_reward(action, collision)
        steps = steps + 1

        if collision:
            break
        elif action == "forward":
            forward_steps = forward_steps + 1
        else:
            turns = turns + 1

    result = {
        "collision": collision,
        "steps": steps,
        "forward_distance": forward_steps * 2,
        "turns": turns,
        "total_reward": total_reward,
        "x": x,
        "y": y,
        "heading": heading
    }
    return result


def evaluate_navigation_suite(q_table, max_steps=100):
    # Fixed starts make the before/after comparison use the same tests.
    # Include corners, both sides of the 10 cm threshold, and the centre.
    positions = [1, 10, 11, 30, 49, 50, 59]
    episodes = 0
    collisions = 0
    total_forward_distance = 0

    for start_x in positions:
        for start_y in positions:
            for heading in [0, 90, 180, 270]:
                result = evaluate_navigation(q_table, start_x, start_y, heading, 60, max_steps)
                episodes = episodes + 1
                if result["collision"]:
                    collisions = collisions + 1
                total_forward_distance = total_forward_distance + result["forward_distance"]

    results = {
        "episodes": episodes,
        "collisions": collisions,
        "collision_free_percentage": (episodes - collisions) / episodes * 100,
        "average_forward_distance": total_forward_distance / episodes
    }
    return results


if __name__ == "__main__":
    if "--maze" in sys.argv:
        from maze_learning import main as train_maze_main
        train_maze_main()
    elif "--navigation" in sys.argv:
        print("Training the room-navigation controller...")
        untrained_table = create_navigation_q_table()
        before = evaluate_navigation_suite(untrained_table)
        navigation_table = train_navigation(3000)
        after = evaluate_navigation_suite(navigation_table)

        print("Evaluation starts:", after["episodes"])
        print("Before training - collision-free episodes:", before["collision_free_percentage"], "%")
        print("After training - collision-free episodes:", after["collision_free_percentage"], "%")
        print("Average forward distance:", round(after["average_forward_distance"], 1), "cm per episode")
    else:
        q_table = train(1000)
        successes = 0
        for start_distance in range(1, 61):
            final_distance = evaluate(q_table, start_distance)
            if 0 < final_distance <= 10:
                successes = successes + 1
        success_percentage = successes / 60 * 100
        print("Wall-stopping success:", success_percentage, "%")
