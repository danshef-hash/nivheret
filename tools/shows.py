# what is already in the bank: python3 tools/shows.py
import collections,json,os,re,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
page=open(root+'/index.html',encoding='utf-8').read();L=json.load(open(root+'/episodes.json',encoding='utf-8'))
B=re.findall(r"^\['([a-z0-9-]+)','([mths])','([^']*)','([^']*)','([^']*)'",page,re.M)
A=[(i,c,t,s,g,'') for i,c,t,s,g in B]+[(e['id'],e['c'],e['t'],e['show'],e['g'],e['added']) for e in L]
name=lambda s:re.split(r',',s)[0].strip()
n=collections.Counter(name(a[3]) for a in A);last={}
for a in A:last[name(a[3])]=max(last.get(name(a[3]),''),a[5])
print('EPISODES (id | circle | title | show | guest)');[print(' | '.join(a[:5])) for a in A]
print('\nSHOWS (episodes, last added)');[print(f'{k}: {v} {last[k]}') for k,v in n.most_common()]
print('\nCIRCLES',dict(collections.Counter(a[1] for a in A)))
m=collections.Counter(x for e in L for x in e['m']);print('IDEAS of added episodes',dict(m))
# free paintings; words after the command (python3 tools/shows.py sea night) show only those that match
P=[l.rstrip('\n').split(' | ',1) for l in open(root+'/tools/paintings.txt',encoding='utf-8') if ' | ' in l and l[0]!='#']
used={e['img']:e['added'] for e in L};same=lambda n:re.sub(r'^(p\d+)[bc]$',r'\1',n);recent={same(e['img']) for e in L[-60:]}
free=[(n,d) for n,d in P if n not in used and os.path.exists(f'{root}/art/x-{n}.webp')];now=[(n,d) for n,d in free if same(n) not in recent]
ask=[w.lower() for w in sys.argv[1:]];show=[(n,d) for n,d in now if not ask or any(w in d.lower() for w in ask)]
print(f'\nFREE PAINTINGS ({len(free)} left, enough for about {len(free)//4} nights)');[print(n,'=',d) for n,d in show]
