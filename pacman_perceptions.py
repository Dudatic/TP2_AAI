import game_engine
import math
import random
import numpy as np


# TP1-compatible ghost perceptions derived from HMM vectors, not true coordinates.
def spawn_position(game_state):
    """Fixed map landmark, independent of the current ghost state."""
    landmark = game_state['ghosts'][0]
    return landmark['start_x'], landmark['start_y']


def local_exits(game_state):
    pacman = game_state['pacman']
    return game_engine.get_valid_directions(
        (pacman['x'], pacman['y']), game_state['grid'], game_state['grid_size'])


def hearing_distance(dx, dy, metric):
    if metric == 'euclidean':
        return math.hypot(dx, dy)
    if metric == 'manhattan':
        return abs(dx) + abs(dy)
    raise ValueError(f'Unknown hearing metric: {metric}')


def update_hearing(game_state, metric='manhattan'):
    """Project the global MAP onto its main relative axis, even through walls.

    Equal horizontal/vertical offsets signal both directions. Only the distance
    changes with the metric. A predicted collision one step away is urgent.
    """
    pacman = game_state['pacman']
    model = pacman['model']
    positions = game_state['valid_positions']
    x, y = pacman['x'], pacman['y']
    distances = {}
    belief = model['belief']
    peak = int(np.argmax(belief))
    if belief[peak] > 1 / len(positions):
        gx, gy = positions[peak]
        dx, dy = gx - x, gy - y
        distance = hearing_distance(dx, dy, metric)
        if dx and abs(dx) >= abs(dy):
            distances['right' if dx > 0 else 'left'] = distance
        if dy and abs(dy) >= abs(dx):
            distances['down' if dy > 0 else 'up'] = distance
    indices = model.get('indices')
    if indices is None:
        indices = {pos: i for i, pos in enumerate(positions)}
    for direction, pos in (('up',(x,y-1)), ('down',(x,y+1)),
                           ('left',(x-1,y)), ('right',(x+1,y))):
        i = indices.get(pos)
        if i is not None and model['prediction'][i] >= EXIT_DANGER_THRESHOLD:
            distances[direction] = 1
    model['hearing'] = distances
    return distances


def _directional_ghost_detected(game_state, direction, range):
    distance = ghost_distance_in_direction(game_state, direction)
    return distance is not None and (range is None or distance <= range)


def ghost_up(game_state, range=4):
    return _directional_ghost_detected(game_state, 'up', range)


def ghost_down(game_state, range=4):
    return _directional_ghost_detected(game_state, 'down', range)


def ghost_left(game_state, range=4):
    return _directional_ghost_detected(game_state, 'left', range)


def ghost_right(game_state, range=4):
    return _directional_ghost_detected(game_state, 'right', range)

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




# TP1 Pac-Man perception helpers, retained as the compatibility contract.
_COMPASS_DIRECTIONS = ('up', 'right', 'down', 'left')


_RELATIVE_OFFSETS = {'front': 0, 'right': 1, 'behind': 2, 'left': 3}


def relative_to_absolute_direction(game_state, relative_direction):
    """Convert front/right/behind/left to a grid direction from current heading."""
    heading = game_state['pacman']['direction']
    if heading not in _COMPASS_DIRECTIONS:
        heading = 'right'
    index = _COMPASS_DIRECTIONS.index(heading)
    offset = _RELATIVE_OFFSETS[relative_direction]
    return _COMPASS_DIRECTIONS[(index + offset) % len(_COMPASS_DIRECTIONS)]


def relative_direction_order():
    # Prefer turns over reversing when the current path is blocked.
    return ('front', 'right', 'left', 'behind')


def ghost_relative(game_state, relative_direction, range=4):
    absolute_direction = relative_to_absolute_direction(game_state, relative_direction)
    sensors = {
        'up': ghost_up,
        'right': ghost_right,
        'down': ghost_down,
        'left': ghost_left,
    }
    return sensors[absolute_direction](game_state, range=range)


def wall_relative(game_state, relative_direction):
    absolute_direction = relative_to_absolute_direction(game_state, relative_direction)
    sensors = {
        'up': wall_up,
        'right': wall_right,
        'down': wall_down,
        'left': wall_left,
    }
    return sensors[absolute_direction](game_state)


def count_pellets_relative(game_state, relative_direction):
    absolute_direction = relative_to_absolute_direction(game_state, relative_direction)
    counters = {
        'up': count_pellets_up,
        'right': count_pellets_right,
        'down': count_pellets_down,
        'left': count_pellets_left,
    }
    return counters[absolute_direction](game_state)


def score_pellets_relative(game_state, relative_direction):
    absolute_direction = relative_to_absolute_direction(game_state, relative_direction)
    return score_pellets_in_direction(game_state, absolute_direction)


def ghost_distance_in_direction(game_state, direction):
    model = game_state['pacman']['model']
    if 'indices' not in model or 'hearing' not in model:
        return update_hearing(game_state).get(direction)
    return model['hearing'].get(direction)


def ghost_distance_relative(game_state, relative_direction):
    absolute_direction = relative_to_absolute_direction(game_state, relative_direction)
    return ghost_distance_in_direction(game_state, absolute_direction)


# Counting helpers required by the imported TP1 Pac-Man models.
def _count_pellets_in_direction(game_state, direction):
    """Count dots and power pellets equally up to a wall or map edge."""
    pacman = game_state['pacman']
    grid = game_state['grid']
    dx, dy = {
        'up': (0, -1),
        'down': (0, 1),
        'left': (-1, 0),
        'right': (1, 0),
    }[direction]

    x, y = pacman['x'], pacman['y']
    pellet_count = 0
    while True:
        x += dx
        y += dy
        if y < 0 or y >= len(grid) or x < 0 or x >= len(grid[y]):
            break
        if grid[y][x] == game_engine.WALL:
            break
        if grid[y][x] in (game_engine.DOT, game_engine.POWER_PELLET):
            pellet_count += 1
    return pellet_count


def count_pellets_up(game_state):
    return _count_pellets_in_direction(game_state, 'up')


def count_pellets_down(game_state):
    return _count_pellets_in_direction(game_state, 'down')


def count_pellets_left(game_state):
    return _count_pellets_in_direction(game_state, 'left')


def count_pellets_right(game_state):
    return _count_pellets_in_direction(game_state, 'right')
