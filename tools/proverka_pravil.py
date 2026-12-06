import re,sys
t=open(sys.argv[1],encoding='utf-8').read()
P=[p for p in t.split('\n\n') if p.strip()]
bad=[]
def f(ok,msg):
    print(('OK   ' if ok else 'НЕТ  ')+msg); 
    if not ok: bad.append(msg)
head=t[:450]
f('¿' in head, 'хук: вопрос зрителю в первых 450 знаках')
intro=''.join(P[:2]); f(len(intro)<=1100, f'вступление {len(intro)} знаков (≤1100)')
i=[m.start() for m in re.finditer(r'suscr[ií]b',t,re.I)]
f(len(i)>=2 and i[0]>=1800, f'подписка: первая на знаке {i[0] if i else None} (≥1800), всего {len(i)} (нужно ≥2)')
f(not re.search(r' — |—',t),'нет тире «слово — пояснение»')
col=[m.group(0) for m in re.finditer(r'[^.?!\n]{0,40}:[^\n]{0,30}',t)]
f(len(col)==0, f'двоеточий {len(col)}: '+'; '.join(c.strip() for c in col[:3]))
f(not re.search(r'\bno es\b[^.]{0,80}\bsino\b|\bni\b[^.]{0,60}\bsino\b',t,re.I),'нет «не X, а Z»')
sents=re.split(r'(?<=[.?!])\s+',t); short=[s for s in sents if len(s.split())<=2]
f(len(short)<=2, f'рубленых фраз ≤2 слов: {len(short)}')
for pat in ['siguiente capítulo','ahora vamos a','vamos a pasar','empieza lo mejor','y aquí empieza']:
    f(pat not in t.lower(),f'нет связки «{pat}»')
h=len(re.findall(r'\b(creo que|supongo|estoy seguro|yo diría)\b',t,re.I)); f(h<=2,f'«creo que/supongo» {h} раз (≤2)')
ok={'Estados Unidos','Hong Kong','Universidad','Harvard','Oxford','Stanford','Kansas','Alemania','China','Boston','Nexlev'}
names=set(re.findall(r'(?<=[a-záéíóúñ,] )[A-ZÁÉÍÓÚ][a-záéíóúñ]+(?: [A-ZÁÉÍÓÚ][a-záéíóúñ]+)?',t))
names={n for n in names if n not in ok and not any(o in n for o in ok)}
f(len(names)<=3,f'имена/заглавные в середине фраз: {sorted(names)[:8]} (≤3 имён)')
print('\nИТОГ:','всё проходит' if not bad else f'НЕ ПРОХОДИТ: {len(bad)} пунктов — исправить до выдачи')
print('Руками: пункты 8–16 в PRAVILA_ASEL_CHEKLIST_RU.md')
