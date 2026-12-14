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


def build_sparse_transitions(transitions):
    """Keep only legal nonzero transitions for repeated HMM predictions."""
    return [
        [(destination, probability)
         for destination, probability in enumerate(row)
         if probability > 0.0]
        for row in transitions
    ]


def predict_positions_sparse(belief, transitions):
    """Project a distribution using only legal destinations in each row."""
    prediction = [0.0] * len(belief)
    for origin, probability in enumerate(belief):
        if probability == 0.0:
            continue
        for destination, transition in transitions[origin]:
            prediction[destination] += probability * transition
    return prediction


def bayesian_filter(observation, model):
    # Before the first reading the ghost has not moved yet.
    predicted = model['belief']
    if model['has_observation']:
        if 'T_sparse' in model:
            predicted = predict_positions_sparse(predicted, model['T_sparse'])
        else:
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
    if 'T_sparse' in model:
        model['prediction'] = predict_positions_sparse(model['belief'], model['T_sparse'])
    else:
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


def update_pacman_hmm(game_state, order=1):
    """Take one sensor reading and update this turn's HMM exactly once."""
    pacman = game_state['pacman']
    valid_positions = game_state['valid_positions']
    true_prob = pacman['ghost_true_prob']

    if pacman['model'] is None or pacman.get('hmm_order') != order:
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
            'T_sparse': build_sparse_transitions(transitions),
            'E': emissions,
            'has_observation': False,
        }
        if order == 2:
            pacman['model']['pair_transitions'] = build_pair_transitions(transitions)
        pacman['hmm_order'] = order

    ghost_reading = pacman_perceptions.noisy_ghost_position_sensor(game_state, 0, true_prob)
    observation = valid_positions.index(ghost_reading)
    if order == 2:
        bayesian_filter_second_order(observation, pacman['model'])
    else:
        bayesian_filter(observation, pacman['model'])

    return pacman['model']


def pacmanHMM(game_state, order=1, *, visit_tiebreak=False):
    pacman = game_state['pacman']
    model = update_pacman_hmm(game_state, order)

    # Use the posterior and its one-step prediction to assess legal exits.
    direction = choose_escape_direction(
        game_state,
        model['belief'],
        model['prediction'],
        visit_tiebreak=visit_tiebreak,
    )
    if direction is not None:
        # choose_escape_direction returns an absolute, legal engine direction.
        pacman['previous_direction'] = pacman['direction']
        pacman['direction'] = direction




# Pac-Man production models 1-9 copied from the verified TP1 source.
def _set_pacman_direction_tp2(game_state, direction):
    """Use the TP2 motor API while preserving the TP1 model decision."""
    game_engine.set_pacman_direction(game_state, direction, None, None)


def relative_direction_order():
    return pacman_perceptions.relative_direction_order()


MODEL_1_DIRECTION_PRIORITY = ('front', 'left', 'right', 'behind')


def set_pacman_relative_direction(game_state, relative_direction):
    absolute_direction = pacman_perceptions.relative_to_absolute_direction(
        game_state, relative_direction
    )
    _set_pacman_direction_tp2(game_state, absolute_direction)


def _choose_relative_ghost_escape(game_state, valid, ghosts, direction_priority=None):
    """Choose a legal direction without a sensed normal ghost, if possible."""
    if not any(ghosts.values()) or not valid:
        return None

    priority = direction_priority or relative_direction_order()
    for relative_direction in priority:
        absolute_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_direction
        )
        if absolute_direction in valid and not ghosts[relative_direction]:
            return absolute_direction

    # If every legal direction has a sensed ghost, keep the choice deterministic.
    for relative_direction in priority:
        absolute_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_direction
        )
        if absolute_direction in valid:
            return absolute_direction
    return None


def _choose_relative_direction_by_score(game_state, candidates):
    """Maximize pellet points, then prefer routes containing a power pellet."""
    values = {
        relative: pacman_perceptions.score_pellets_relative(game_state, relative)
        for relative in candidates
    }
    best_score = max(points for points, _ in values.values())
    tied = [
        relative for relative, (points, _) in values.items()
        if points == best_score
    ]
    tied_with_power_pellet = [
        relative for relative in tied if values[relative][1] > 0
    ]
    if tied_with_power_pellet:
        tied = tied_with_power_pellet

    return next(
        relative for relative in relative_direction_order()
        if relative in tied
    )


def pacman_model_1(game_state):
    """Model 1: evade normal ghosts using directions relative to Pac-Man."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    ghosts = {
        relative: pacman_perceptions.ghost_relative(game_state, relative, range=4)
        for relative in relative_direction_order()
    }
    walls = {
        relative: pacman_perceptions.wall_relative(game_state, relative)
        for relative in relative_direction_order()
    }

    # Relative versions of the ghost-avoidance productions.
    rules = [
        (ghosts['front'] and walls['behind'] and walls['right'], 'left'),
        (ghosts['front'] and walls['behind'] and walls['left'], 'right'),
        (ghosts['front'] and walls['behind'], 'left'),
        (ghosts['front'], 'behind'),
        (ghosts['behind'] and walls['front'] and walls['right'], 'left'),
        (ghosts['behind'] and walls['front'] and walls['left'], 'right'),
        (ghosts['behind'] and walls['front'], 'left'),
        (ghosts['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['front'], 'behind'),
        (ghosts['left'] and walls['right'], 'front'),
        (ghosts['left'], 'right'),
        (ghosts['right'] and walls['left'] and walls['behind'], 'front'),
        (ghosts['right'] and walls['left'] and walls['front'], 'behind'),
        (ghosts['right'] and walls['left'], 'front'),
        (ghosts['right'], 'left'),
    ]
    for condition, relative_action in rules:
        absolute_action = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_action
        )
        if condition and absolute_action in valid:
            _set_pacman_direction_tp2(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(
        game_state, valid, ghosts, MODEL_1_DIRECTION_PRIORITY
    )
    if escape_direction is not None:
        _set_pacman_direction_tp2(game_state, escape_direction)
    elif pacman['direction'] in valid:
        _set_pacman_direction_tp2(game_state, pacman['direction'])
    else:
        for relative_direction in MODEL_1_DIRECTION_PRIORITY:
            absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                game_state, relative_direction
            )
            if absolute_direction in valid:
                _set_pacman_direction_tp2(game_state, absolute_direction)
                return


def pacman_model_2(game_state):
    """Model 2: evade normal ghosts, then seek the richest relative corridor."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    ghosts = {
        relative: pacman_perceptions.ghost_relative(game_state, relative, range=4)
        for relative in relative_direction_order()
    }
    walls = {
        relative: pacman_perceptions.wall_relative(game_state, relative)
        for relative in relative_direction_order()
    }

    # Model 2 keeps its own relative ghost-avoidance productions.
    ghost_rules = [
        (ghosts['front'] and walls['behind'] and walls['right'], 'left'),
        (ghosts['front'] and walls['behind'] and walls['left'], 'right'),
        (ghosts['front'] and walls['behind'], 'left'),
        (ghosts['front'], 'behind'),
        (ghosts['behind'] and walls['front'] and walls['right'], 'left'),
        (ghosts['behind'] and walls['front'] and walls['left'], 'right'),
        (ghosts['behind'] and walls['front'], 'left'),
        (ghosts['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['front'], 'behind'),
        (ghosts['left'] and walls['right'], 'front'),
        (ghosts['left'], 'right'),
        (ghosts['right'] and walls['left'] and walls['behind'], 'front'),
        (ghosts['right'] and walls['left'] and walls['front'], 'behind'),
        (ghosts['right'] and walls['left'], 'front'),
        (ghosts['right'], 'left'),
    ]
    for condition, relative_action in ghost_rules:
        absolute_action = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_action
        )
        if condition and absolute_action in valid:
            _set_pacman_direction_tp2(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        _set_pacman_direction_tp2(game_state, escape_direction)
        return

    if len(valid) < 3:
        front_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, 'front'
        )
        if front_direction in valid:
            set_pacman_relative_direction(game_state, 'front')
        else:
            for relative_direction in relative_direction_order():
                absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative_direction
                )
                if absolute_direction in valid:
                    set_pacman_relative_direction(game_state, relative_direction)
                    return
        return

    relative_valid = [
        relative for relative in relative_direction_order()
        if pacman_perceptions.relative_to_absolute_direction(game_state, relative) in valid
    ]
    pellets_by_relative = {
        relative: pacman_perceptions.count_pellets_relative(game_state, relative)
        for relative in relative_valid
    }
    most_pellets = max(pellets_by_relative.values())
    chosen_relative = next(
        relative for relative in relative_direction_order()
        if relative in pellets_by_relative and pellets_by_relative[relative] == most_pellets
    )
    set_pacman_relative_direction(game_state, chosen_relative)


def pacman_model_3(game_state):
    """Model 3: seek pellets on safe exits at intersections, even under pursuit."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    ghosts = {
        relative: pacman_perceptions.ghost_relative(game_state, relative, range=4)
        for relative in relative_direction_order()
    }
    walls = {
        relative: pacman_perceptions.wall_relative(game_state, relative)
        for relative in relative_direction_order()
    }

    # During a pursuit, prefer food only on a legal exit with no sensed ghost.
    if any(ghosts.values()) and len(valid) >= 3:
        safe_food_directions = [
            relative for relative in relative_direction_order()
            if pacman_perceptions.relative_to_absolute_direction(
                game_state, relative
            ) in valid
            and not ghosts[relative]
            and pacman_perceptions.count_pellets_relative(game_state, relative) > 0
        ]
        if safe_food_directions:
            pellets_by_relative = {
                relative: pacman_perceptions.count_pellets_relative(game_state, relative)
                for relative in safe_food_directions
            }
            most_pellets = max(pellets_by_relative.values())
            chosen_relative = next(
                relative for relative in relative_direction_order()
                if relative in pellets_by_relative
                and pellets_by_relative[relative] == most_pellets
            )
            set_pacman_relative_direction(game_state, chosen_relative)
            return

    # If there is no safe food choice, apply Model 2's ghost-avoidance rules.
    ghost_rules = [
        (ghosts['front'] and walls['behind'] and walls['right'], 'left'),
        (ghosts['front'] and walls['behind'] and walls['left'], 'right'),
        (ghosts['front'] and walls['behind'], 'left'),
        (ghosts['front'], 'behind'),
        (ghosts['behind'] and walls['front'] and walls['right'], 'left'),
        (ghosts['behind'] and walls['front'] and walls['left'], 'right'),
        (ghosts['behind'] and walls['front'], 'left'),
        (ghosts['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['front'], 'behind'),
        (ghosts['left'] and walls['right'], 'front'),
        (ghosts['left'], 'right'),
        (ghosts['right'] and walls['left'] and walls['behind'], 'front'),
        (ghosts['right'] and walls['left'] and walls['front'], 'behind'),
        (ghosts['right'] and walls['left'], 'front'),
        (ghosts['right'], 'left'),
    ]
    for condition, relative_action in ghost_rules:
        absolute_action = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_action
        )
        if condition and absolute_action in valid:
            _set_pacman_direction_tp2(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        _set_pacman_direction_tp2(game_state, escape_direction)
        return

    if len(valid) < 3:
        front_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, 'front'
        )
        if front_direction in valid:
            set_pacman_relative_direction(game_state, 'front')
        else:
            for relative_direction in relative_direction_order():
                absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative_direction
                )
                if absolute_direction in valid:
                    set_pacman_relative_direction(game_state, relative_direction)
                    return
        return

    relative_valid = [
        relative for relative in relative_direction_order()
        if pacman_perceptions.relative_to_absolute_direction(game_state, relative) in valid
    ]
    pellets_by_relative = {
        relative: pacman_perceptions.count_pellets_relative(game_state, relative)
        for relative in relative_valid
    }
    most_pellets = max(pellets_by_relative.values())
    chosen_relative = next(
        relative for relative in relative_direction_order()
        if relative in pellets_by_relative and pellets_by_relative[relative] == most_pellets
    )
    set_pacman_relative_direction(game_state, chosen_relative)


def pacman_model_4(game_state):
    """Model 4: maximize pellet points, preferring power pellets on ties."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    ghosts = {
        relative: pacman_perceptions.ghost_relative(game_state, relative, range=4)
        for relative in relative_direction_order()
    }
    walls = {
        relative: pacman_perceptions.wall_relative(game_state, relative)
        for relative in relative_direction_order()
    }

    # Like Model 3, seek food during a pursuit only on safe exits at intersections.
    if any(ghosts.values()) and len(valid) >= 3:
        safe_food_directions = [
            relative for relative in relative_direction_order()
            if pacman_perceptions.relative_to_absolute_direction(
                game_state, relative
            ) in valid
            and not ghosts[relative]
            and pacman_perceptions.score_pellets_relative(
                game_state, relative
            )[0] > 0
        ]
        if safe_food_directions:
            chosen_relative = _choose_relative_direction_by_score(
                game_state, safe_food_directions
            )
            set_pacman_relative_direction(game_state, chosen_relative)
            return

    # If there is no safe food choice, apply Model 3's ghost-avoidance rules.
    ghost_rules = [
        (ghosts['front'] and walls['behind'] and walls['right'], 'left'),
        (ghosts['front'] and walls['behind'] and walls['left'], 'right'),
        (ghosts['front'] and walls['behind'], 'left'),
        (ghosts['front'], 'behind'),
        (ghosts['behind'] and walls['front'] and walls['right'], 'left'),
        (ghosts['behind'] and walls['front'] and walls['left'], 'right'),
        (ghosts['behind'] and walls['front'], 'left'),
        (ghosts['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['front'], 'behind'),
        (ghosts['left'] and walls['right'], 'front'),
        (ghosts['left'], 'right'),
        (ghosts['right'] and walls['left'] and walls['behind'], 'front'),
        (ghosts['right'] and walls['left'] and walls['front'], 'behind'),
        (ghosts['right'] and walls['left'], 'front'),
        (ghosts['right'], 'left'),
    ]
    for condition, relative_action in ghost_rules:
        absolute_action = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_action
        )
        if condition and absolute_action in valid:
            _set_pacman_direction_tp2(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        _set_pacman_direction_tp2(game_state, escape_direction)
        return

    if len(valid) < 3:
        front_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, 'front'
        )
        if front_direction in valid:
            set_pacman_relative_direction(game_state, 'front')
        else:
            for relative_direction in relative_direction_order():
                absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative_direction
                )
                if absolute_direction in valid:
                    set_pacman_relative_direction(game_state, relative_direction)
                    return
        return

    relative_valid = [
        relative for relative in relative_direction_order()
        if pacman_perceptions.relative_to_absolute_direction(game_state, relative) in valid
    ]
    chosen_relative = _choose_relative_direction_by_score(game_state, relative_valid)
    set_pacman_relative_direction(game_state, chosen_relative)


def pacman_model_5(game_state):
    """Model 5: Model 2 ghost rules with weighted pellet points at intersections."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    ghosts = {
        relative: pacman_perceptions.ghost_relative(game_state, relative, range=4)
        for relative in relative_direction_order()
    }
    walls = {
        relative: pacman_perceptions.wall_relative(game_state, relative)
        for relative in relative_direction_order()
    }

    # Keep Model 2's ghost rules so the comparison isolates weighted food scoring.
    ghost_rules = [
        (ghosts['front'] and walls['behind'] and walls['right'], 'left'),
        (ghosts['front'] and walls['behind'] and walls['left'], 'right'),
        (ghosts['front'] and walls['behind'], 'left'),
        (ghosts['front'], 'behind'),
        (ghosts['behind'] and walls['front'] and walls['right'], 'left'),
        (ghosts['behind'] and walls['front'] and walls['left'], 'right'),
        (ghosts['behind'] and walls['front'], 'left'),
        (ghosts['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['behind'], 'front'),
        (ghosts['left'] and walls['right'] and walls['front'], 'behind'),
        (ghosts['left'] and walls['right'], 'front'),
        (ghosts['left'], 'right'),
        (ghosts['right'] and walls['left'] and walls['behind'], 'front'),
        (ghosts['right'] and walls['left'] and walls['front'], 'behind'),
        (ghosts['right'] and walls['left'], 'front'),
        (ghosts['right'], 'left'),
    ]
    for condition, relative_action in ghost_rules:
        absolute_action = pacman_perceptions.relative_to_absolute_direction(
            game_state, relative_action
        )
        if condition and absolute_action in valid:
            _set_pacman_direction_tp2(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        _set_pacman_direction_tp2(game_state, escape_direction)
        return

    if len(valid) < 3:
        front_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, 'front'
        )
        if front_direction in valid:
            set_pacman_relative_direction(game_state, 'front')
        else:
            for relative_direction in relative_direction_order():
                absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative_direction
                )
                if absolute_direction in valid:
                    set_pacman_relative_direction(game_state, relative_direction)
                    return
        return

    relative_valid = [
        relative for relative in relative_direction_order()
        if pacman_perceptions.relative_to_absolute_direction(game_state, relative) in valid
    ]
    chosen_relative = _choose_relative_direction_by_score(game_state, relative_valid)
    set_pacman_relative_direction(game_state, chosen_relative)


def _model_6_choose_action(game_state, valid):
    """Return Model 6's action and its current ghost/intersection readings."""
    ghost_distances = {
        relative: pacman_perceptions.ghost_distance_relative(game_state, relative)
        for relative in relative_direction_order()
    }
    ghost_detected = {
        relative: distance is not None
        for relative, distance in ghost_distances.items()
    }
    urgent_ghosts = {
        relative: distance is not None and distance <= 3
        for relative, distance in ghost_distances.items()
    }
    walls = {
        relative: pacman_perceptions.wall_relative(game_state, relative)
        for relative in relative_direction_order()
    }
    has_urgent_ghost = any(urgent_ghosts.values())
    has_visible_ghost = any(ghost_detected.values())

    # Keep Model 4's safe-food choice when an urgent ghost is present.
    if has_urgent_ghost and len(valid) >= 3:
        safe_food_directions = [
            relative for relative in relative_direction_order()
            if pacman_perceptions.relative_to_absolute_direction(
                game_state, relative
            ) in valid
            and not ghost_detected[relative]
            and pacman_perceptions.score_pellets_relative(
                game_state, relative
            )[0] > 0
        ]
        if safe_food_directions:
            chosen_relative = _choose_relative_direction_by_score(
                game_state, safe_food_directions
            )
            return chosen_relative, ghost_distances, has_urgent_ghost, has_visible_ghost

    # At three cells or less, apply Model 4's direct ghost-evasion productions.
    if has_urgent_ghost:
        urgent_rules = [
            (urgent_ghosts['front'] and walls['behind'] and walls['right'], 'left'),
            (urgent_ghosts['front'] and walls['behind'] and walls['left'], 'right'),
            (urgent_ghosts['front'] and walls['behind'], 'left'),
            (urgent_ghosts['front'], 'behind'),
            (urgent_ghosts['behind'] and walls['front'] and walls['right'], 'left'),
            (urgent_ghosts['behind'] and walls['front'] and walls['left'], 'right'),
            (urgent_ghosts['behind'] and walls['front'], 'left'),
            (urgent_ghosts['behind'], 'front'),
            (urgent_ghosts['left'] and walls['right'] and walls['behind'], 'front'),
            (urgent_ghosts['left'] and walls['right'] and walls['front'], 'behind'),
            (urgent_ghosts['left'] and walls['right'], 'front'),
            (urgent_ghosts['left'], 'right'),
            (urgent_ghosts['right'] and walls['left'] and walls['behind'], 'front'),
            (urgent_ghosts['right'] and walls['left'] and walls['front'], 'behind'),
            (urgent_ghosts['right'] and walls['left'], 'front'),
            (urgent_ghosts['right'], 'left'),
        ]
        for condition, relative_action in urgent_rules:
            absolute_action = pacman_perceptions.relative_to_absolute_direction(
                game_state, relative_action
            )
            if condition and absolute_action in valid:
                return relative_action, ghost_distances, has_urgent_ghost, has_visible_ghost

        escape_direction = _choose_relative_ghost_escape(
            game_state, valid, ghost_detected
        )
        if escape_direction is not None:
            escape_relative = next(
                relative for relative in relative_direction_order()
                if pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative
                ) == escape_direction
            )
            return escape_relative, ghost_distances, has_urgent_ghost, has_visible_ghost

    # A distant ghost is a warning: turn before a hazardous corridor ends.
    if has_visible_ghost and not has_urgent_ghost and len(valid) >= 3:
        nearest_ghost_distance = min(
            distance for distance in ghost_distances.values()
            if distance is not None
        )
        front_ghost_distance = ghost_distances['front']
        front_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, 'front'
        )
        front_route_distance, front_route_ends_dead_end = (
            pacman_perceptions.distance_to_next_intersection_or_dead_end(
                game_state, 'front'
            )
            if front_direction in valid else (0, False)
        )
        warning_turn_needed = (
            (front_ghost_distance is not None and front_ghost_distance > 3)
            or (
                front_route_ends_dead_end
                and front_route_distance <= nearest_ghost_distance
            )
        )
        safe_side_directions = [
            relative for relative in ('right', 'left')
            if pacman_perceptions.relative_to_absolute_direction(
                game_state, relative
            ) in valid
            and not ghost_detected[relative]
        ]
        if warning_turn_needed and safe_side_directions:
            chosen_relative = _choose_relative_direction_by_score(
                game_state, safe_side_directions
            )
            return chosen_relative, ghost_distances, has_urgent_ghost, has_visible_ghost

        safe_directions = [
            relative for relative in relative_direction_order()
            if pacman_perceptions.relative_to_absolute_direction(
                game_state, relative
            ) in valid
            and not ghost_detected[relative]
        ]
        if safe_directions:
            chosen_relative = _choose_relative_direction_by_score(
                game_state, safe_directions
            )
            return chosen_relative, ghost_distances, has_urgent_ghost, has_visible_ghost

        # If all exits are visible to a distant ghost, favor the farthest one.
        relative_valid = [
            relative for relative in relative_direction_order()
            if pacman_perceptions.relative_to_absolute_direction(
                game_state, relative
            ) in valid
        ]
        safest_distance = max(
            ghost_distances[relative] for relative in relative_valid
        )
        safest_directions = [
            relative for relative in relative_valid
            if ghost_distances[relative] == safest_distance
        ]
        chosen_relative = _choose_relative_direction_by_score(
            game_state, safest_directions
        )
        return chosen_relative, ghost_distances, has_urgent_ghost, has_visible_ghost

    # Outside intersections, keep the current route until a turn is available.
    if len(valid) < 3:
        front_direction = pacman_perceptions.relative_to_absolute_direction(
            game_state, 'front'
        )
        if front_direction in valid:
            return 'front', ghost_distances, has_urgent_ghost, has_visible_ghost
        else:
            for relative_direction in relative_direction_order():
                absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative_direction
                )
                if absolute_direction in valid:
                    return relative_direction, ghost_distances, has_urgent_ghost, has_visible_ghost

    relative_valid = [
        relative for relative in relative_direction_order()
        if pacman_perceptions.relative_to_absolute_direction(game_state, relative) in valid
    ]
    chosen_relative = _choose_relative_direction_by_score(game_state, relative_valid)
    return chosen_relative, ghost_distances, has_urgent_ghost, has_visible_ghost


def pacman_model_6(game_state):
    """Model 6: early ghost warning, urgent escape at three cells or less."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    chosen_relative, _, _, _ = _model_6_choose_action(game_state, valid)
    set_pacman_relative_direction(game_state, chosen_relative)


MODEL_7_URGENT_DISTANCE = 3


MODEL_7_FAR_DISTANCE = 10 ** 6


def _model_7_exit_class(distance):
    """Class 0: no ghost on the ray; 1: ghost at 4+ cells; 2: ghost at <=3."""
    if distance is None:
        return 0
    if distance > MODEL_7_URGENT_DISTANCE:
        return 1
    return 2


def _model_7_choose_exit(game_state, candidates, distances, prefer_farther_ghost):
    """Choose deterministically, using pellet points and existing tie breakers."""
    if prefer_farther_ghost:
        farthest_distance = max(
            MODEL_7_FAR_DISTANCE if distances[relative] is None
            else distances[relative]
            for relative in candidates
        )
        candidates = [
            relative for relative in candidates
            if (
                MODEL_7_FAR_DISTANCE if distances[relative] is None
                else distances[relative]
            ) == farthest_distance
        ]
    return _choose_relative_direction_by_score(game_state, candidates)


def _model_7_choose_action(game_state, valid):
    """Return Model 7A's action and its current ghost/intersection readings."""
    order = relative_direction_order()
    absolute_directions = {
        relative: pacman_perceptions.relative_to_absolute_direction(
            game_state, relative
        )
        for relative in order
    }
    valid_relative = [
        relative for relative in order
        if absolute_directions[relative] in valid
    ]
    ghost_distances = {
        relative: pacman_perceptions.ghost_distance_relative(game_state, relative)
        for relative in order
    }
    urgent = any(
        distance is not None and distance <= MODEL_7_URGENT_DISTANCE
        for distance in ghost_distances.values()
    )
    intersection = len(valid) >= 3

    # Without urgent danger, continue through a corridor. Intersections are
    # detected only from the exits available at Pac-Man's current cell.
    if not urgent and not intersection:
        if absolute_directions['front'] in valid:
            chosen = 'front'
        else:
            chosen = valid_relative[0]
        return chosen, urgent, intersection, ghost_distances

    exit_classes = {
        relative: _model_7_exit_class(ghost_distances[relative])
        for relative in valid_relative
    }
    best_class = min(exit_classes.values())
    candidates = [
        relative for relative in valid_relative
        if exit_classes[relative] == best_class
    ]
    chosen = _model_7_choose_exit(
        game_state,
        candidates,
        ghost_distances,
        prefer_farther_ghost=(best_class > 0),
    )
    return chosen, urgent, intersection, ghost_distances


def pacman_model_7(game_state):
    """Model 7A: choose exits by normal-ghost distance sensed on the four rays."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    chosen, _, _, _ = _model_7_choose_action(game_state, valid)
    set_pacman_relative_direction(game_state, chosen)


MODEL_8_COUNTER_MASK = 0b011


MODEL_8_PENDING_LEFT = 0b100


MODEL_8_COUNTER_LIMIT = 0b11


def _model_8_food_visible(game_state):
    return any(
        pacman_perceptions.score_pellets_relative(game_state, relative)[0] > 0
        for relative in relative_direction_order()
    )


def pacman_model_8(game_state):
    """Model 8: break repeated right turns during pellet-free exploration."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    memory_bits = pacman.get('memory_bits', 0) & 0b111
    right_turn_count = memory_bits & MODEL_8_COUNTER_MASK
    pending_left = bool(memory_bits & MODEL_8_PENDING_LEFT)
    food_visible = _model_8_food_visible(game_state)

    # Keep Model 7A as the source of normal movement, food choice and ghost safety.
    chosen, _, intersection, ghost_distances = _model_7_choose_action(
        game_state, valid
    )
    normal_ghost_visible = any(
        distance is not None for distance in ghost_distances.values()
    )

    # Any visible pellet interrupts the no-food counter. A pending turn is kept.
    if food_visible:
        right_turn_count = 0

    if pending_left:
        # If Model 7A already turns left at an intersection, the pending detour
        # has been fulfilled, even if food or a ghost caused that choice.
        if intersection and chosen == 'left':
            pending_left = False
            right_turn_count = 0
        # Only override Model 7A when the left route is safe and no food is visible.
        elif (
            intersection
            and not food_visible
            and not normal_ghost_visible
            and 'left' in [
                relative for relative in relative_direction_order()
                if pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative
                ) in valid
            ]
        ):
            chosen = 'left'
            pending_left = False
            right_turn_count = 0
    elif not food_visible and chosen == 'right':
        right_turn_count = min(right_turn_count + 1, MODEL_8_COUNTER_LIMIT)
        if right_turn_count == MODEL_8_COUNTER_LIMIT:
            pending_left = True

    pacman['memory_bits'] = (
        (MODEL_8_PENDING_LEFT if pending_left else 0)
        | right_turn_count
    )
    set_pacman_relative_direction(game_state, chosen)


MODEL_9_COUNTER_MASK = 0b011


MODEL_9_PENDING_LEFT = 0b100


MODEL_9_COUNTER_LIMIT = 0b11


def _model_9_food_visible(game_state):
    return any(
        pacman_perceptions.score_pellets_relative(game_state, relative)[0] > 0
        for relative in relative_direction_order()
    )


def pacman_model_9(game_state):
    """Model 9: Model 6 with the three-right-turn memory feature."""
    pacman = game_state['pacman']
    valid = game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size']
    )
    if not valid:
        return

    memory_bits = pacman.get('memory_bits', 0) & 0b111
    right_turn_count = memory_bits & MODEL_9_COUNTER_MASK
    pending_left = bool(memory_bits & MODEL_9_PENDING_LEFT)
    food_visible = _model_9_food_visible(game_state)

    # Model 6 remains the source of food choice and ghost-safety decisions.
    chosen, _, _, normal_ghost_visible = _model_6_choose_action(game_state, valid)
    intersection = len(valid) >= 3

    if food_visible:
        right_turn_count = 0

    if pending_left:
        if intersection and chosen == 'left':
            pending_left = False
            right_turn_count = 0
        elif (
            intersection
            and not food_visible
            and not normal_ghost_visible
            and 'left' in [
                relative for relative in relative_direction_order()
                if pacman_perceptions.relative_to_absolute_direction(
                    game_state, relative
                ) in valid
            ]
        ):
            chosen = 'left'
            pending_left = False
            right_turn_count = 0
    elif not food_visible and chosen == 'right':
        right_turn_count = min(right_turn_count + 1, MODEL_9_COUNTER_LIMIT)
        if right_turn_count == MODEL_9_COUNTER_LIMIT:
            pending_left = True

    pacman['memory_bits'] = (
        (MODEL_9_PENDING_LEFT if pending_left else 0)
        | right_turn_count
    )
    set_pacman_relative_direction(game_state, chosen)


PACMAN_MODEL_IN_USE = 9


PACMAN_MODELS = {
    1: pacman_model_1,
    2: pacman_model_2,
    3: pacman_model_3,
    4: pacman_model_4,
    5: pacman_model_5,
    6: pacman_model_6,
    7: pacman_model_7,
    8: pacman_model_8,
    9: pacman_model_9,
}


def pacman_reactive_agent(game_state, model_number=None, order=1):
    """Run one TP1 Pac-Man model, preserving its state in ``game_state``."""
    selected_model = PACMAN_MODEL_IN_USE if model_number is None else model_number
    policy = PACMAN_MODELS.get(selected_model)
    if policy is None:
        raise ValueError(f"Pac-Man model {selected_model} is not registered")
    update_pacman_hmm(game_state, order)
    policy(game_state)
