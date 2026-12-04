"""Проверка выпуска на шаблонность против прошлых выпусков канала.
Запуск: python3 -I tools/proverka_shablona.py EP02_OZVUCHKA_ES.txt --row 4
(--row: номер строки выпуска в листе «Реестр»; тогда сравниваются и все колонки реестра с прошлыми выпусками)
Сравнивает чистую озвучку нового выпуска со всеми EP*_OZVUCHKA_ES.txt в папке:
1) общие связки из 4 слов (кроме служебных),
2) одинаковые начала фраз во вступлении и в концовке,
3) форма текста (длина, ритм) рядом с прошлыми выпусками.
Правило: в новом выпуске не должно быть общих связок с прошлыми, кроме названий исследований;
вступление и концовка не повторяют прошлые; форма отличается хотя бы по 3 цифрам из 6."""
import re,sys,glob,statistics as st
STOP=set('a al algo como con de del el ella en es esa ese eso esta este esto la las le les lo los más me mi muy no nos o para pero por que qué se si sí sin su sus te tu tú un una uno y ya hay era fue ser son está están'.split())
def sents(t): return [x.strip() for x in re.split(r'(?<=[.!?])\s+',re.sub(r'\s+',' ',t)) if x.strip()]
def words(s): return re.findall(r'\w+',s.lower())
def grams(ss,n=4):
    g={}
    for s in ss:
        w=words(s)
        for i in range(len(w)-n+1):
            k=w[i:i+n]
            if sum(x in STOP for x in k)>=3: continue
            g.setdefault(' '.join(k),s)
    return g
def shape(ss):
    L=[len(words(s)) for s in ss];t=' '.join(ss)
    return {'слов':sum(L),'среднее':round(st.mean(L),1),'разброс':round(st.pstdev(L),1),
            'коротких%':round(100*sum(x<=5 for x in L)/len(L)),'длинных%':round(100*sum(x>=25 for x in L)/len(L)),
            'вопросов':t.count('?')}
def opening(s): return ' '.join(words(s)[:3])
new=sys.argv[1]
ROW=int(sys.argv[sys.argv.index('--row')+1]) if '--row' in sys.argv else None
N=sents(open(new,encoding='utf-8').read())
gn=grams(N);sn=shape(N)
print('НОВЫЙ',new,sn)
problems=0
for old in sorted(glob.glob('EP*_OZVUCHKA_ES.txt')):
    if old==new: continue
    O=sents(open(old,encoding='utf-8').read())
    common=[k for k in gn if k in grams(O)]
    print(f'\n== против {old}: общих связок {len(common)}')
    for k in common: print('   ·',k,'| в новом:',gn[k][:80])
    ends_new={opening(s) for s in N[-8:]};ends_old={opening(s) for s in O[-8:]}
    beg_new={opening(s) for s in N[:10]};beg_old={opening(s) for s in O[:10]}
    same_end=ends_new&ends_old; same_beg=beg_new&beg_old
    if same_end: print('   концовка начинается так же:',same_end)
    if same_beg: print('   вступление начинается так же:',same_beg)
    so=shape(O)
    close=[k for k in sn if (abs(sn[k]-so[k])<=max(0.07*abs(so[k]),1.0))]
    print('   форма прошлого:',so,'| похожи:',close)
    problems+=len(common)+len(same_end)+len(same_beg)+(1 if len(close)>3 else 0)
# 4) совпадения с испанскими текстами хитов конкурентов (HIT*_SCENARIO_*.md): фразы хита не берём
def es_lines(path):
    out=[l for l in open(path,encoding='utf-8') if re.search(r'[áéíóúñ¿¡]',l) and not re.search(r'[а-яА-Я]',l)]
    return sents(' '.join(out))
for hit in sorted(glob.glob('HIT*_SCENARIO_*.md')):
    H=es_lines(hit)
    if not H: continue
    gh=grams(H); common=[k for k in gn if k in gh]
    print(f'\n== против хита {hit}: общих связок {len(common)}')
    for k in common: print('   ·',k,'| в новом:',gn[k][:80],'| в хите:',gh[k][:80])
    problems+=len(common)
print('\nИТОГ:', 'шаблонных совпадений нет' if problems==0 else f'есть совпадения ({problems}), переписать перед выдачей')

if ROW:
    import openpyxl
    ws=openpyxl.load_workbook('REESTR_KANAL2.xlsx',read_only=True)['Реестр']
    rows=list(ws.iter_rows(min_row=2,values_only=True))
    head=rows[0];data={i+2:r for i,r in enumerate(rows) if i>0 and r and r[1]}
    skip={'№','Символов','Глав','Слов по главам','Ритм','Тема (название)','Хит-основа','Вступление (секунд)','Визуальный','Музыка','Композиция'}
    KEY=('Стиль','Рамка','Заход','Хук','Форма названия','Надпись на обложке','Тип концовки','Структура','Герой')
    me=data[ROW];rp=0
    for r,row in data.items():
        if r>=ROW: continue
        same=[str(head[c])[:40] for c in range(len(head)) if head[c] and not any(str(head[c]).startswith(s) for s in skip)
              and me[c] and row[c] and str(me[c]).strip().lower()==str(row[c]).strip().lower()]
        key=[s for s in same if s.startswith(KEY)]
        print(f'\n== реестр: строка {ROW} против строки {r}: одинаковых колонок {len(same)}')
        for s in same: print('   =',s)
        if r==ROW-1 and key: print('   !!! совпадают ключевые колонки с прошлым выпуском:',key); rp+=len(key)
    import os
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from roli import roles,unknown,family_of,sim
    # каркас сравниваем по РОЛЯМ шагов (tools/roli.py), не по названиям: «час-1» и «слой-1» — один и тот же пункт списка
    kc=next((c for c,h in enumerate(head) if h and str(h).startswith('Каркас')),None)
    fc=next((c for c,h in enumerate(head) if h and str(h).startswith('Тип каркаса')),None)
    if kc is not None and me[kc]:
        mine=str(me[kc]).split(' → ')
        nez=unknown(mine)
        if nez: print('   !!! шаги без роли, дописать в tools/roli.py (иначе сходство занижено):',nez); rp+=1
        prev=[r for r in sorted(data) if r<ROW and data[r][kc]]
        for r in prev:
            ratio=sim(roles(mine),roles(str(data[r][kc]).split(' → ')))
            print(f'   каркас по ролям: сходство со строкой {r} = {ratio:.2f}'+('   ← тот же каркас (0.5 и выше)' if ratio>=0.5 else ''))
        from roli import WINDOW,LIST_CAP
        lastw=[sim(roles(mine),roles(str(data[r][kc]).split(' → '))) for r in prev[-WINDOW:]]
        if lastw and max(lastw)>=0.5: print(f'   !!! каркас похож по ролям на один из последних {WINDOW} выпусков (0.5 и выше): взять другой каркас (tools/karkas.py)'); rp+=1
        def fam(row): return str(row[fc]).strip() if fc is not None and row[fc] else family_of(str(row[kc]).split(' → '))
        fp=[fam(data[r]) for r in prev]
        me_f=fam(me)
        print(f'   семья каркаса: {me_f}, у прошлых выпусков: {fp[-10:]}')
        if me_f in fp[-WINDOW:]: print(f'   !!! семья «{me_f}» уже была в последних {WINDOW} выпусках'); rp+=1
        if me_f=='список' and fp[-10:].count('список')>=LIST_CAP: print(f'   !!! «список» уже {LIST_CAP} раза в последних 10 выпусках'); rp+=1
    # длина: ступень (1000 знаков) не повторяется в последних 10 выпусках, от двух последних отличается на 3000 и больше
    lc=next((c for c,h in enumerate(head) if h and str(h).startswith('Символов')),None)
    if lc is not None and me[lc]:
        def stp(v): return round(int(str(v).replace(' ',''))/1000)*1000
        mine_l=stp(me[lc]);prev_l=[stp(data[r][lc]) for r in sorted(data) if r<ROW and data[r][lc]]
        print(f'   длина: ступень {mine_l}, у прошлых: {prev_l[-10:]}')
        if mine_l in prev_l[-10:]: print('   !!! такая длина (до 1000 знаков) уже была в последних 10 выпусках'); rp+=1
        if any(abs(mine_l-x)<3000 for x in prev_l[-2:]): print('   !!! длина ближе 3000 знаков к одному из двух последних выпусков'); rp+=1
    # окна «СТРОГО» из листа «Меню отличий» (колонка «Режим»): похожее значение не берём, если оно было в последних N выпусках
    import difflib
    STRICT={'Стиль из каталога':6,'Форма названия':5,'Надпись на обложке':5,'Герой':4,'Заход':5,'Хук':5,'Тип концовки':5,'Вопрос к зрителю':4,'Предметы-якоря':10}
    def cidx(name): return next((c for c,h in enumerate(head) if h and str(h).startswith(name)),None)
    prevrows=[data[r] for r in sorted(data) if r<ROW]
    for name,win in STRICT.items():
        c=cidx(name)
        if c is None or not me[c]: continue
        mine_v=str(me[c]).strip().lower()
        for k,row in enumerate(prevrows[-win:]):
            if not row[c]: continue
            other=str(row[c]).strip().lower()
            if name=='Стиль из каталога':
                import re as _re
                a,b=_re.match(r'\d+',mine_v),_re.match(r'\d+',other)
                hit=bool(a and b and a.group()==b.group())
            elif name=='Предметы-якоря':
                A={x.strip() for x in mine_v.split(',') if x.strip()};B={x.strip() for x in other.split(',') if x.strip()}
                hit=bool(A&B)
            elif name=='Герой':
                hit=mine_v==other and mine_v!='нет героя'
            else:
                hit=difflib.SequenceMatcher(None,mine_v,other).ratio()>=0.6
            if hit: print(f'   !!! «{name}» похоже на выпуск из последних {win}: {str(row[1])[:50]}'); rp+=1; break
    print('ИТОГ реестра:','нарушений нет' if rp==0 else f'нарушений {rp}: поменять ключевые колонки или каркас')
