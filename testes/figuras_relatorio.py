"""Generate report figures with python -m testes.figuras_relatorio."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from testes.comparar_distancias import load_pairs

out = Path('relatorio/figuras')
out.mkdir(exist_ok=True)
pairs = load_pairs()
data = [x['m'] for x in pairs]
check = list(map(json.loads, Path('testes/confusao_saidas.jsonl').read_text().splitlines()))
P = [.1,.25,.5,.75,.9]
ticks = [f'{p:.0%}' for p in P]
navy, teal, red, gold = '#142e48','#05786f','#bd4737','#e7af45'
plt.rcParams.update({'font.size':11,'text.color':navy,'axes.labelcolor':navy,
                     'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#c3d1db','xtick.color':navy,'ytick.color':navy})
def save(name):
    plt.savefig(out/(name+'.png'), dpi=210, bbox_inches='tight',pad_inches=.12)
    plt.close()

def select(rows, **kw):
    return [x for x in rows if all(x[k]==v for k,v in kw.items())]

def total(rows,k):
    return sum(x[k] for x in rows)

def count(rows,s='victory'):
    return sum(x['status']==s for x in rows)

def fmt(x):
    return f'{x:,}'.replace(',',' ')

def matrix(ax,values,labels,cols,rows,title,colors):
    ax.imshow(values,cmap=LinearSegmentedColormap.from_list('scale',colors),aspect='auto',vmin=0,vmax=1)
    ax.set_xticks(range(len(cols)),cols)
    ax.set_yticks(range(len(rows)),rows)
    ax.tick_params(length=0,pad=8)
    ax.set_title(title,weight='bold',pad=12)
    for (i,j),v in np.ndenumerate(values):
        ax.text(j,i,labels[i][j],ha='center',va='center',color='white' if v>.58 else navy,weight='bold')
    for s in ax.spines.values():
        s.set_visible(False)

fig,axes=plt.subplots(1,2,figsize=(10,3),layout='constrained')
for order,ax in enumerate(axes,1):
    r=select(check,order=order)
    v=np.array([total(r,k) for k in ('tn','fp','fn','tp')]).reshape(2,2)
    f=v/v.sum(axis=1,keepdims=True)
    labels=[[fmt(x)+'\n'+f'{100*y:.1f}%'.replace('.',',') for x,y in zip(a,b)] for a,b in zip(v,f)]
    matrix(ax,f,labels,['Sem aviso','Com aviso'],['Livre','Ocupada'],f'{order}.ª ordem',['#eef4f7',teal])
save('confusao')

fig,axes=plt.subplots(1,2,figsize=(10,4.7),layout='constrained')
for o,ax in enumerate(axes,1):
    v=np.array([[count(select(data,order=o,model=m,accuracy=p)) for p in P] for m in range(1,10)])
    matrix(ax,v/80,v,ticks,[f'M{i}' for i in range(1,10)],f'{o}.ª ordem',['#eff5f8',teal])
save('vitorias')

fig,axes=plt.subplots(1,2,figsize=(10,3.55),layout='constrained')
for ax,(h,n,title) in zip(axes,[('hits','steps','Posição após a leitura'),('prediction_hits','forecasts','Posição no passo seguinte')]):
    for o,col in enumerate((navy,teal),1):
        groups=[select(data,accuracy=p,order=o) for p in P]
        ax.plot(ticks,[100*total(g,h)/total(g,n) for g in groups],marker='o',color=col,lw=2.5,label=f'{o}.ª ordem')
    ax.set(ylim=(-4,104),xlabel='Precisão do sensor',ylabel='Acerto (%)')
    ax.set_title(title,weight='bold')
    ax.grid(axis='y',alpha=.2)
    ax.legend(frameon=False,loc='center right')
save('inferencia')

fig,ax=plt.subplots(figsize=(9,3.2))
base=np.zeros(5)
for k,label,color in [('victory','Vitória',teal),('defeat','Morte',red),('interrupted','Interrupção',gold)]:
    v=np.array([count(select(data,model=8,order=2,accuracy=p),k) for p in P])
    ax.barh(ticks,v,left=base,color=color,label=label,height=.72)
    for i,x in enumerate(v):
        if x>=5:
            ax.text(base[i]+x/2,i,str(x),va='center',ha='center',weight='bold',color=navy if color==gold else 'white')
    base+=v
ax.invert_yaxis()
ax.set_xlim(0,100)
ax.set_ylabel('Precisão do sensor')
ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1),frameon=False)
save('desfechos')

fig,ax=plt.subplots(figsize=(9,3.15))
for o,dx,col in [(1,-.19,navy),(2,.19,teal)]:
    v=[]
    for m in range(1,10):
        g=select(pairs,order=o,model=m)
        v.append(count([x['e'] for x in g])-count([x['m'] for x in g]))
    bars=ax.bar(np.arange(9)+dx,v,.36,color=col,label=f'{o}.ª ordem')
    ax.bar_label(bars,labels=[f'{x:+}' if x else '0' for x in v],padding=3,fontsize=9)
ax.axhline(0,color=navy,lw=.7)
ax.set_xticks(range(9),[f'M{i}' for i in range(1,10)])
ax.set_ylim(-105,45)
ax.set_ylabel('Diferença de vitórias')
ax.legend(frameon=False,loc='lower right')
save('distancias')

fig,axes=plt.subplots(1,2,figsize=(9,2.4),layout='constrained')
for ax,o in zip(axes,(1,2)):
    ax.set(xlim=(-.6,2.6),ylim=(-.65,.85))
    ax.axis('off')
    ax.set_title(['Só sabemos que está em B','Sabemos que veio de A'][o-1],weight='bold')
    for j in range(3):
        ax.scatter(j,0,s=1700,color=teal if j==1 else '#e1eaef')
        ax.text(j,0,'ABC'[j],ha='center',va='center',weight='bold',color='white' if j==1 else navy)
    for x in (0,2):
        prob=50 if o==1 else 50*x
        ax.annotate('',xy=(.26 if x==0 else 1.74,0),xytext=(.75 if x==0 else 1.25,0),
                    arrowprops=dict(arrowstyle='->',lw=2,color=teal if prob else '#b3bdc8'))
        ax.text((1+x)/2,.23,f'{prob}%',ha='center',weight='bold')
save('corredor')

def traces():
    import os
    import io
    import contextlib
    from testes.campanha import MAP, headless
    from testes.observar_crenca import collect
    os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    with contextlib.redirect_stdout(io.StringIO()):
        headless()
        rows,_ = collect(.5)
        route,result = collect(.9,4,8)
    assert result['score']==243 and len(route)==3000
    fig,ax=plt.subplots(figsize=(9,2.7))
    for k,color,title in [('confidence',navy,'Massa no máximo'),('mass',teal,'Massa na posição real')]:
        ax.plot(range(21),[100*r[k] for r in rows[:21]],color=color,lw=2,
                marker='o' if k=='confidence' else '.',ls='-' if k=='confidence' else '--',label=title)
    wrong=[i for i,r in enumerate(rows[:21]) if r['real']!=r['reading']]
    ax.scatter(wrong,[-9]*len(wrong),marker='x',color=red,label='Leitura errada')
    ax.set(ylim=(-16,106),xticks=range(21),ylabel='Probabilidade (%)',xlabel='Passo')
    ax.legend(ncol=3,loc='lower center',bbox_to_anchor=(.5,1),frameon=False)
    save('crenca')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(9,3.8),gridspec_kw={'width_ratios':[1,1.5]},layout='constrained')
    wall=np.array([[int(c=='%') for c in line] for line in Path(MAP).read_text().splitlines()])
    ax.imshow(wall,cmap=LinearSegmentedColormap.from_list('map',['#ffffff','#d5dfe6']))
    ax.axis('off')
    path=[r['pacman'] for r in route]
    assert path[-300:]==path[-30:]*10
    ax.plot(*zip(*(path[-31:])),color=teal,lw=3)
    ax.scatter(*path[-1],s=45,color=red,zorder=3)
    ax.set_title('Últimos 300 passos',weight='bold')
    bx.plot([r['score'] for r in route],color=navy,lw=2)
    bx.axvspan(531,3000,color=gold,alpha=.18)
    bx.text(1750,130,'2 469 movimentos\nsem comer',ha='center',weight='bold')
    bx.set(xlabel='Passo',ylabel='Pontos',xlim=(0,3000),ylim=(0,265))
    bx.set_title('Evolução da pontuação',weight='bold')
    save('ciclo')

traces()
