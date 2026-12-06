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

if __name__ == "__main__": #run this block only when this file is the program being start
    #success calculations
    q_table = train(1000)
    successes = 0
    for start_distance in range(1, 61):
        final_distance = evaluate(q_table, start_distance)

        #if the result is successful, increase successes by 1.
        if final_distance > 0 and final_distance <= 10: 
            successes = successes + 1
    success_percentage = successes / 60 * 100
    print(success_percentage)