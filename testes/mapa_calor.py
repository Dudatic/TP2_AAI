"""Render comparable belief maps for several sensor accuracies on one trajectory."""

import argparse
import json
import os
import random
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import pygame

import agents
import game_engine
from testes.reproduzir_filtros import apply_score_event, build_models


ACCURACIES = (0.1, 0.5, 0.9)
CELL = 13
MARGIN = 18
BACKGROUND = (21, 25, 32)
WHITE = (237, 241, 247)
MUTED = (171, 183, 199)
REAL = (255, 213, 92)
OBSERVED = (96, 212, 255)


def compare_at_step(trajectory, target_step, sensor_seed):
    states = {}
    for accuracy in ACCURACIES:
        positions, _, states[accuracy] = build_models({
            **trajectory, 'sensor_accuracy': accuracy,
        })
    indices = {position: index for index, position in enumerate(positions)}
    rng = random.Random(sensor_seed)
    for row in trajectory['observations']:
        ghost = tuple(row['real_ghost_position'])
        real_index = indices[ghost]
        draw = rng.random()
        wrong_index = rng.randrange(len(positions) - 1)
        if wrong_index >= real_index:
            wrong_index += 1
        examples = []
        for accuracy, model in states.items():
            observed_index = real_index if draw < accuracy else wrong_index
            apply_score_event(model, row)
            agents.bayesian_filter_second_order(observed_index, model)
            if row['step'] == target_step:
                belief = model['belief']
                peak = max(range(len(belief)), key=belief.__getitem__)
                examples.append({
                    'accuracy': accuracy,
                    'observed': positions[observed_index],
                    'mode': positions[peak],
                    'mode_probability': belief[peak],
                    'real_probability': belief[real_index],
                    'belief': belief,
                })
        if examples:
            return positions, ghost, examples
    raise ValueError(f'Passo {target_step} ausente da trajetória')


def render(trajectory, sensor_seed, step, positions, ghost, examples):
    grid, size = game_engine.load_map_from_file(trajectory['map'])
    width, height = (dimension * CELL for dimension in size)
    surface = pygame.Surface((3 * width + 4 * MARGIN, height + 190))
    surface.fill(BACKGROUND)
    pygame.font.init()
    title = pygame.font.SysFont('arial', 22, bold=True)
    body = pygame.font.SysFont('arial', 16)

    def label(value, x, y, color=WHITE, font=body):
        surface.blit(font.render(value, True, color), (x, y))

    label('Crença atual sobre a posição do Blinky', MARGIN, 13, font=title)
    label(f'HMM de 2.ª ordem · passo {step} · trajetória {trajectory["seed"]}'
          f' · semente do sensor {sensor_seed}', MARGIN, 43, MUTED)

    top = 96
    for index, example in enumerate(examples):
        x = MARGIN + index * (width + MARGIN)
        panel = pygame.Surface((width, height))
        panel.fill((8, 10, 14))
        for row, tiles in enumerate(grid):
            for col, tile in enumerate(tiles):
                if tile == game_engine.WALL:
                    pygame.draw.rect(panel, (44, 58, 76), (col * CELL, row * CELL, CELL - 1, CELL - 1))
        matrix = agents.vector_to_matrix(example['belief'], size, positions)
        agents.visualise_belief(matrix, panel, CELL)
        real_x, real_y = ghost
        seen_x, seen_y = example['observed']
        pygame.draw.rect(panel, REAL, (real_x * CELL, real_y * CELL, CELL, CELL), 2)
        pygame.draw.circle(panel, OBSERVED, (seen_x * CELL + CELL // 2, seen_y * CELL + CELL // 2), 3)
        surface.blit(panel, (x, top))
        label(f'Sensor a {example["accuracy"]:.0%}', x, 69, font=title)
        label(f'Leitura {example["observed"]}   ·   P(posição real) {example["real_probability"]:.2%}',
              x, top + height + 9)
        label(f'Célula mais provável {example["mode"]}   ·   {example["mode_probability"]:.2%}',
              x, top + height + 32, MUTED)

    legend_y = top + height + 65
    label(f'Posição real {ghost}', MARGIN, legend_y, REAL)
    label('Leitura do sensor', 225, legend_y, OBSERVED)
    colorbar = pygame.Surface((200, 1))
    samples = [i / 199 for i in range(200)]
    scale = agents.vector_to_matrix(samples, (200, 1), [(i, 0) for i in range(200)])
    agents.visualise_belief(scale, colorbar, 1)
    surface.blit(pygame.transform.scale(colorbar, (200, 8)), (445, legend_y + 5))
    label('0', 430, legend_y, MUTED)
    label('1', 652, legend_y, MUTED)
    label('Probabilidade', 675, legend_y, MUTED)
    return surface


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trajectory', type=Path, default=Path(__file__).with_name('trajectory_seed10.json'))
    parser.add_argument('--step', type=int, default=30)
    parser.add_argument('--sensor-seed', type=int, default=10)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('mapa_calor.png'))
    args = parser.parse_args()
    trajectory = json.loads(args.trajectory.read_text(encoding='utf-8'))
    positions, ghost, examples = compare_at_step(trajectory, args.step, args.sensor_seed)
    surface = render(trajectory, args.sensor_seed, args.step, positions, ghost, examples)
    pygame.image.save(surface, str(args.output))
    print(json.dumps({
        'step': args.step, 'sensor_seed': args.sensor_seed, 'real': ghost,
        'examples': [{key: value for key, value in row.items() if key != 'belief'} for row in examples],
    }))


if __name__ == '__main__':
    main()
