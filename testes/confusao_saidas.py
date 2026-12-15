"""Paired, offline exit occupancy evaluation: python -m testes.confusao_saidas."""
import contextlib
import io
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from testes.campanha import MAP, headless
from testes.observar_crenca import collect


def measure(case):
    import agents
    import game_engine as engine
    from pacman_perceptions import EXIT_DANGER_THRESHOLD
    p, seed = case['accuracy'], case['seed']
    with contextlib.redirect_stdout(io.StringIO()):
        rows, result = collect(p, seed, 8)
    if any(result[k] != case[k] for k in ('steps', 'status', 'score')):
        raise ValueError(case)
    grid, _ = engine.load_map_from_file(MAP)
    cells = tuple((x, y) for y, line in enumerate(grid)
                  for x, tile in enumerate(line) if tile != engine.WALL)
    spawn, = [c for c in cells if grid[c[1]][c[0]] == engine.GHOST]
    records = []
    for order, update in enumerate((agents.bayesian_filter, agents.bayesian_filter_second_order), 1):
        m = dict(agents._layout(cells, p, order), has_observation=False,
                 belief=[1 / len(cells)] * len(cells))
        counts = [0] * 4
        hits = forecasts = 0
        for row, nxt in zip(rows, rows[1:]):
            if row['capture']:
                agents.reset_after_capture(m, spawn)
            update(m['indices'][row['reading']], m)
            if order == 2 and cells[m['belief'].argmax()] != row['estimate']:
                raise ValueError((case, row['step']))
            if row['capture'] or nxt['capture']:
                continue
            forecasts += 1
            hits += int(cells[m['prediction'].argmax()] == nxt['real'])
            x, y = row['pacman']
            for cell in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
                if cell in m['indices']:
                    alert = m['prediction'][m['indices'][cell]] >= EXIT_DANGER_THRESHOLD
                    counts[2 * int(cell == nxt['real']) + int(alert)] += 1
        records.append(dict(accuracy=p, seed=seed, order=order, hits=hits,
                            forecasts=forecasts, tn=counts[0], fp=counts[1],
                            fn=counts[2], tp=counts[3]))
    return records


if __name__ == '__main__':
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                      PYGAME_HIDE_SUPPORT_PROMPT='1', OPENBLAS_NUM_THREADS='1')
    cases = [r for r in map(json.loads, Path('testes/campanha_tp2_9000.jsonl').read_text().splitlines())
             if r['model'] == 8 and r['order'] == 2]
    assert len(cases) == 500
    with ProcessPoolExecutor(6, initializer=headless) as pool:
        results = list(pool.map(measure, cases, chunksize=3))
    Path('testes/confusao_saidas.jsonl').write_text(
        ''.join(json.dumps(r)+'\n' for pair in results for r in pair), encoding='utf8')
