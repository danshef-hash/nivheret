# The paintings for new posters, and the large update twice a year. How to work with it: tools/stock/HOWTO.md
# python3 tools/stock/stock.py fetch 130 | second | cut | add | packs FOLDER | release | status
import colorsys,concurrent.futures as cf,datetime,glob,hashlib,html,io,json,os,re,shutil,sys,time,urllib.error,urllib.request as ur
import numpy as np
from PIL import Image,ImageDraw,ImageEnhance,ImageFont
Image.MAX_IMAGE_PIXELS=None
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE))
WORK=os.environ.get('STOCK_WORK') or os.path.join(os.path.dirname(ROOT),'stock-work') # outside the repository: the full paintings are not kept
SRC='https://raw.githubusercontent.com/standardebooks/'
R=lambda p:open(p,encoding='utf-8').read()
def W(p,s):open(p,'w',encoding='utf-8').write(s)
at=lambda *a:os.path.join(ROOT,*a);wk=lambda *a:os.path.join(WORK,*a)
painters=json.loads(R(HERE+'/painters.json')) # {"names":{"Claude Monet":"קלוד מונה"},"skip":[...]}
def last():return max(int(m) for m in re.findall(r'"x-p(\d+)',R(at('paintings.js'))))
def waiting():
    o=[]
    for l in R(HERE+'/waiting.txt').splitlines():
        if ':' in l:a,t=l.split(':',1);o+=[a.strip()+'_'+x for x in t.split()]
    return o
def get(u,t=90):
    for k in range(4):
        try:return ur.urlopen(u,timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code==404:return None
        except Exception:pass
        time.sleep(3)
    raise IOError(u)
def cover(s):
    try:
        c=get(SRC+s+'/master/src/epub/text/colophon.xhtml',40);j=c and get(SRC+s+'/master/images/cover.source.jpg')
        if not j:return s,None
        i=Image.open(io.BytesIO(j));i.draft('RGB',(2200,2200));i=i.convert('RGB');i.thumbnail((2200,2200));i.save(wk('src',s+'.jpg'),quality=88)
    except Exception as e:return s,'later'
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',c.decode('utf-8','replace'))))
    m=re.search(r'cover page is adapted from (.{3,300}?)(?:\. The cover|\. The volume|\. Th)',t) or re.search(r'cover page is adapted from (.{3,220})',t);x=m[1].strip() if m else ''
    y=re.search(r'(?:completed|painted|created|made|in|around|circa|between)[^.]{0,20}?\b(1[3-9]\d\d)\b',x.split(' , ')[-1]) or re.search(r'completed[^.]*?(1[3-9]\d\d)',x);by=re.search(r'.* by (.+?)$',x)
    a=re.split(r' ?\. ?[Tt]he cover| ?, a ',by[1])[0].strip(' .,') if by else ''
    return s,dict(s=s,t=re.split(r' ?, an? | completed ',x)[0].strip(),y=int(y[1]) if y else 0,a=a,w=i.width,h=i.height)
def sheet(items,name,size=(150,214),per=11):
    F=ImageFont.load_default(24);w,h=size
    c=Image.new('RGB',(per*w,(len(items)+per-1)//per*h),'#000');d=ImageDraw.Draw(c)
    for j,(n,i) in enumerate(items):
        i=i.convert('RGB');i.thumbnail((w-4,h-4));x,y=j%per*w,j//per*h;c.paste(i,(x,y));d.rectangle((x,y,x+13*len(n)+6,y+25),fill='#000');d.text((x+2,y),n,font=F,fill='#ff0')
    c.save(wk(name),quality=84);print('look at',wk(name))
def fetch(n):
    shutil.rmtree(WORK,ignore_errors=True);os.makedirs(wk('src'));S=waiting()[:n]
    with cf.ThreadPoolExecutor(12) as x:G=dict(x.map(cover,S))
    later=[s for s in S if G[s]=='later'];k=last();L={}
    old=set(R(HERE+'/made.txt').splitlines());done={tuple(l.split(' | ')[2:4]) for l in old if l.count(' | ')>=4}
    for s in S:
        v=G[s]
        if v in (None,'later') or not v['a'] or min(v['w'],v['h'])<620 or any(v['a'].startswith(o) for o in painters['skip']) or (v['t'],v['a']) in done:continue
        k+=1;L[str(k)]=v
    W(wk('list.json'),json.dumps(L,ensure_ascii=False,indent=0));W(wk('taken.txt'),'\n'.join(s for s in S if s not in later));open(wk('pick.txt'),'a').close()
    print(len(S),'covers;',len(L),'paintings to choose from;',len(later),'did not load and stay in the list')
    for k,v in L.items():print(k,v['t'][:60],'|',v['a'],v['y'] or 'year unknown','' if v['a'] in painters['names'] else '| PAINTER NOT KNOWN YET',"| 2 paintings with this name" if sum(q['t']==v['t'] for q in L.values())>1 else '')
    I=list(L.items())
    for a in range(0,len(I),66):sheet([(k,Image.open(wk('src',v['s']+'.jpg'))) for k,v in I[a:a+66]],f'sheet{a//66}.jpg')
def picks():
    L=json.loads(R(wk('list.json')));P=[]
    for l in R(wk('pick.txt')).splitlines():
        m=re.match(r'(\d+)([bcd]?) ([\d.]+)(?:,([\d.]+))?(?:,([\d.]+))? (.+)$',l.strip())
        if not m or m[1] not in L:
            if l.strip():print('line not understood:',l)
            continue
        P.append((m[1],m[2],float(m[3])/10,float(m[4] or 5)/10,float(m[5] or 1),m[6]))
    return L,P
def trim(im): # a photographed frame or a white margin at the edge
    s=im.convert('L');W_,H=s.size;px=s.resize((200,200)).load();b=[0,0,0,0]
    def flat(v):return max(v)-min(v)<16 and (v[0]>236 or v[0]<6)
    for k in range(30):
        if flat([px[x,k] for x in range(200)]):b[1]=k+1
        if flat([px[x,199-k] for x in range(200)]):b[3]=k+1
        if flat([px[k,y] for y in range(200)]):b[0]=k+1
        if flat([px[199-k,y] for y in range(200)]):b[2]=k+1
    return im.crop((W_*b[0]//200,H*b[1]//200,W_-W_*b[2]//200,H-H*b[3]//200)) if any(b) else im
def pixels(i):return [tuple(int(c) for c in v) for v in np.asarray(i.convert('RGB')).reshape(-1,3)]
def make(p):
    (i,b,fx,fy,z,_),src=p;im=trim(Image.open(src).convert('RGB'));w0,h0=im.size;e=.012;im=im.crop((round(w0*e),round(h0*e),round(w0*(1-e)),round(h0*(1-e))));w0,h0=im.size
    a=min(max(w0/h0,2/3),.86);w=min(w0,h0*a)/z;h=w/a;x=min(max(fx*w0-w/2,0),w0-w);y=min(max(fy*h0-h/2,0),h0-h)
    q=im.crop((round(x),round(y),round(x+w),round(y+h)));t=min(840,max(640,round(w)));q=q.resize((t,round(t/a)),Image.LANCZOS)
    q=ImageEnhance.Color(ImageEnhance.Contrast(q).enhance(1.07)).enhance(1.05)
    s=q.resize((24,30));px=pixels(s.crop((0,20,24,30)));r,g,bb=[sum(v[k] for v in px)/len(px)/255 for k in range(3)];hh,l,sa=colorsys.rgb_to_hls(r,g,bb);dark=colorsys.hls_to_rgb(hh,.055,min(.55,sa*1.1))
    c=Image.new('RGB',(t,round(t*1.5)),tuple(round(v*255) for v in dark))
    if q.height<c.height-2:
        f=round(q.height*.3);m=Image.new('L',(1,q.height),255)
        for k in range(f):u=(k+1)/f;m.putpixel((0,q.height-f+k),round(255*(1-u*u*(3-2*u))))
        c.paste(q,(0,0),m.resize(q.size))
    else:c.paste(q,(0,0))
    n=f'p{i}{b}';c.save(wk('art',f'x-{n}.webp'),quality=70,method=6)
    v=sorted([colorsys.rgb_to_hls(*[v/255 for v in x]) for x in pixels(s)],key=lambda v:v[1]*(.35+v[2]))[-60:];gh=v[30];light=colorsys.hls_to_rgb(gh[0],.9,min(.85,gh[2]*.95))
    H2=lambda c:'%02x%02x%02x'%tuple(round(v*255) for v in c)
    return n,H2(dark),H2(light),round(w)
def cut():
    L,P=picks();shutil.rmtree(wk('art'),ignore_errors=True);os.makedirs(wk('art'))
    with cf.ProcessPoolExecutor(max(2,os.cpu_count() or 2)) as x:Z=list(x.map(make,[(p,wk('src',L[p[0]]['s']+'.jpg')) for p in P]))
    W(wk('tone.json'),json.dumps({n:[d,l] for n,d,l,_ in Z}));print(len(Z),'posters; from a small part of the painting, look closely:',[n for n,_,_,w in Z if w<520])
    for a in range(0,len(Z),60):sheet([(z[0][1:],Image.open(wk('art',f'x-{z[0]}.webp'))) for z in Z[a:a+60]],f'crop{a//60}.jpg',(140,210),12)
def second(): # another picture inside a large painting: the busiest window that hardly touches the first one
    L,P=picks();out=[];have={(p[0],p[1]) for p in P}
    for i,b,fx,fy,z,desc in P:
        if b or 'only for' in desc or (i,'c') in have:continue
        im=trim(Image.open(wk('src',L[i]['s']+'.jpg')).convert('RGB'));w0,h0=im.size;a=min(max(w0/h0,2/3),.86);w=min(w0,h0*a)/z;h=w/a;x=min(max(fx*w0-w/2,0),w0-w);y=min(max(fy*h0-h/2,0),h0-h);one=(x,y,x+w,y+h)
        k=160/max(w0,h0);s=im.resize((max(1,round(w0*k)),max(1,round(h0*k))));g=np.asarray(s.convert('L'),float);c=np.asarray(s.convert('HSV'),float)[...,1]
        gy,gx=np.gradient(g);e=np.hypot(gx,gy);e=e/(e.max()+1e-6)+.25*(c/255)*(g/255)+.15*(g/255);best=None
        for zz in (1.45,1.8,2.2):
            ww=min(w0,h0*.8)/zz;hh=ww/.8
            if ww<560:continue
            for u in range(9):
                for t in range(7):
                    xx=(w0-ww)*(.04+.92*u/8);yy=(h0-hh)*(.05+.75*t/6);ov=max(0,min(one[2],xx+ww)-max(one[0],xx))*max(0,min(one[3],yy+hh)-max(one[1],yy))/(ww*hh)
                    if ov>.45 and ww*hh/(w*h)>.38:continue
                    q=e[int(yy*k):int((yy+hh*.72)*k)+1,int(xx*k):int((xx+ww)*k)+1]
                    if not q.size:continue
                    v=q.mean()*(1.25-ov*.6)*(1.06 if zz<1.6 else 1)
                    if best is None or v>best[0]:best=(v,xx,yy,ww,hh)
        if best:_,xx,yy,ww,hh=best;out.append((i,f'{i}c {(xx+ww/2)/w0*10:.3f},{(yy+hh/2)/h0*10:.3f},{min(w0,h0*a)/ww:.3f}',im.crop((round(xx),round(yy),round(xx+ww),round(yy+hh))).resize((136,170))))
    W(wk('second.txt'),'\n'.join(o[1] for o in out)+'\n');print(len(out),'more pictures; copy the good lines of',wk('second.txt'),'to pick.txt and add a description')
    for a in range(0,len(out),72):sheet([(o[0],o[2]) for o in out[a:a+72]],f'second{a//72}.jpg',(140,176),12)
def shell():
    h=hashlib.sha256(b''.join(open(at(f),'rb').read() for f in ('index.html','links.js','paintings.js'))).hexdigest()[:8]
    W(at('sw.js'),re.sub(r"const SHELL='shell-[0-9a-f]*'",f"const SHELL='shell-{h}'",R(at('sw.js'))))
def add(): # everything in pick.txt joins the stock
    L,P=picks();T=json.loads(R(wk('tone.json')));no=sorted({L[p[0]]['a'] for p in P}-set(painters['names']))
    if no:sys.exit('first write these painters in Hebrew in tools/stock/painters.json, or put in "skip" those who died after 1955 or whose year of death is not known:\n'+'\n'.join(no))
    miss=[p for p in P if f'p{p[0]}{p[1]}' not in T]
    if miss:sys.exit('run cut again: '+str(miss[:5]))
    js=R(at('paintings.js')).rstrip();assert js.endswith('};');row=[];txt=[];made=[]
    for i,b,x,y,z,d in sorted(P,key=lambda p:(int(p[0]),p[1])):
        n=f'p{i}{b}';v=L[i]
        if f'"x-{n}"' in js:continue
        who=painters['names'][v['a']]+(f", {v['y']}" if v['y'] else '');row.append(f'"x-{n}":["{T[n][0]}","{T[n][1]}","{who}"]');txt.append(f'{n} | {d}');made.append(f"{n} | {v['s']} | {v['t']} | {v['a']} | {x*10:.3f},{y*10:.3f},{z:.3f}");shutil.copy(wk('art',f'x-{n}.webp'),at('art'))
    W(at('paintings.js'),js[:-2]+',\n'+',\n'.join(row)+'};\n');W(at('tools','paintings.txt'),R(at('tools','paintings.txt')).rstrip()+'\n'+'\n'.join(txt)+'\n');W(HERE+'/made.txt',R(HERE+'/made.txt').rstrip()+'\n'+'\n'.join(made)+'\n')
    took=set(R(wk('taken.txt')).split());W(HERE+'/books.txt','\n'.join(sorted(set(R(HERE+'/books.txt').split())|took))+'\n')
    A={}
    for s in waiting():
        if s not in took:a,t=s.split('_',1);A.setdefault(a,[]).append(t)
    W(HERE+'/waiting.txt',''.join(f"{a}: {' '.join(t)}\n" for a,t in A.items()));shell();print(len(row),'posters joined the stock;',len(took),'covers done;',len(waiting()),'left')
def packs(folder): # the same posters for the version inside Claude: six in a file, in the order of paintings.js
    import base64
    K=re.findall(r'"(x-p\w+)":',R(at('paintings.js')));os.makedirs(folder,exist_ok=True);first=int(sys.argv[3]) if len(sys.argv)>3 else 0;o=[]
    for a in range(first*6,len(K),6):
        d={}
        for n in K[a:a+6]:
            b=io.BytesIO();Image.open(at('art',n+'.webp')).convert('RGB').resize((600,900),Image.LANCZOS).save(b,'webp',quality=62,method=6);d[n]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
        W(os.path.join(folder,f'{a//6}.json'),json.dumps(d));o.append(a//6)
    print(len(K),'posters; files',o[0] if o else '-','to',o[-1] if o else '-','in',folder)
def release(): # the prepared episodes join the bank
    f=HERE+'/batch.json';B=json.loads(R(f));E=json.loads(R(at('episodes.json')));ids={e['id'] for e in E};urls={e['u'] for e in E}
    day=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=3)).strftime('%Y-%m-%d');N=[{**e,'added':day} for e in B if e['id'] not in ids and e['u'] not in urls]
    W(at('episodes.json'),'[\n'+',\n'.join(json.dumps(e,ensure_ascii=False) for e in E+N)+'\n]\n');W(f,'[]\n');W(HERE+'/released.txt',R(HERE+'/released.txt').rstrip()+f'\n{day} | {len(N)} episodes\n');print(len(N),'episodes joined;',len(B)-len(N),'were already there')
def status():
    B=json.loads(R(HERE+'/batch.json'));used={e['img'] for e in json.loads(R(at('episodes.json')))+B+json.loads(R(at('ideas.json')))}|{n for x in json.loads(R(at('debates.json'))) for n in [x['img'],*x['pics'].values()]};P=[l.split(' | ')[0] for l in R(at('tools','paintings.txt')).splitlines() if ' | ' in l and l[0]!='#'];free=sum(p not in used for p in P)
    print(f'covers waiting: {len(waiting())}\nfree posters: {free}, enough for {free//4} nights\nepisodes prepared: {len(B)}\nlast large updates: {R(HERE+"/released.txt").strip().splitlines()[-2:]}')
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'status'
    if c=='fetch':fetch(int(sys.argv[2]) if len(sys.argv)>2 else 130)
    elif c=='packs':packs(sys.argv[2])
    else:{'second':second,'cut':cut,'add':add,'release':release,'status':status}[c]()
