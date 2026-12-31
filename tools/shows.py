# what is already in the bank: python3 tools/shows.py
import collections,datetime,json,os,re,sys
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
# ideas: the first twenty and those that joined later, with the number of episodes in the whole bank
K=dict(re.findall(r"(\w+):\['([^']+)','",re.search(r'const IDEA=\{(.*)',page)[1]));NEW=json.load(open(root+'/ideas.json',encoding='utf-8'))
M={i:v.split() for i,v in re.findall(r"^(?:const LIFE=\{)?'?([a-z0-9-]+)'?:\['.*','(\w+ \w+)'\]",page,re.M)};M.update({e['id']:e['m'] for e in L})
own={k:{i for i,v in M.items() if k in v} for k in K};own.update({x['k']:set(x['e'])|{i for i,v in M.items() if x['k'] in v} for x in NEW})
print('\nIDEAS (key word: episodes)',', '.join(f"{k} {t}: {len(own[k])}" for k,t in [*K.items(),*((x['k'],x['t']) for x in NEW)]))
print(f"{len(K)+len(NEW)} ideas; the last one joined on {max((x['added'] for x in NEW),default='-')}")
TALK=json.load(open(root+'/debates.json',encoding='utf-8'))
print('\nDEBATES',' '.join(re.findall(r"^\{id:'[a-z]+',k:'[^']+',q:'([^']+)'",page,re.M)),'| joined later:',' '.join(f"{x['q']} ({x['added']})" for x in TALK) or '-')
# where to look tonight: the list of podcasts turns a little every night, those with few episodes in the bank come first
S=[l.rstrip('\n').split(' | ',3) for l in open(root+'/tools/sources.txt',encoding='utf-8') if ' | ' in l and l[0]!='#']
words=lambda s:' '.join(re.sub(r'[^\u05d0-\u05eaa-zA-Z0-9]+',' ',re.sub(r'["\'״׳]','',s)).split())
have=lambda s:sum(v for k,v in n.items() if words(s) in words(k) or words(k) in words(s))
day=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).toordinal()
print(f'\nPODCASTS TO SEARCH TONIGHT, of {len(S)} (circle | name | apple id | what | episodes in the bank)')
for c,k in (('m',7),('h',4),('t',3),('s',5)):
    T=[s for s in S if s[0]==c];A=[s for s in T if not have(s[1])];B=[s for s in T if have(s[1])]
    for G,m in ((A,k-1),(B,1)):
        for j in range(min(m,len(G))):s=G[(day*m+j)%len(G)];print(' | '.join(s),'|',have(s[1]))
# his taste, as far as it is known
print('\nHIS TASTE. In the database collection marks: opened = time he pressed play, saved = keeps it for later, heard = time he finished it, feel = 2 changed something for him, 1 good, -1 not for him, at = the minute where he stopped. From his own summaries:')
print(''.join(l for l in open(root+'/tools/taste.txt',encoding='utf-8') if l[0]!='#').strip() or '(nothing yet)')
# free paintings; words after the command (python3 tools/shows.py sea night) show only those that match
P=[l.rstrip('\n').split(' | ',1) for l in open(root+'/tools/paintings.txt',encoding='utf-8') if ' | ' in l and l[0]!='#']
used={e['img']:e['added'] for e in L};used.update({x['img']:x['added'] for x in NEW});used.update({n:x['added'] for x in TALK for n in [x['img'],*x['pics'].values()]});same=lambda n:re.sub(r'^(p\d+)[bcd]$',r'\1',n);recent={same(e['img']) for e in L[-60:]}
free=[(n,d) for n,d in P if n not in used and os.path.exists(f'{root}/art/x-{n}.webp')];now=[(n,d) for n,d in free if same(n) not in recent]
ask=[w.lower() for w in sys.argv[1:]];show=[(n,d) for n,d in now if not ask or any(w in d.lower() for w in ask)]
print(f'\nFREE PAINTINGS ({len(free)} left, enough for about {len(free)//4} nights)');[print(n,'=',d) for n,d in show]
