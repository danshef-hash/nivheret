# checks episodes.json before it is pushed: python3 tools/check.py ; with a file name, also the episodes prepared in that file
import json,os,re,sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
L=json.load(open(root+'/episodes.json',encoding='utf-8'));L+=[e for f in sys.argv[1:] for e in json.load(open(f,encoding='utf-8'))];page=open(root+'/index.html',encoding='utf-8').read()
IDEAS='evil repair body soul humble great pray truth mind faith self heart virtue meaning machine nature story power free meet'.split()
NEW=json.load(open(root+'/ideas.json',encoding='utf-8'));IDEAS+=[x.get('k') for x in NEW] # ideas that joined later
# a link must be the page of one episode, on a service that answers when we ask it (see links.js)
DIRECT=(r'https://open\.spotify\.com/episode/[A-Za-z0-9]{22}',r'https://www\.youtube\.com/watch\?v=[\w-]{11}',r'https://www\.spreaker\.com/episode/(?:[\w%-]+--)?\d{6,}',r'https://podcasts\.apple\.com/[a-z]{2}/podcast/(?:[^/?]+/)?id\d+\?i=\d+')
PLAYER={'open.spotify.com':'Spotify','www.youtube.com':'YouTube','www.spreaker.com':'Spreaker','podcasts.apple.com':'Apple Podcasts'}
FIRST=set('autonomous-cars bacteria-rule coffee-story encryption-secrets galvani-volta machiavelli-devil nature-nurture pidyon-shvuyim rabbi-nachman secular-religiosity'.split()) # before the field seen
OLD=set() # pages without a direct link: none
words=lambda t:re.sub(r'[^\u05d0-\u05eaa-z0-9]+',' ',re.sub(r'[\u0591-\u05c7"\'״׳`’”“]','',str(t).lower())).split()
def like(a,b):
    A,B=words(a),words(b);part=lambda x,y:sum(any(w==v or(len(w)>3<len(v) and(w in v or v in w)) for v in y) for w in x)/len(x)
    return max(part(A,B),part(B,A)) if A and B else 0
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
    if n not in OLD:
        u=str(e.get('u',''))
        if not any(re.fullmatch(d,u) for d in DIRECT):say('not the direct link of one episode (Spotify, YouTube, Apple Podcasts, Spreaker): '+u)
        elif PLAYER[u.split('/')[2]]!=e.get('p'):say('p does not match the link')
        if str(e.get('added'))>='2026-12-31' and n not in FIRST and like(e.get('t'),e.get('seen'))<.5:say('seen: put here the exact title that the service itself shows for this link; it must be the same episode as t')
    if e.get('u') in urls:say('link already in the bank')
    urls.add(e.get('u'))
    if not isinstance(e.get('min'),int):say('min must be a whole number')
    m=e.get('m');
    if not(isinstance(m,list) and len(m)==2 and m[0]!=m[1] and all(x in IDEAS for x in m)):say('m needs two different ideas')
    if not os.path.exists(f"{root}/art/x-{e.get('img')}.webp"):say('no such painting')
    if e.get('f') not in ('k','b','f','s'):say('bad f')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',str(e.get('added'))):say('bad date')
    if '*' not in str(e.get('k')):say('poster title needs a big line')
P={l.split(' | ')[0] for l in open(root+'/tools/paintings.txt',encoding='utf-8')};J=open(root+'/paintings.js',encoding='utf-8').read()
for e in L:
    if e.get('img') not in P or ('"x-'+str(e.get('img'))+'"' not in J+page):bad.append(f"{e.get('id')}: painting without a description or colours")
for l in open(root+'/tools/sources.txt',encoding='utf-8'):
    if l.strip() and l[0]!='#' and not re.fullmatch(r'[mths] \| [^|]+ \| \d+ \| [^|]+',l.rstrip('\n')):bad.append('sources.txt: '+l.strip())
T=json.load(open(root+'/debates.json',encoding='utf-8'));first=set(re.findall(r"^\{id:'([a-z]+)',k:",page,re.M));worlds=set(re.findall(r"'([^']+)':'[a-z0-9-]+'",re.search(r'const WORLD=\{(.*?)\};',page)[1])) # debates that joined later
for i,x in enumerate(T):
    say=lambda m:bad.append(f"debates.json {x.get('id')}: {m}")
    if set(x)!={'id','k','q','img','j','w','h','pics','added'}:say('needs exactly id, k, q, img, j, w, h, pics, added');continue
    if not re.fullmatch('[a-z]{3,14}',x['id']) or x['id'] in first or any(y.get('id')==x['id'] for y in T[:i]):say('id must be a new English word in small letters')
    if not 2<=len(x['w'])<=4:say('needs two to four worlds beside Judaism')
    for n,s in [('יהדות',x['j'])]+[(w.get('n'),w) for w in x['w']]:
        for k,m in (('s',26),('v',150),('l',90),('b',60)):
            if not 3<=len(str(s.get(k,'')))<=m:say(f'{n}: {k} is missing or longer than {m} letters')
        if len(str(s.get('src','')))<4:say(f'{n}: src, the book and the place in it, is missing')
        if s.get('e') and s['e'] not in ids|built:say(f"{n}: no such episode {s['e']}")
        if n!='יהדות' and n not in worlds and n not in x['pics']:say(f'{n}: a new world needs a painting in pics')
    if sum(bool(s.get('e')) for s in [x['j'],*x['w']])<2:say('at least two sides need an episode')
    if not 8<=len(x['q'])<=34 or not x['q'].endswith('?'):say('q must be one short question')
    for n in [x['img'],*x['pics'].values()]:
        if n not in P or any(e.get('img')==n for e in L) or any(y.get('img')==n for y in NEW) or sum(n in [y.get('img'),*(y.get('pics') or {}).values()] for y in T)>1:say(f'{n}: must be a painting that nothing else uses')
for x in NEW:
    say=lambda m:bad.append(f"ideas.json {x.get('k')}: {m}")
    if set(x)!={'k','t','img','e','added'}:say('needs exactly k, t, img, e, added')
    if not re.fullmatch('[a-z]{3,14}',str(x.get('k'))) or IDEAS.count(x.get('k'))>1:say('k must be a new English word in small letters')
    if not 2<=len(str(x.get('t')))<=9 or re.search('[^\u05d0-\u05ea]',str(x.get('t'))) or sum(y.get('t')==x.get('t') for y in NEW)>1:say('t must be one new Hebrew word, up to 9 letters')
    if x.get('img') not in P or any(e.get('img')==x.get('img') for e in L) or sum(y.get('img')==x.get('img') for y in NEW)>1:say('img must be a painting that nothing else uses')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d',str(x.get('added'))):say('bad date')
    miss=[i for i in x.get('e',[]) if i not in ids|built]
    if miss:say('no such episodes: '+' '.join(miss))
    if len(set(x.get('e',[])))+sum(x.get('k') in e.get('m',[]) for e in L if e.get('id') not in x.get('e',[]))<4:say('needs at least four episodes')
    if re.search(r"\['"+str(x.get('t'))+"',",page):say('this word is already one of the first twenty ideas')
print('\n'.join(bad) or f'ok: {len(L)} added, {len(built)} built in');sys.exit(bool(bad))
