"""Validate all 90 cells before producing the experimental tables."""
from collections import Counter, defaultdict
from itertools import product
import hashlib
import json
from pathlib import Path
from statistics import mean

from testes.campanha import ACCURACIES, LIMIT, MAP, version

SOURCE = Path('testes/campanha_tp2_9000.jsonl')
OUTPUT = Path('relatorio/Resultados_TP2_9000.md')


# The frozen tp-v2 dataset predates the metric parameter. Check its contents
# against the original Git blob instead of expecting today's simulator hash.
REFERENCE_SHA256 = 'a2b3079278694451de1965f4c51ab67e1e56030dcd5733819d02c3207f14e9c2'


def validate(rows, metric='manhattan'):
    expected = set(product((1, 2), range(1, 10), ACCURACIES, range(1, 101)))
    tag = version()
    if rows and rows[0]['version'] == '1b62ad02314aef7d':
        data = SOURCE.read_bytes().replace(b'\r\n', b'\n')
        if hashlib.sha256(data).hexdigest() != REFERENCE_SHA256 or rows != [
            json.loads(line) for line in data.splitlines()
        ]:
            raise ValueError('A referência Manhattan difere do commit 5f58f87')
        tag = '1b62ad02314aef7d'
    for r in rows:
        key = (r['order'], r['model'], r['accuracy'], r['seed'])
        if key not in expected:
            raise ValueError(f'Chave repetida ou inesperada {key}')
        expected.remove(key)
        if r.get('metric','manhattan') != metric:
            raise ValueError(f'Métrica diferente em {key}')
        if metric == 'euclidean' and not 0 <= r['threshold_changes'] <= r['steps']:
            raise ValueError(f'Contagem de limiares inválida em {key}')
        if (r['version'], r['map'], r['limit']) != (tag, MAP, LIMIT):
            raise ValueError(f'Configuração ou versão diferente em {key}')
        if r['status'] not in ('defeat', 'victory', 'interrupted'):
            raise ValueError(key)
        if r['status'] == 'interrupted' and r['steps'] != LIMIT:
            raise ValueError(key)
        if not (0 <= r['hits'] <= r['steps'] <= LIMIT and
                0 <= r['prediction_hits'] <= r['forecasts'] == r['steps'] - 1 - r['captures']
                and 0 <= r['mass'] <= r['steps'] and r['pellets'] <= r['score']):
            raise ValueError(f'Contagens inválidas em {key}')
    if expected:
        raise ValueError(f'Faltam {len(expected)} jogos')


def group(rows, *keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    return sorted(groups.items())


def metrics(rows):
    counts = Counter(r['status'] for r in rows)
    won = counts['victory']
    return (f"{mean(r['score'] for r in rows):.2f} | {won} | {counts['defeat']} | "
            f"{counts['interrupted']} | {won / len(rows):.1%}")


def report(rows):
    validate(rows)
    lines = [
        '# TP2 — Resultados das 9 000 partidas',
        '',
        '## Protocolo',
        '',
        f"Versão experimental `{rows[0]['version']}`. [Dados por partida](../{SOURCE.as_posix()}) · "
        '[Avaliação](../testes/campanha.py) · [Validação e tabelas](../testes/resumir_campanha.py).',
        '',
        'Cada modelo jogou com as sementes 1 a 100 em cada uma das cinco precisões e nas duas ordens. '
        'O mapa foi `originalClassic-single-ghost.txt`, com Blinky e movimento aleatório quando assustado. '
        'A experiência usa o ciclo do motor do projeto, com a apresentação gráfica desativada. '
        'O avaliador observa a posição real só depois de a ação ter sido escolhida, antes do movimento.',
        '',
        'Uma partida que ainda decorria ao fim de 3 000 passos ficou registada como interrupção. '
        'A média inclui os pontos acumulados até ao fim ou ao limite. A taxa de vitória divide as vitórias '
        'por todas as partidas da condição. Uma pontuação elevada pode coexistir com a falta de progresso.',
        '',
        '## Comparação por modelo',
        '',
        'Cada linha reúne 500 jogos com igual peso para cada precisão. A última coluna conta os jogos '
        'com pelo menos 500 passos consecutivos sem recolher uma pastilha. Este indicador mede estagnação '
        'e por si só não demonstra um ciclo.',
        '',
        '| Modelo | Ordem | Média | Vitórias | Derrotas | Interrupções | Taxa de vitória | Estagnação |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for (m, o), runs in group(rows, 'model', 'order'):
        stalled = sum(r['longest'] >= 500 for r in runs)
        lines.append(f'| {m} | {o} | {metrics(runs)} | {stalled} |')
    lines += [
        '', '## Qualidade da estimativa e da previsão', '',
        'As percentagens abaixo dão o mesmo peso a cada decisão. Os jogos mais longos contribuem mais. '
        'A estimativa compara a célula mais provável após a leitura com a posição real no mesmo instante. '
        'A previsão compara o máximo previsto no instante anterior com a posição atual, excluindo os '
        'reaparecimentos e a primeira leitura. Os empates usam a primeira célula na ordem do mapa. '
        'A massa média indica a probabilidade que o filtro atribuiu à posição real. Uma massa nula '
        'significa que o filtro excluiu por completo a posição verdadeira.',
        '',
        '| Precisão | Ordem | Decisões | Acerto atual | Acerto futuro | Massa média real | Massa nula | Reaparecimentos observados |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    for (p, o), runs in group(rows, 'accuracy', 'order'):
        totals = {k:sum(r[k] for r in runs) for k in
                  ('steps','forecasts','hits','prediction_hits','mass','zero_mass','captures')}
        n = totals['steps']
        lines.append(f"| {p:.0%} | {o} | {n} | {totals['hits']/n:.2%} | "
                     f"{totals['prediction_hits']/totals['forecasts']:.2%} | "
                     f"{totals['mass']/n:.2%} | {totals['zero_mass']} | {totals['captures']} |")
    lines += [
        '',
        'Na primeira ordem, uma leitura precisa concentra a massa na célula atual. No corredor, '
        'esta massa divide-se em partes iguais pelas duas saídas. Uma pequena massa residual em '
        'células anteriores pode tornar a célula de proveniência o máximo da previsão, precisamente '
        'o regresso que o fantasma evita. Assim, um acerto futuro baixo no máximo não implica '
        'probabilidade nula no destino correto. A ordem 2 retém a direção inferida pelos pares '
        'e elimina o regresso onde há alternativas. No [ensaio sobre trajetórias idênticas](Previsoes_Pareadas.md) '
        'do modelo 9 com semente 11 e precisão de 90%, o máximo da previsão de primeira ordem '
        'apontou para a célula anterior em 98,77% dos 649 passos elegíveis. O fantasma regressou '
        'em apenas 0,77%. A ordem 2 acertou no destino em 86,44% dos passos, contra 1,54% na ordem 1. '
        'Apesar disso, a ordem 1 ainda atribuiu, em média, 44,23% de massa ao destino real.',
        '', '## Efeito da segunda ordem na conclusão do mapa', '',
        'Cada par usa o mesmo modelo, precisão e semente. A semente igual não garante leituras '
        'iguais ao longo do jogo, pois as ações alteram a trajetória e os momentos de consumo. '
        'As diferenças são descritivas. Uma previsão mais precisa pode coexistir com uma rota repetitiva.',
        '',
        '| Modelo | Vitória só na 1.ª | Vitória só na 2.ª | Vitória em ambas | Sem vitória em ambas | Variação da taxa (p.p.) |',
        '|---:|---:|---:|---:|---:|---:|',
    ]
    for (m,), runs in group(rows, 'model'):
        pairs = Counter(tuple(r['status']=='victory' for r in sorted(pair,key=lambda r:r['order']))
                        for _, pair in group(runs, 'accuracy', 'seed'))
        first, second = pairs[True,False], pairs[False,True]
        lines.append(f'| {m} | {first} | {second} | {pairs[True,True]} | {pairs[False,False]} | {(second-first)/5:+.1f} |')
    lines += [
        '', '## Limitações observadas', '',
        'O modelo 1 reage ao perigo sem procurar comida explicitamente. Os modelos 2 a 7 podem repetir '
        'a mesma saída quando nenhuma pastilha é visível. Com o modelo 2, ordem 2, precisão de 75% '
        'e semente 1, o avaliador encontrou duas voltas iguais de 30 passos a partir do passo 487, '
        'com 243 pontos. Na interseção do passo 489, as três saídas tinham zero pontos de comida visível. '
        'A partida terminou no limite com seis pastilhas por recolher. Reproduzir com '
        '`python -B -m testes.diagnosticar_ciclo --model 2 --seed 1 --sensor-accuracy 0.75`.',
        '',
        'Os modelos 8 e 9 tentam contrariar estes ciclos com um desvio pendente. Se não surgir uma '
        'esquerda disponível e segura, a memória não garante o fim do ciclo. A direção do máximo '
        'também pode apontar para um fantasma separado por uma parede ou para uma hipótese com '
        'pouca massa. A audição global não fornece uma rota até à posição estimada.',
    ]
    for order in (1, 2):
        lines += ['', f'## Resultados por precisão — ordem {order}', '',
                  '| Modelo | Precisão | Falha | Média | Vitórias | Derrotas | Interrupções | Taxa de vitória |',
                  '|---:|---:|---:|---:|---:|---:|---:|---:|']
        for (m, p), runs in group([r for r in rows if r['order']==order], 'model','accuracy'):
            lines.append(f'| {m} | {p:.0%} | {1-p:.0%} | {metrics(runs)} |')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    records = [json.loads(line) for line in SOURCE.read_text(encoding='utf8').splitlines()]
    OUTPUT.write_text(report(records), encoding='utf8')
    print(f'{len(records)} jogos validados. {OUTPUT}')
