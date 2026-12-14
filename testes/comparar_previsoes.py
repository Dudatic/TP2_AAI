"""Compare predictions on identical model-9 trajectories without feeding back truth."""
import os
from collections import Counter
from pathlib import Path

from testes.campanha import ACCURACIES, MAP, headless
from testes.observar_crenca import collect


def measure(rows, accuracy):
    import agents
    import game_engine as engine
    grid, _ = engine.load_map_from_file(MAP)
    positions = tuple((x, y) for y, row in enumerate(grid) for x, tile in enumerate(row)
                      if tile != engine.WALL)
    spawn, = [pos for pos in positions if grid[pos[1]][pos[0]] == engine.GHOST]
    result = []
    for order, update in enumerate((agents.bayesian_filter, agents.bayesian_filter_second_order), 1):
        model = dict(agents._layout(positions, accuracy, order), has_observation=False,
                     belief=[1/len(positions)] * len(positions))
        stats = Counter()
        for i, row in enumerate(rows[:-1]):
            if row['capture']:
                agents.reset_after_capture(model, spawn)
            update(model['indices'][row['reading']], model)
            if i == 0 or row['capture'] or rows[i+1]['capture']:
                continue
            if order == 2 and positions[model['belief'].argmax()] != row['estimate']:
                raise ValueError(f'Inconsistent replay at step {i}')
            forecast = model['prediction']
            previous = model['indices'][rows[i-1]['real']]
            actual = model['indices'][rows[i+1]['real']]
            stats['steps'] += 1
            stats['back'] += int(forecast.argmax() == previous)
            stats['hit'] += int(forecast.argmax() == actual)
            stats['mass'] += float(forecast[actual])
            stats['returned'] += int(previous == actual)
        result.append(stats)
    return result


if __name__ == '__main__':
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy', PYGAME_HIDE_SUPPORT_PROMPT='1')
    headless()
    lines = ['# Previsão nas mesmas trajetórias', '',
             'Para cada precisão, reproduziu-se a partida do modelo 9 com ordem 2 e semente 11. '
             'Os dois filtros receberam exatamente as mesmas leituras e o mesmo sinal de captura. '
             'A posição real serviu apenas para contar acertos e regressos. Excluíram-se os extremos '
             'sem posição anterior ou seguinte e as transições afetadas pelo reaparecimento. '
             'Este diagnóstico usa cinco jogos já incluídos na campanha, sem os somar novamente.',
             '', '| Precisão | Ordem | Passos | Máximo na célula anterior | Regresso real | Acerto futuro | Massa média no destino real |',
             '|---:|---:|---:|---:|---:|---:|---:|']
    for p in ACCURACIES:
        trace, _ = collect(p)
        for order, c in enumerate(measure(trace, p), 1):
            n = c['steps']
            lines.append(f"| {p:.0%} | {order} | {n} | {c['back']/n:.2%} | {c['returned']/n:.2%} | "
                         f"{c['hit']/n:.2%} | {c['mass']/n:.2%} |")
    lines += ['', 'O máximo escolhe a primeira célula em empates. A massa média no destino permite '
              'distinguir uma previsão cujo máximo falha de uma que exclui a posição real. '
              'A comparação isola o filtro nestas trajetórias. Não estima o efeito de trocar a política '
              'que controla o Pac-Man durante a partida.']
    Path('relatorio/Previsoes_Pareadas.md').write_text('\n'.join(lines)+'\n', encoding='utf8')
