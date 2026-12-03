"""Проверка выпуска на шаблонность против прошлых выпусков канала.
Запуск: python3 -I tools/proverka_shablona.py EP02_OZVUCHKA_ES.txt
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
print('\nИТОГ:', 'шаблонных совпадений нет' if problems==0 else f'есть совпадения ({problems}), переписать перед выдачей')
