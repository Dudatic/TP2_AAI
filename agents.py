import game_engine
import pygame
import pacman_perceptions
import random
import numpy as np




def keyboard_controller(game_state):
    direction = None
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            game_state['running'] = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                direction = 'up'
            elif event.key == pygame.K_DOWN:
                direction = 'down'
            elif event.key == pygame.K_LEFT:
                direction = 'left'
            elif event.key == pygame.K_RIGHT:
                direction = 'right'
                
    pacman = game_state['pacman']
    grid = game_state['grid']
    grid_size = game_state['grid_size']
    
    if (direction is None and not game_engine.PACMAN_CONTINUOUS_MOTION) or direction in game_engine.get_valid_directions((pacman['x'],pacman['y']), grid, grid_size):
        pacman['previous_direction'] = pacman['direction']
        pacman['direction'] = direction
            
    elif direction is not None and direction not in game_engine.get_valid_directions((pacman['x'],pacman['y']), grid, grid_size):
        pacman['next_direction'] = direction
        
    elif direction is None and game_engine.PACMAN_CONTINUOUS_MOTION and pacman['next_direction'] in game_engine.get_valid_directions((pacman['x'],pacman['y']), grid, grid_size):
        pacman['previous_direction'] = pacman['direction']
        pacman['direction'] = pacman['next_direction']
        pacman['next_direction'] = None
        
def random_walk(agent, game_state):
    grid = game_state['grid']
    grid_size = game_state['grid_size']
    directions = game_engine.get_valid_directions((agent['x'],agent['y']), grid, grid_size)
    if len(directions)>1 and agent['direction'] is not None and game_engine.opposite_direction(agent['direction']) in directions:
        directions.remove(game_engine.opposite_direction(agent['direction']))

    agent['direction'] = random.choice(directions)


def choose_escape_direction(game_state, belief, prediction, *, visit_tiebreak=False):
    """Choose a low-risk legal exit, then use TP1 pellet and direction ties."""
    pacman = game_state['pacman']
    if visit_tiebreak:
        pellets_eaten = game_state.get('pellets_eaten', 0)
        if pacman.get('visited_at_pellet_count') != pellets_eaten:
            pacman['visited_at_pellet_count'] = pellets_eaten
            pacman['visits_since_pellet'] = {}
        visits = pacman['visits_since_pellet']
        position = (pacman['x'], pacman['y'])
        visits[position] = visits.get(position, 0) + 1
    destinations = pacman_perceptions.legal_exit_destinations(game_state)
    if not destinations:
        pacman['exit_choice'] = None
        return None

    risks = pacman_perceptions.risk_by_legal_exit(game_state, belief, prediction)
    if len(destinations) == 1:
        chosen = next(iter(destinations))
        pacman['exit_choice'] = chosen
        return chosen

    safe = [direction for direction in destinations
            if risks[direction] < pacman_perceptions.EXIT_DANGER_THRESHOLD]
    candidates = safe or [
        direction for direction in destinations
        if risks[direction] == min(risks.values())
    ]

    compass = ('up', 'right', 'down', 'left')
    heading = pacman.get('direction')
    if heading not in compass:
        heading = 'right'
    heading_index = compass.index(heading)
    relative_order = ('front', 'right', 'left', 'behind')
    relative_offsets = {'front': 0, 'right': 1, 'behind': 2, 'left': 3}
    direction_priority = [
        compass[(heading_index + relative_offsets[relative]) % 4]
        for relative in relative_order
    ]

    def pellet_choice(options):
        scores = {
            direction: pacman_perceptions.score_pellets_in_direction(game_state, direction)
            for direction in options
        }
        best_points = max(score[0] for score in scores.values())
        tied = [direction for direction in options if scores[direction][0] == best_points]
        power_routes = [direction for direction in tied if scores[direction][1] > 0]
        if power_routes:
            tied = power_routes
        if visit_tiebreak and best_points == 0:
            fewest = min(visits.get(destinations[direction], 0) for direction in tied)
            tied = [direction for direction in tied if visits.get(destinations[direction], 0) == fewest]
        return next(direction for direction in direction_priority if direction in tied)

    pellet_only = pellet_choice(list(destinations))
    chosen = pellet_choice(candidates)
    pacman['exit_choice'] = chosen
    pacman['pellet_only_choice'] = pellet_only
    if chosen != pellet_only and game_state.get('record_escape_changes'):
        entry = {
            'step': game_state.get('step', 0),
            'legal_exits': list(destinations),
            'risks': risks.copy(),
            'pellet_only_choice': pellet_only,
            'chosen_direction': chosen,
        }
        game_state.setdefault('escape_change_log', []).append(entry)
    return chosen
    

def stationary_agent(ghost, game_state):
    pass
    
def blinky_agent(ghost, game_state):
    #moves towards pacman
    pacman = game_state['pacman']
    grid = game_state['grid']
    grid_size = game_state['grid_size']

    directions = game_engine.get_valid_directions((ghost['x'],ghost['y']), grid, grid_size)    
    op = game_engine.opposite_direction(ghost['direction'])
    if len(directions)>1 and op in directions:    
        directions.remove(op)
    
    curr_pos = (ghost['x'],ghost['y'])
    best_pos = game_engine.compute_new_pos(curr_pos, directions[0])
    best_dist = game_engine.manhattan_distance(best_pos, (pacman['x'],pacman['y']))
    best_dir = directions[0]
    
    for dir in directions:
        cand_pos = game_engine.compute_new_pos(curr_pos, dir)
        cand_dist = game_engine.manhattan_distance(cand_pos, (pacman['x'],pacman['y']))
        
        if cand_dist < best_dist:
            best_dist = cand_dist
            best_pos = cand_pos
            best_dir = dir
    ghost['direction'] = best_dir
    
    
def pinky_agent(ghost, game_state):
    #moves to 4 cells in front of pacman
    pacman = game_state['pacman']
    grid = game_state['grid']
    grid_size = game_state['grid_size']

    target_pos = game_engine.compute_new_pos((pacman['x'],pacman['y']), pacman['direction'], 4)

    directions = game_engine.get_valid_directions((ghost['x'],ghost['y']), grid, grid_size)    
    op = game_engine.opposite_direction(ghost['direction'])
    if len(directions)>1 and op in directions:    
        directions.remove(op)
    
    curr_pos = (ghost['x'],ghost['y'])
    best_pos = game_engine.compute_new_pos(curr_pos, directions[0])
    best_dist = game_engine.manhattan_distance(best_pos, target_pos)
    best_dir = directions[0]
    
    for dir in directions:
        cand_pos = game_engine.compute_new_pos(curr_pos, dir)
        cand_dist = game_engine.manhattan_distance(cand_pos, target_pos)
        
        if cand_dist < best_dist:
            best_dist = cand_dist
            best_pos = cand_pos
            best_dir = dir
    ghost['direction'] = best_dir

    
def inky_agent(ghost, game_state):
    random_walk(ghost, game_state)
    
def clyde_agent(ghost, game_state):
    #moves towards pacman if far, otherwise moves randomly
    pacman = game_state['pacman']
    dist = game_engine.manhattan_distance((ghost['x'],ghost['y']), (pacman['x'],pacman['y']))
    if dist > 5:
        blinky_agent(ghost, game_state)
    else:
        random_walk(ghost, game_state)

def run_away_from_pacman(ghost, game_state):
    pacman = game_state['pacman']
    grid = game_state['grid']
    grid_size = game_state['grid_size']

    directions = game_engine.get_valid_directions((ghost['x'],ghost['y']), grid, grid_size)    
    op = game_engine.opposite_direction(ghost['direction'])
    if len(directions)>1 and op in directions:    
        directions.remove(op)
        
    curr_pos = (ghost['x'],ghost['y'])
    best_pos = game_engine.compute_new_pos(curr_pos, directions[0])
    best_dist = game_engine.manhattan_distance(best_pos, (pacman['x'],pacman['y']))
    best_dir = directions[0]
    
    for dir in directions:
        cand_pos = game_engine.compute_new_pos(curr_pos, dir)
        cand_dist = game_engine.manhattan_distance(cand_pos, (pacman['x'],pacman['y']))
        
        if cand_dist > best_dist:
            best_dist = cand_dist
            best_pos = cand_pos
            best_dir = dir
    ghost['direction'] = best_dir
    
    

#---TP2---

def get_neighbours(s, valid_positions):
    #returns the valid cells (without obstacles) adjacent to the cell s
    valid_neighbours = []
    xs, ys = valid_positions[s]
    for x in (xs-1, xs, xs+1):
        for y in (ys-1, ys, ys+1):
            if (x,y) != (xs,ys) and (x, y) in valid_positions:
                valid_neighbours.append(valid_positions.index((x,y)))
    return valid_neighbours

def visualise_belief(belief, screen, cell_size):
    #Draw the belief as an opaque heatmap using the 'hot' colormap on a fixed scale (0 = black, 1 = white); call before drawing the game.
    for y in range(belief.shape[0]):
        for x in range(belief.shape[1]):
            v = belief[y][x]
            if v > 0:
                r, g, b = min(v/0.365, 1), min(max((v-0.365)/0.381, 0), 1), min(max((v-0.746)/0.254, 0), 1)
                pygame.draw.rect(screen, (int(r*255), int(g*255), int(b*255)), (x*cell_size, y*cell_size, cell_size, cell_size))
        
        
def draw_belief_scale(screen):
    #Draw the colour scale (0 = black ... 1 = white) in the bottom-left corner; call after drawing the game.
    if not pygame.font.get_init():
        pygame.font.init() #game_engine.main calls pygame.quit() at the end of each game
    font = pygame.font.Font(None, 18)
    x0, y0, w, h = 24, screen.get_height() - 18, 120, 10
    for i in range(w):
        v = i / (w - 1)
        r, g, b = min(v/0.365, 1), min(max((v-0.365)/0.381, 0), 1), min(max((v-0.746)/0.254, 0), 1)
        pygame.draw.line(screen, (int(r*255), int(g*255), int(b*255)), (x0+i, y0), (x0+i, y0+h))
    pygame.draw.rect(screen, (255, 255, 255), (x0, y0, w, h), 1)
    screen.blit(font.render('0', True, (255, 255, 255)), (x0-12, y0-1))
    screen.blit(font.render('1', True, (255, 255, 255)), (x0+w+4, y0-1))

def vector_to_matrix(belief, grid_size, valid_positions):
    #Convert a 1D belief vector into a 2D matrix for visualization.
    belief_matrix = np.zeros((grid_size[1], grid_size[0]))
    for i in range(len(belief)):
        x, y = valid_positions[i]
        belief_matrix[y][x] = belief[i]
    return belief_matrix


def calculate_observation_probability(valid_positions, s, o, true_prob):
    """Return P(observation o | ghost state s), with both given as indices."""
    num_states = len(valid_positions)
    if num_states == 1:
        return 1.0
    if s == o:
        return true_prob
    return (1.0 - true_prob) / (num_states - 1)

def predict_positions(belief, transitions):
    """Project a distribution over cells one move ahead."""
    prediction = [0.0] * len(belief)
    for origin, probability in enumerate(belief):
        if probability == 0.0:
            continue
        for destination, transition in enumerate(transitions[origin]):
            prediction[destination] += probability * transition
    return prediction


def bayesian_filter(observation, model):
    # Before the first reading the ghost has not moved yet.
    predicted = model['belief']
    if model['has_observation']:
        predicted = predict_positions(predicted, model['T'])
    likelihoods = [row[observation] for row in model['E']]
    posterior = [prior * likelihood for prior, likelihood in zip(predicted, likelihoods)]
    total = sum(posterior)
    if total == 0.0:
        # A reading outside the predicted support can occur after a respawn.
        # Restart from a uniform prior conditioned on this reading.
        posterior = likelihoods
        total = sum(posterior)

    model['belief'] = [probability / total for probability in posterior]
    model['prediction'] = predict_positions(model['belief'], model['T'])
    model['has_observation'] = True


def build_pair_transitions(transitions):
    """Build the possible successors of each (previous, current) pair."""
    neighbours = [
        [destination for destination, probability in enumerate(row) if probability > 0.0]
        for row in transitions
    ]
    pair_transitions = {}
    for previous, destinations in enumerate(neighbours):
        for current in destinations:
            exits = neighbours[current]
            if len(exits) > 1:
                exits = [destination for destination in exits if destination != previous]
            probability = 1.0 / len(exits)
            pair_transitions[previous, current] = {
                (current, destination): probability for destination in exits
            }
    return pair_transitions


def predict_pairs(pair_belief, pair_transitions):
    prediction = {}
    for pair, probability in pair_belief.items():
        for successor, transition in pair_transitions[pair].items():
            prediction[successor] = prediction.get(successor, 0.0) + probability * transition
    return prediction


def current_position_distribution(pairs, num_states):
    distribution = [0.0] * num_states
    for (_, current), probability in pairs.items():
        distribution[current] += probability
    return distribution


def bayesian_filter_second_order(observation, model):
    likelihoods = [row[observation] for row in model['E']]
    pair_prediction = model.get('pair_prediction', {})
    posterior = {
        pair: probability * likelihoods[pair[1]]
        for pair, probability in pair_prediction.items()
        if probability > 0.0 and likelihoods[pair[1]] > 0.0
    }
    total = sum(posterior.values())
    if total > 0.0:
        pair_belief = {pair: probability / total for pair, probability in posterior.items()}
        belief = current_position_distribution(pair_belief, model['num_states'])
        pair_prediction = predict_pairs(pair_belief, model['pair_transitions'])
    else:
        # Initially the heading is unknown. If an observation is impossible
        # under the predicted pairs, restart from the reading and forget the heading.
        prior = model['belief'] if not model['has_observation'] else [1.0] * model['num_states']
        belief = [probability * likelihood for probability, likelihood in zip(prior, likelihoods)]
        evidence = sum(belief)
        belief = [probability / evidence for probability in belief]
        pair_belief = None
        pair_prediction = {
            (origin, destination): belief[origin] * model['T'][origin][destination]
            for origin, destination in model['pair_transitions']
            if belief[origin] > 0.0
        }

    model['belief'] = belief
    model['prediction'] = current_position_distribution(pair_prediction, model['num_states'])
    model['pair_belief'] = pair_belief
    model['pair_prediction'] = pair_prediction
    model['has_observation'] = True


def pacmanHMM(game_state, order=1, *, visit_tiebreak=False):
    pacman = game_state['pacman']
    valid_positions = game_state['valid_positions']
    true_prob = pacman['ghost_true_prob']

    if pacman['model'] is None:
        num_states = len(valid_positions)
        position_indices = {position: index for index, position in enumerate(valid_positions)}
        transitions = [[0.0] * num_states for _ in valid_positions]
        for origin, position in enumerate(valid_positions):
            directions = game_engine.get_valid_directions(
                position, game_state['grid'], game_state['grid_size']
            )
            if not directions:
                transitions[origin][origin] = 1.0
                continue
            probability = 1.0 / len(directions)
            for direction in directions:
                destination = game_engine.compute_new_pos(position, direction)
                transitions[origin][position_indices[destination]] = probability

        emissions = [
            [
                calculate_observation_probability(valid_positions, state, reading, true_prob)
                for reading in range(num_states)
            ]
            for state in range(num_states)
        ]
        pacman['model'] = {
            'num_states': num_states,
            'num_observations': num_states,
            'belief': [1.0 / num_states] * num_states,
            'T': transitions,
            'E': emissions,
            'has_observation': False,
        }
        if order == 2:
            pacman['model']['pair_transitions'] = build_pair_transitions(transitions)

    ghost_reading = pacman_perceptions.noisy_ghost_position_sensor(game_state, 0, true_prob)
    observation = valid_positions.index(ghost_reading)
    if order == 2:
        bayesian_filter_second_order(observation, pacman['model'])
    else:
        bayesian_filter(observation, pacman['model'])

    # Use the posterior and its one-step prediction to assess legal exits.
    direction = choose_escape_direction(
        game_state,
        pacman['model']['belief'],
        pacman['model']['prediction'],
        visit_tiebreak=visit_tiebreak,
    )
    if direction is not None:
        # choose_escape_direction returns an absolute, legal engine direction.
        pacman['previous_direction'] = pacman['direction']
        pacman['direction'] = direction
            
            

    
    
