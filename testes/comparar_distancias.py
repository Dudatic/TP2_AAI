"""Generate metric comparisons from the two validated sets of 9,000 games."""
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median

from testes.resumir_campanha import SOURCE, group, validate

EUCLIDEAN = Path('testes/campanha_euclidiana_9000.jsonl')
OUTPUT = Path('relatorio/Tabelas_Distancias.md')
STATES = ('victory', 'defeat', 'interrupted')
NAMES = ('Vitória', 'Morte', 'Interrupção')


def key(row):
    return row['order'], row['model'], row['accuracy'], row['seed']


def load_pairs():
    original = [json.loads(line) for line in SOURCE.read_text(encoding='utf8').splitlines()]
    revised = [json.loads(line) for line in EUCLIDEAN.read_text(encoding='utf8').splitlines()]
    validate(original)
    validate(revised, 'euclidean')
    index = {key(r): r for r in original}
    pairs = []
    for r in revised:
        m = index.pop(key(r))
        pairs.append(dict(order=r['order'], model=r['model'], accuracy=r['accuracy'],
                          seed=r['seed'], m=m, e=r))
    if index:
        raise ValueError('Referência sem par')
    return pairs


def number(x, places=2, sign=False):
    return format(x, ('+' if sign else '') + f'.{places}f').replace('.', ',')


def table(headers):
    return ['| ' + ' | '.join(headers) + ' |', '|' + '---:|' * len(headers)]


def line(*cells):
    return '| ' + ' | '.join(map(str, cells)) + ' |'


def transitions(pairs):
    return Counter((p['m']['status'], p['e']['status']) for p in pairs)


def summary(pairs):
    m, e = ([p[k] for p in pairs] for k in ('m','e'))
    cm, ce = (Counter(r['status'] for r in rows) for rows in (m,e))
    sm, se = (mean(r['score'] for r in rows) for rows in (m,e))
    gained = sum(p['e']['status']=='victory' and p['m']['status']!='victory' for p in pairs)
    lost = sum(p['m']['status']=='victory' and p['e']['status']!='victory' for p in pairs)
    assert gained - lost == ce['victory'] - cm['victory']
    return [len(pairs), number(sm), number(se), number(se-sm, sign=True),
            number(100*cm['victory']/len(pairs),1), number(100*ce['victory']/len(pairs),1),
            number(100*(gained-lost)/len(pairs),1,True), gained, lost,
            cm['defeat'], ce['defeat'], cm['interrupted'], ce['interrupted']]


def label(k, fields):
    return [f'{v:.0%}' if field=='accuracy' else v for field,v in zip(fields,k)]


def report(pairs):
    lines = [
        '# Manhattan e euclidiana em 9 000 pares de jogos',
        '',
        '[Interpretação e defesa](Comparacao_Distancias.md) · [Dados Manhattan](../testes/campanha_tp2_9000.jsonl) · '
        '[Dados euclidiana](../testes/campanha_euclidiana_9000.jsonl) · [Cálculo](../testes/comparar_distancias.py)',
        '',
        f"Versões experimentais M `{pairs[0]['m']['version']}` e E `{pairs[0]['e']['version']}`. "
        'Cada par partilha ordem, modelo, precisão e semente. M designa Manhattan e E a euclidiana. '
        'Δ é E menos M, calculado antes do arredondamento. As médias incluem as interrupções. '
        'V é a percentagem de vitórias em todos os jogos da linha. Só E e Só M contam pares em que '
        'apenas essa métrica venceu. D conta mortes e I conta interrupções aos 3 000 passos.',
    ]
    columns = ['Pares','Pontos M','Pontos E','Δ pontos','V M (%)','V E (%)','Δ p.p.',
               'Só E','Só M','D M','D E','I M','I E']
    for title,fields,names in [
            ('Total e ordem do HMM',('order',),['Ordem']),
            ('Precisão do sensor',('accuracy',),['Precisão']),
            ('Modelo e ordem',('model','order'),['Modelo','Ordem']),
            ('Ordem e precisão',('order','accuracy'),['Ordem','Precisão'])]:
        lines += ['', '## '+title, ''] + table(names+columns)
        if fields == ('order',):
            lines.append(line('Total',*summary(pairs)))
        for k,runs in group(pairs,*fields):
            lines.append(line(*label(k,fields),*summary(runs)))

    lines += ['', '## Mudanças de desfecho nas mesmas sementes', '',
              'As linhas indicam o desfecho com Manhattan, as colunas com a euclidiana. '
              'A diagonal conta pares com o mesmo desfecho, mesmo que a duração ou a pontuação sejam diferentes.', '']
    counts = transitions(pairs)
    lines += table(['M → E',*NAMES,'Total M'])
    for s,name in zip(STATES,NAMES):
        values = [counts[s,t] for t in STATES]
        lines.append(line(name,*values,sum(values)))
    lines.append(line('Total E',*(sum(counts[s,t] for s in STATES) for t in STATES),len(pairs)))

    lines += ['', '## Consistência entre sementes', '',
              'Para cada semente, contam-se as vitórias nos mesmos 90 pares '
              '(45 por ordem). As colunas indicam quantas das 100 sementes favorecem cada métrica '
              'ou dão um empate no número de vitórias. Um empate pode incluir desfechos trocados.', '']
    lines += table(['Ordem','Mais vitórias M','Empate','Mais vitórias E'])
    for (order,),runs in [(('Ambas',),pairs)] + group(pairs,'order'):
        margins = [sum((p['e']['status']=='victory') - (p['m']['status']=='victory')
                       for p in same_seed) for _,same_seed in group(runs,'seed')]
        lines.append(line(order,sum(d<0 for d in margins),margins.count(0),sum(d>0 for d in margins)))

    lines += ['', '## Exploração e classificação do perigo', '',
              'A estagnação conta jogos com 500 ou mais passos consecutivos sem comer. '
              'A mediana refere-se ao maior intervalo sem comer em cada partida. '
              'O contraste de limiar conta decisões da trajetória E em que a posição estimada '
              'está dentro do limiar pela euclidiana e fora por Manhattan. É medido antes do alerta '
              'por previsão adjacente. Não mede alterações de ação nem conta duas vezes um empate entre eixos.',
              '']
    lines += table(['Modelo','Ordem','Estagnação M','Estagnação E','Mediana M','Mediana E',
                    'Decisões E','Contrastes','Contrastes (%)','Jogos com contraste'])
    for k,runs in [(('Todos','Ambas'),pairs)] + group(pairs,'model','order'):
        longest = [[p[metric]['longest'] for p in runs] for metric in ('m','e')]
        changes = [r['e']['threshold_changes'] for r in runs]
        steps = sum(r['e']['steps'] for r in runs)
        lines.append(line(*k, *(sum(x>=500 for x in values) for values in longest),
                          *(number(median(values),1) for values in longest),
                          steps,sum(changes),number(100*sum(changes)/steps),sum(x>0 for x in changes)))

    fields = ('status','steps','score')
    lines += ['', '## Relação entre limiar e resultado', '',
              'Cada par é classificado pela presença de pelo menos um contraste na trajetória euclidiana. '
              'A primeira coluna de diferenças conta pares com alteração em pelo menos um dos três campos. '
              'A segunda conta apenas mudanças entre vitória, morte e interrupção.', '']
    lines += table(['Contraste','Pares','Desfecho, passos ou pontos diferentes','Desfecho diferente'])
    for flag in (False,True):
        subset = [p for p in pairs if bool(p['e']['threshold_changes']) == flag]
        changed = sum(any(p['m'][f]!=p['e'][f] for f in fields) for p in subset)
        lines.append(line('Sim' if flag else 'Não',len(subset),changed,
                          sum(p['m']['status']!=p['e']['status'] for p in subset)))

    for order in (1,2):
        lines += ['', f'## Ordem {order} por modelo e precisão', '',
                  'Cada linha contém 100 pares. As percentagens de vitórias são também contagens.', '']
        lines += table(['Modelo','Precisão']+columns)
        for (m,p),runs in group([r for r in pairs if r['order']==order],'model','accuracy'):
            lines.append(line(m,f'{p:.0%}',*summary(runs)))
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    data = load_pairs()
    OUTPUT.write_text(report(data),encoding='utf8')
    print(len(data), 'pares validados.', OUTPUT)
