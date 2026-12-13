"""Classify recorded ghost-path segments and detect respawn jumps."""

import argparse
import json
from pathlib import Path

import game_engine


def analyze(data):
    map_data, _ = game_engine.load_map_from_file(data['map'])
    width, height = len(map_data[0]), len(map_data)
    start = None
    for y, row in enumerate(map_data):
        for x, tile in enumerate(row):
            if tile == game_engine.GHOST:
                start = (x, y)
    if start is None:
        raise ValueError('O mapa não contém a posição inicial do fantasma')

    def degree(position):
        x, y = position
        return sum(
            1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if 0 <= x + dx < width and 0 <= y + dy < height
            and map_data[y + dy][x + dx] != game_engine.WALL
        )

    positions = [tuple(row['real_ghost_position']) for row in data['observations']]
    segments = {}
    for name, predicate in (
        ('corridor', lambda d: d == 2),
        ('junction', lambda d: d >= 3),
    ):
        spans = []
        span_start = None
        previous = None
        for index, position in enumerate(positions):
            if predicate(degree(position)):
                if span_start is None or index != previous + 1:
                    if span_start is not None:
                        spans.append((span_start, previous))
                    span_start = index
                previous = index
            elif span_start is not None:
                spans.append((span_start, previous))
                span_start = None
        if span_start is not None:
            spans.append((span_start, previous))
        spans.sort(key=lambda span: span[1] - span[0], reverse=True)
        segments[name] = [
            {
                'first_step': data['observations'][a]['step'],
                'last_step': data['observations'][b]['step'],
                'positions': [list(p) for p in positions[a:b + 1]],
            }
            for a, b in spans[:5]
        ]

    reappearances = []
    valid_positions = [tuple(position) for position in data['valid_positions']]
    for index in range(1, len(positions)):
        previous, current = positions[index - 1], positions[index]
        distance = abs(current[0] - previous[0]) + abs(current[1] - previous[1])
        if distance == 1:
            continue
        row = data['observations'][index]
        reading_position = valid_positions[row['reading_index']]
        distance_from_start = abs(current[0] - start[0]) + abs(current[1] - start[1])
        reappearances.append({
            'step': row['step'],
            'previous_real_position': list(previous),
            'real_position': list(current),
            'manhattan_jump': distance,
            'at_ghost_start': current == start,
            'one_step_from_ghost_start': distance_from_start == 1,
            'likely_respawn': distance > 1 and distance_from_start <= 1,
            'reading_index': row['reading_index'],
            'sensor_reading_position': list(reading_position),
            'sensor_was_accurate': reading_position == current,
        })

    return {
        'ghost_start_position': list(start),
        'corridor_segments': segments['corridor'],
        'junction_segments': segments['junction'],
        'reappearance_events': reappearances,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trajectory', default=Path(__file__).with_name('trajectory_seed10.json'))
    parser.add_argument('--output', default=Path(__file__).with_name('trajectory_analysis_seed10.json'))
    args = parser.parse_args()
    with open(args.trajectory, encoding='utf-8') as input_file:
        data = json.load(input_file)
    result = analyze(data)
    with open(args.output, 'w', encoding='utf-8') as output_file:
        json.dump(result, output_file, indent=2)
        output_file.write('\n')
    print(json.dumps({'output': str(args.output), **result}, sort_keys=True))


if __name__ == '__main__':
    main()
