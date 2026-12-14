"""Replay one recorded sensor stream through both HMM filters offline."""

import argparse
import json
from pathlib import Path

import numpy as np

import agents
import game_engine


def build_models(trajectory):
    map_data, grid_size = game_engine.load_map_from_file(trajectory['map'])
    grid = [list(row) for row in map_data]
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile in (game_engine.PACMAN, game_engine.GHOST):
                grid[y][x] = game_engine.EMPTY

    valid_positions = [
        (x, y) for y, row in enumerate(grid) for x, tile in enumerate(row)
        if tile != game_engine.WALL
    ]
    recorded_positions = [tuple(position) for position in trajectory['valid_positions']]
    if valid_positions != recorded_positions:
        raise ValueError('A ordem de valid_positions não coincide com a do mapa gravado')

    position_indices = {position: index for index, position in enumerate(valid_positions)}
    num_states = len(valid_positions)
    transitions = [[0.0] * num_states for _ in valid_positions]
    for origin, position in enumerate(valid_positions):
        directions = game_engine.get_valid_directions(position, grid, grid_size)
        if not directions:
            transitions[origin][origin] = 1.0
            continue
        probability = 1.0 / len(directions)
        for direction in directions:
            destination = game_engine.compute_new_pos(position, direction)
            transitions[origin][position_indices[destination]] = probability

    accuracy = trajectory['sensor_accuracy']
    emissions = [
        [agents.calculate_observation_probability(valid_positions, state, reading, accuracy)
         for reading in range(num_states)]
        for state in range(num_states)
    ]
    common = {
        'num_states': num_states,
        'indices': position_indices,
        'spawn': next((x, y) for y, row in enumerate(map_data)
                      for x, tile in enumerate(row) if tile == game_engine.GHOST),
        'num_observations': num_states,
        'belief': [1.0 / num_states] * num_states,
        'T': np.asarray(transitions),
        'E': emissions,
        'has_observation': False,
    }
    first_order = {**common, 'belief': common['belief'][:]}
    second_order = {**common, 'belief': common['belief'][:],
                    'pair_transitions': agents.build_pair_transitions(transitions)}
    return valid_positions, first_order, second_order


def apply_score_event(model, row):
    # Old recordings with no per-turn score cannot reconstruct this signal.
    if 'score_before' in row:
        if row['score_before'] - model.get('previous_score', 0) >= 10:
            agents.reset_after_capture(model, model['spawn'])
        model['previous_score'] = row['score_before']


def replay(trajectory):
    positions, first, second = build_models(trajectory)
    readings = trajectory['observations']
    index_by_position = {position: index for index, position in enumerate(positions)}
    current_scores = {'order1': [], 'order2': []}
    next_scores = {'order1': [], 'order2': []}
    normalization_error = {'order1': 0.0, 'order2': 0.0}
    examples = []
    direction_example = None
    weaker_order2_example = None
    respawn_examples = []

    for t, row in enumerate(readings):
        # Both filters consume the identical recorded index. No sensor is called.
        observation = row['reading_index']
        if not 0 <= observation < len(positions):
            raise ValueError(f'Índice de leitura inválido no passo {t}: {observation}')
        apply_score_event(first, row)
        apply_score_event(second, row)
        agents.bayesian_filter(observation, first)
        agents.bayesian_filter_second_order(observation, second)

        true_position = tuple(row['real_ghost_position'])
        true_index = index_by_position[true_position]
        for label, model in (('order1', first), ('order2', second)):
            belief = model['belief']
            prediction = model['prediction']
            normalization_error[label] = max(
                normalization_error[label],
                abs(sum(belief) - 1.0), abs(sum(prediction) - 1.0),
                max(0.0, -min(belief)), max(0.0, -min(prediction)),
            )
            current_scores[label].append(belief[true_index])

        if t > 0:
            previous_real = tuple(readings[t - 1]['real_ghost_position'])
            jump_to_current = abs(true_position[0] - previous_real[0]) + abs(true_position[1] - previous_real[1])
            if jump_to_current > 1 and respawn_examples:
                respawn_examples[-1]['reading_index_at_reappearance'] = observation
                respawn_examples[-1]['sensor_position_at_reappearance'] = list(positions[observation])
                respawn_examples[-1]['sensor_was_accurate'] = positions[observation] == true_position
                respawn_examples[-1]['belief_order1_after_reading'] = first['belief'][true_index]
                respawn_examples[-1]['belief_order2_after_reading'] = second['belief'][true_index]

        if t + 1 < len(readings):
            next_position = tuple(readings[t + 1]['real_ghost_position'])
            next_index = index_by_position[next_position]
            p1 = first['prediction'][next_index]
            p2 = second['prediction'][next_index]
            for label, model in (('order1', first), ('order2', second)):
                next_scores[label].append(model['prediction'][next_index])

            difference = p1 - p2
            if difference > 1e-12 and (
                weaker_order2_example is None
                or difference > weaker_order2_example['order1_minus_order2']
            ):
                weaker_order2_example = {
                    'step': t,
                    'reading_index': observation,
                    'reading_position': list(positions[observation]),
                    'next_reading_index': readings[t + 1]['reading_index'],
                    'next_reading_position': list(positions[readings[t + 1]['reading_index']]),
                    'real_position_at_t': list(true_position),
                    'real_position_at_t_plus_1': list(next_position),
                    'probability_order1_at_real_next': p1,
                    'probability_order2_at_real_next': p2,
                    'order1_minus_order2': difference,
                    'order1_prediction_top': top_cells(first['prediction'], positions),
                    'order2_prediction_top': top_cells(second['prediction'], positions),
                    'order1_prediction_distribution': first['prediction'].tolist(),
                    'order2_prediction_distribution': second['prediction'].tolist(),
                }

            jump = abs(next_position[0] - true_position[0]) + abs(next_position[1] - true_position[1])
            if jump > 1:
                next_row = readings[t + 1]
                respawn_examples.append({
                    'prediction_step': t,
                    'reading_index_at_t': observation,
                    'real_position_at_t': list(true_position),
                    'next_reading_index': next_row['reading_index'],
                    'real_position_at_t_plus_1': list(next_position),
                    'manhattan_jump': jump,
                    'probability_order1_at_reappeared_position': p1,
                    'probability_order2_at_reappeared_position': p2,
                    'order1_prediction_top': top_cells(first['prediction'], positions),
                    'order2_prediction_top': top_cells(second['prediction'], positions),
                    'order1_prediction_distribution': first['prediction'].tolist(),
                    'order2_prediction_distribution': second['prediction'].tolist(),
                })

        pair_belief = second.get('pair_belief')
        if pair_belief:
            by_current = {}
            for (previous, current), mass in pair_belief.items():
                by_current.setdefault(current, []).append((previous, mass))
            for current, previous_states in by_current.items():
                previous_states = [entry for entry in previous_states if entry[1] >= 0.01]
                for i, (previous_a, mass_a) in enumerate(previous_states):
                    forecast_a = [0.0] * len(positions)
                    for (_, destination), transition in second['pair_transitions'][previous_a, current].items():
                        forecast_a[destination] += transition
                    for previous_b, mass_b in previous_states[i + 1:]:
                        forecast_b = [0.0] * len(positions)
                        for (_, destination), transition in second['pair_transitions'][previous_b, current].items():
                            forecast_b[destination] += transition
                        l1 = sum(abs(a - b) for a, b in zip(forecast_a, forecast_b))
                        score = min(mass_a, mass_b) * l1
                        if l1 > 0.0 and (direction_example is None or score > direction_example['_score']):
                            direction_example = {
                                '_score': score,
                                'step': t,
                                'reading_index': observation,
                                'reading_position': list(positions[observation]),
                                'next_reading_index': readings[t + 1]['reading_index']
                                if t + 1 < len(readings) else None,
                                'real_current_position': list(positions[current]),
                                'previous_a': list(positions[previous_a]),
                                'posterior_pair_mass_a': mass_a,
                                'forecast_given_previous_a': top_cells(forecast_a, positions),
                                'forecast_given_previous_a_distribution': forecast_a,
                                'previous_b': list(positions[previous_b]),
                                'posterior_pair_mass_b': mass_b,
                                'forecast_given_previous_b': top_cells(forecast_b, positions),
                                'forecast_given_previous_b_distribution': forecast_b,
                                'forecast_l1_distance': l1,
                                'real_next_position': list(tuple(readings[t + 1]['real_ghost_position']))
                                if t + 1 < len(readings) else None,
                                'probability_order1_at_real_next': first['prediction'][index_by_position[tuple(readings[t + 1]['real_ghost_position'])]]
                                if t + 1 < len(readings) else None,
                                'probability_order2_at_real_next': second['prediction'][index_by_position[tuple(readings[t + 1]['real_ghost_position'])]]
                                if t + 1 < len(readings) else None,
                                'aggregate_order2_prediction': top_cells(second['prediction'], positions),
                                'aggregate_order2_prediction_distribution': second['prediction'].tolist(),
                            }

        if not examples:
            distance = sum(abs(a - b) for a, b in zip(first['prediction'], second['prediction']))
            if distance > 1e-12:
                examples.append({
                    'step': t,
                    'reading_index': observation,
                    'reading_position': list(positions[observation]),
                    'real_position': list(true_position),
                    'next_real_position': list(tuple(readings[t + 1]['real_ghost_position']))
                    if t + 1 < len(readings) else None,
                    'prediction_l1_distance': distance,
                    'order1_top': top_cells(first['prediction'], positions),
                    'order2_top': top_cells(second['prediction'], positions),
                })

    def summary(scores):
        return {'steps': len(scores), 'mean_probability': sum(scores) / len(scores) if scores else None}

    if direction_example is not None:
        direction_example.pop('_score', None)

    return {
        'trajectory_seed': trajectory['seed'],
        'valid_positions': [list(position) for position in positions],
        'sensor_accuracy': trajectory['sensor_accuracy'],
        'trajectory_steps': len(readings),
        'same_observation_sequence': True,
        'sensor_called_during_replay': False,
        'actions_or_trajectory_generated_during_replay': False,
        'order1': {
            'mean_belief_at_real_current_position': summary(current_scores['order1']),
            'mean_prediction_at_real_next_position': summary(next_scores['order1']),
            'max_normalization_error': normalization_error['order1'],
        },
        'order2': {
            'mean_belief_at_real_current_position': summary(current_scores['order2']),
            'mean_prediction_at_real_next_position': summary(next_scores['order2']),
            'max_normalization_error': normalization_error['order2'],
        },
        'first_prediction_difference': examples[0] if examples else None,
        'direction_changes_conditional_prediction': direction_example,
        'example_order2_worse_at_next_position': weaker_order2_example,
        'prediction_at_reappearance': respawn_examples,
    }


def top_cells(distribution, positions, count=5):
    indices = [index for index, probability in enumerate(distribution) if probability > 0.0]
    indices = sorted(indices, key=distribution.__getitem__, reverse=True)[:count]
    return [{'position': list(positions[index]), 'probability': distribution[index]}
            for index in indices]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trajectory', default=Path(__file__).with_name('trajectory_seed10.json'))
    parser.add_argument('--output', default=Path(__file__).with_name('filter_replay_seed10.json'))
    args = parser.parse_args()
    with open(args.trajectory, encoding='utf-8') as trajectory_file:
        trajectory = json.load(trajectory_file)
    result = replay(trajectory)
    result["score_signal_available"] = all("score_before" in r for r in trajectory["observations"])
    with open(args.output, 'w', encoding='utf-8') as output_file:
        json.dump(result, output_file, indent=2)
        output_file.write('\n')
    print(json.dumps({'output': str(args.output), **result}, sort_keys=True))


if __name__ == '__main__':
    main()
