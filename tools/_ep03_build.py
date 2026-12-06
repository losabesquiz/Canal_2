import re,sys
sys.path.insert(0,'tools')
from _ep03_data import CH
from num2words import num2words
def conv(m):
    s=m.group(1); f=bool(m.group(2))
    n=int(s.replace('.',''))
    w=num2words(n,lang='es')
    if 1900<=n<=2099 and '.' not in s:
        w=num2words(n,lang='es')
    if f: w=w.replace('ientos','ientas')
    return w
def voice(t): return re.sub(r'(\d[\d.]*\d|\d)(\{f\})?',conv,t)
def clean(t): return t.replace('{f}','')
es=[];wk=['# Выпуск 3: Por qué después de los 50 te quedan menos amigos (y no es por la edad)\n']
for h,ps in CH:
    wk.append('\n## '+h+'\n')
    for e,r in ps:
        wk.append(clean(e)+'\n\n'+r+'\n')
        es.append(voice(e))
open('EP03_OZVUCHKA_ES.txt','w').write('\n\n'.join(es)+'\n')
open('EP03_RABOCHIJ_ES_RU.md','w').write('\n'.join(wk))
t=open('EP03_OZVUCHKA_ES.txt',encoding='utf-8').read()
print(len(t), len(CH))
print([ (h[:3],sum(len(voice(e)) for e,_ in ps)) for h,ps in CH])
print(re.findall(r'\d',t)[:5])
