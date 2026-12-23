# Пересобирает pages/index.html из KANALY_MODA.xlsx. Запуск из корня репозитория: python3 pages/make_page.py
import openpyxl, html, re
wb=openpyxl.load_workbook('KANALY_MODA.xlsx')
E=lambda v: html.escape(str(v if v is not None else ''))
def fmt(n):
    try: n=float(n)
    except (TypeError,ValueError): return '—'
    if n>=1e6: return f"{n/1e6:.2f}M".replace('.00M','M')
    return f"{n/1e3:.1f}K".replace('.0K','K') if n>=1e3 else str(int(n))
old=open('pages/index.html',encoding='utf-8').read()
tabs='';secs='';n_all=0
for i,name in enumerate(wb.sheetnames[:3]):
    cards='';k=0
    for r in wb[name].iter_rows(min_row=2,values_only=True):
        if not r[1]: continue
        k+=1
        rpm=f"RPM ≈ {r[8]:.2f} $" if isinstance(r[8],(int,float)) else "RPM нет данных"
        rev=f" · доход ≈ {r[9]:.0f} $/мес (оценка)" if isinstance(r[9],(int,float)) and r[9] else ""
        note=E(r[15]); note=re.sub(r'\beliseduval\.netlify\.app\b','<a class="l" href="https://eliseduval.netlify.app" target="_blank" rel="noopener">eliseduval.netlify.app</a>',note)
        cards+=f'''<div class="card"><span class="star">{E(r[0])}</span><a class="n" href="{E(r[2])}" target="_blank" rel="noopener">{E(r[1])}</a>
<div class="meta">{E(r[3])}</div>
<div class="meta">Подписчиков: {fmt(r[4])} · просмотров в мес.: {fmt(r[5])} · всего: {fmt(r[6])} · ролик ~{E(r[10])} мин · последний: {E(r[12] or '—')}</div>
<div class="meta">{rpm}{rev} · монетизация: {E(r[7])}</div>
<div class="ru">{E(r[14])}</div><div class="note">{note}</div></div>'''
    on=' on' if i==0 else ''
    tabs+=f'<button data-t="s{i}" class="{on.strip()}">{E(name)} ({k})</button>'
    secs+=f'<div class="sec{on}" id="s{i}">{cards}</div>\n'; n_all+=k
# Мужские + Arthur Whitcombe (из общей таблицы)
extra=[]
cards='';k=0
for r in wb['Мужская мода (для справки)'].iter_rows(min_row=2,values_only=True):
    if not r[0]: continue
    k+=1; extra.append((r[0],r[1]))
    rev=f" · доход ≈ {r[7]:.0f} $/мес (оценка)" if r[7] else ""
    rpm=f"RPM ≈ {r[6]:.2f} $" if isinstance(r[6],(int,float)) else "RPM нет данных"
    cards+=f'''<div class="card"><a class="n" href="{E(r[1])}" target="_blank" rel="noopener">{E(r[0])}</a>
<div class="meta">{E(r[2])}</div><div class="meta">Подписчиков: {fmt(r[3])} · просмотров в мес.: {fmt(r[4])}</div>
<div class="meta">{rpm}{rev} · монетизация: {E(r[5])}</div><div class="ru">{E(r[8])}</div></div>'''
tabs+=f'<button data-t="s3" class="">Мужские ({k})</button>'; secs+=f'<div class="sec" id="s3">{cards}</div>\n'; n_all+=k
cards='';k=0
for r in openpyxl.load_workbook('KANALY_ORIENTIRY.xlsx')['Каналы'].iter_rows(min_row=2,values_only=True):
    if r[1]!='Arthur Whitcombe': continue
    k+=1; extra.append((r[1],r[4]))
    note=re.sub(r'https://www\.arthurwhitcombe\.shop/',lambda m:f'<a class="l" href="{m[0]}" target="_blank" rel="noopener">{m[0]}</a>',E(r[9]))
    cards+=f'''<div class="card"><a class="n" href="{E(r[4])}" target="_blank" rel="noopener">{E(r[1])}</a>
<div class="meta">{E(r[2])}</div><div class="ru">{E(r[8])}</div><div class="note">{note}</div></div>'''
tabs+=f'<button data-t="s4" class="">Дом и порядок, ведущий мужчина ({k})</button>'; secs+=f'<div class="sec" id="s4">{cards}</div>\n'; n_all+=k
s=re.sub(r'<div class="tabs">.*?</div>\n.*?(?=<script>)',lambda m:f'<div class="tabs">{tabs}</div>\n{secs}',old,count=1,flags=re.S)
if 'a.l{' not in s: s=s.replace('</style>','a.l{color:inherit}</style>',1)
open('pages/index.html','w',encoding='utf-8').write(s)
links=re.findall(r'class="n" href="([^"]+)"[^>]*>([^<]+)<',s)
a={r[1]:r[2] for r in wb['Все языки вместе'].iter_rows(min_row=2,values_only=True)}
a.update(extra)
print('каналов',n_all,'ссылок',len(links),'неверных',sum(a.get(html.unescape(t))!=u for u,t in links))
print(re.findall(r'<button[^>]*>([^<]+)',s),[html.unescape(t) for _,t in links[:3]])
