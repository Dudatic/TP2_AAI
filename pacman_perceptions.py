import game_engine
import random

def dot_up(game_state, range=1):
    pacman = game_state['pacman']
    
    visibility = 0
    while(visibility < range):
        ##check how far we can see. This is limited by both range and walls
        if pacman['y'] - visibility < 0 or game_state['grid'][pacman['y'] - visibility][pacman['x']] == game_engine.WALL:
            break
        else:
            if game_state['grid'][pacman['y']-visibility][pacman['x']] == game_engine.DOT or game_state['grid'][pacman['y']-visibility][pacman['x']] == game_engine.POWER_PELLET:
                return True
            visibility += 1
    return False
    
def dot_down(game_state, range=1):
    pacman = game_state['pacman']
    
    visibility = 0
    while(visibility < range):
        ##check how far we can see. This is limited by both range and walls
        if pacman['y'] + visibility >= game_state['grid_size'][1] or game_state['grid'][pacman['y'] + visibility][pacman['x']] == game_engine.WALL:
            break
        else:
            if game_state['grid'][pacman['y']+visibility][pacman['x']] == game_engine.DOT or game_state['grid'][pacman['y']+visibility][pacman['x']] == game_engine.POWER_PELLET:
                return True
            visibility += 1
    return False


    
def dot_left(game_state, range=1):
    pacman = game_state['pacman']
    
    visibility = 0
    while(visibility < range):
        ##check how far we can see. This is limited by both range and walls
        if pacman['x'] - visibility < 0 or game_state['grid'][pacman['y']][pacman['x'] - visibility] == game_engine.WALL:
            break
        else:
            if game_state['grid'][pacman['y']][pacman['x'] - visibility] == game_engine.DOT or game_state['grid'][pacman['y']][pacman['x'] - visibility] == game_engine.POWER_PELLET:
                return True
            visibility += 1
    return False
    
    
def dot_right(game_state, range=1):
    pacman = game_state['pacman']
    
    visibility = 0
    while(visibility < range):
        ##check how far we can see. This is limited by both range and walls
        if pacman['x'] + visibility >= game_state['grid_size'][0] or game_state['grid'][pacman['y']][pacman['x'] + visibility] == game_engine.WALL:
            break
        else:
            if game_state['grid'][pacman['y']][pacman['x'] + visibility] == game_engine.DOT or game_state['grid'][pacman['y']][pacman['x'] + visibility] == game_engine.POWER_PELLET:
                return True
            visibility += 1
    return False

def ghost_frightened(game_state):
    #returns true if at least one ghost is frightened

    for ghost in game_state['ghosts']:
        if ghost['alive'] and ghost['scared']:
            return True
    return False

def wall_up(game_state):
    pacman = game_state['pacman']
    
    if pacman['y'] == 0 or game_state['grid'][pacman['y'] - 1][pacman['x']] == game_engine.WALL:
        return True
    return False

def wall_down(game_state):
    pacman = game_state['pacman']
    
    if pacman['y'] == game_state['grid_size'][1]-1 or game_state['grid'][pacman['y'] + 1][pacman['x']] == game_engine.WALL:
        return True
    return False

def wall_left(game_state):
    pacman = game_state['pacman']
    
    if pacman['x'] == 0 or game_state['grid'][pacman['y']][pacman['x'] - 1] == game_engine.WALL:
        return True
    return False

def wall_right(game_state):
    pacman = game_state['pacman']
    
    if pacman['x'] == game_state['grid_size'][0]-1 or game_state['grid'][pacman['y']][pacman['x'] + 1] == game_engine.WALL:
        return True
    return False

def noisy_sensor(percept, true_prob = (0.9,0.1)):
    #true_prob = (prob of true|true, prob of true|false)    
    if percept:
        return random.random() < true_prob[0]
    else:
        return random.random() < true_prob[1]

def noisy_ghost_position_sensor(game_state, ind_ghost, prob):
    #the sensor returns the accurate position of the ghost with probability prob
    #and a random valid position otherwise (excludes cells with walls and the ghost's current position)
    if random.random()<prob:
        return (game_state['ghosts'][ind_ghost]['x'], game_state['ghosts'][ind_ghost]['y'])
    else:
        candidates = game_state['valid_positions'][:]
        candidates.remove((game_state['ghosts'][ind_ghost]['x'], game_state['ghosts'][ind_ghost]['y']))
        return random.choice(candidates)

def legal_exit_destinations(game_state):
    """Map each legal absolute direction to the adjacent destination cell."""
    pacman = game_state['pacman']
    position = (pacman['x'], pacman['y'])
    directions = game_engine.get_valid_directions(
        position, game_state['grid'], game_state['grid_size']
    )
    return {
        direction: game_engine.compute_new_pos(position, direction)
        for direction in directions
    }


def score_pellets_in_direction(game_state, direction):
    """Return (points, power-pellet count) along a straight route to a wall."""
    pacman = game_state['pacman']
    grid = game_state['grid']
    dx, dy = {
        'up': (0, -1), 'right': (1, 0), 'down': (0, 1), 'left': (-1, 0),
    }[direction]
    x, y = pacman['x'], pacman['y']
    points = 0
    power_pellets = 0
    while True:
        x += dx
        y += dy
        if y < 0 or y >= len(grid) or x < 0 or x >= len(grid[y]):
            break
        tile = grid[y][x]
        if tile == game_engine.WALL:
            break
        if tile == game_engine.DOT:
            points += 1
        elif tile == game_engine.POWER_PELLET:
            points += 5
            power_pellets += 1
    return points, power_pellets


EXIT_DANGER_THRESHOLD = 0.5


def risk_by_legal_exit(game_state, belief, prediction):
    """Return each legal exit's risk, the larger mass in belief/prediction.

    The returned mapping is keyed by absolute direction. It is also saved in
    ``game_state['pacman']['exit_risks']`` for decision diagnostics.
    """
    valid_positions = game_state['valid_positions']
    position_indices = {position: index for index, position in enumerate(valid_positions)}
    if len(belief) != len(valid_positions) or len(prediction) != len(valid_positions):
        raise ValueError("belief e prediction devem seguir valid_positions")

    risks = {}
    for direction, destination in legal_exit_destinations(game_state).items():
        if destination not in position_indices:
            raise ValueError(f"Destino legal {destination} ausente de valid_positions")
        index = position_indices[destination]
        risks[direction] = max(belief[index], prediction[index])

    game_state['pacman']['exit_risks'] = risks.copy()
    return risks


def dangerous_exits(game_state, belief, prediction, threshold=EXIT_DANGER_THRESHOLD):
    """Return legal exits mapped to True when risk is at least threshold."""
    return {
        direction: risk >= threshold
        for direction, risk in risk_by_legal_exit(game_state, belief, prediction).items()
    }
