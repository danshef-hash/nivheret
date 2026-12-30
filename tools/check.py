# checks episodes.json before it is pushed: python3 tools/check.py
import json,os,re,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
L=json.load(open(root+'/episodes.json',encoding='utf-8'));page=open(root+'/index.html',encoding='utf-8').read()
IDEAS='evil repair body soul humble great pray truth mind faith self heart virtue meaning machine nature story power free meet'.split()
built=set(re.findall(r"^\['([a-z0-9-]+)','[mths]'",page,re.M));urls=set(re.findall(r"'(https://[^']+)'",page));ids=set()
for e in L:
    n=e.get('id','?');say=lambda m:bad.append(f'{n}: {m}')
    if not re.fullmatch(r'[a-z0-9-]{2,40}',str(n)):say('bad id')
    if n in ids or n in built:say('id already used')
    ids.add(n)
    for k in ('c','t','show','g','min','p','u','x','why','life','m','img','k','f','w','note','added'):
        if k not in e:say('missing '+k)
    if e.get('c') not in ('m','t','h','s'):say('bad c')
    if not str(e.get('u','')).startswith('https://'):say('link must be https')
    if e.get('u') in urls:say('link already in the bank')
    urls.add(e.get('u'))
    if not isinstance(e.get('min'),int):say('min must be a whole number')
    m=e.get('m');
    if not(isinstance(m,list) and len(m)==2 and m[0]!=m[1] and all(x in IDEAS for x in m)):say('m needs two different ideas')
    if not os.path.exists(f"{root}/art/x-{e.get('img')}.webp"):say('no such painting')
    if e.get('f') not in ('k','b','f','s'):say('bad f')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',str(e.get('added'))):say('bad date')
    if '*' not in str(e.get('k')):say('poster title needs a big line')
print('\n'.join(bad) or f'ok: {len(L)} added, {len(built)} built in');sys.exit(bool(bad))
