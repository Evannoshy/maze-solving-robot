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
