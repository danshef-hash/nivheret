# what is already in the bank: python3 tools/shows.py
import collections,json,os,re
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
page=open(root+'/index.html',encoding='utf-8').read();L=json.load(open(root+'/episodes.json',encoding='utf-8'))
B=re.findall(r"^\['([a-z0-9-]+)','([mths])','([^']*)','([^']*)','([^']*)'",page,re.M)
A=[(i,c,t,s,g,'') for i,c,t,s,g in B]+[(e['id'],e['c'],e['t'],e['show'],e['g'],e['added']) for e in L]
name=lambda s:re.split(r',| עם ',s)[0].strip()
n=collections.Counter(name(a[3]) for a in A);last={}
for a in A:last[name(a[3])]=max(last.get(name(a[3]),''),a[5])
print('EPISODES (id | circle | title | show | guest)');[print(' | '.join(a[:5])) for a in A]
print('\nSHOWS (episodes, last added)');[print(f'{k}: {v} {last[k]}') for k,v in n.most_common()]
print('\nCIRCLES',dict(collections.Counter(a[1] for a in A)))
m=collections.Counter(x for e in L for x in e['m']);print('IDEAS of added episodes',dict(m))
used={e['img'] for e in L};free=sorted(f[2:-5] for f in os.listdir(root+'/art') if f.startswith('x-') and f[2:-5] not in used)
print(f'\nFREE PAINTINGS ({len(free)}):',' '.join(free))
