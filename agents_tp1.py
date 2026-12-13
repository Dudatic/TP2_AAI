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
        #pacman['previous_direction'] = pacman['direction']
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
    

def stationary_agent(ghost, game_state):
    pass
    
#ACTIONS
def up(game_state):
    game_engine.set_pacman_direction(game_state,'up')
    
def down(game_state):
    game_engine.set_pacman_direction(game_state,'down')
    
def left(game_state):
    game_engine.set_pacman_direction(game_state,'left')
    
def right(game_state):
    game_engine.set_pacman_direction(game_state,'right')


def relative_direction_order():
    return pacman_perceptions.relative_direction_order()


MODEL_1_DIRECTION_PRIORITY = ('front', 'left', 'right', 'behind')


def set_pacman_relative_direction(game_state, relative_direction):
    absolute_direction = pacman_perceptions.relative_to_absolute_direction(
        game_state, relative_direction
    )
    game_engine.set_pacman_direction(game_state, absolute_direction)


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
            game_engine.set_pacman_direction(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(
        game_state, valid, ghosts, MODEL_1_DIRECTION_PRIORITY
    )
    if escape_direction is not None:
        game_engine.set_pacman_direction(game_state, escape_direction)
    elif pacman['direction'] in valid:
        game_engine.set_pacman_direction(game_state, pacman['direction'])
    else:
        for relative_direction in MODEL_1_DIRECTION_PRIORITY:
            absolute_direction = pacman_perceptions.relative_to_absolute_direction(
                game_state, relative_direction
            )
            if absolute_direction in valid:
                game_engine.set_pacman_direction(game_state, absolute_direction)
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
            game_engine.set_pacman_direction(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        game_engine.set_pacman_direction(game_state, escape_direction)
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
            game_engine.set_pacman_direction(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        game_engine.set_pacman_direction(game_state, escape_direction)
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
            game_engine.set_pacman_direction(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        game_engine.set_pacman_direction(game_state, escape_direction)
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
            game_engine.set_pacman_direction(game_state, absolute_action)
            return

    escape_direction = _choose_relative_ghost_escape(game_state, valid, ghosts)
    if escape_direction is not None:
        game_engine.set_pacman_direction(game_state, escape_direction)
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



##---TP1---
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


def pacman_reactive_agent(game_state):
    """Run the selected numbered Pac-Man model."""
    policy = PACMAN_MODELS.get(PACMAN_MODEL_IN_USE)
    if policy is None:
        raise ValueError(f"Pac-Man model {PACMAN_MODEL_IN_USE} is not registered")
    policy(game_state)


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
    
    


def get_neighbours(s, valid_positions):
    valid_neighbours = []
    xs, ys = valid_positions[s]
    for x in (xs-1, xs, xs+1):
        for y in (ys-1, ys, ys+1):
            if (x, y) in valid_positions:
                valid_neighbours.append(valid_positions.index((x,y)))
    return valid_neighbours
            

    
    
