// asks the real service about an episode link: is it alive, and what is really behind it
(()=>{
const json=async u=>{const c=new AbortController(),t=setTimeout(()=>c.abort(),15000);try{const r=await fetch(u,{signal:c.signal,credentials:'omit',referrerPolicy:'no-referrer'});return[r.status,r.ok?await r.json():null]}catch{return[0,null]}finally{clearTimeout(t)}};
const gone=c=>({state:c===404||c===410||c===400||c===401||c===403?'gone':'unsure',code:c});
async function look(u){
  let p;try{p=new URL(u)}catch{return{state:'gone',code:0}}
  const h=p.hostname.replace(/^(www|m)\./,''),enc=encodeURIComponent(u);
  if(h==='open.spotify.com'){
    if(!/^\/(intl-[a-z]+\/)?episode\//.test(p.pathname))return{state:'notepisode'};
    const[c,j]=await json('https://open.spotify.com/oembed?url='+enc);
    return j?{state:'ok',t:j.title||''}:c===404||c===400?gone(404):{state:'unsure',code:c}}
  if(h==='youtube.com'||h==='youtu.be'){
    if(h==='youtube.com'&&!/^\/(watch|shorts\/|live\/)/.test(p.pathname))return{state:'notepisode'};
    const[c,j]=await json('https://www.youtube.com/oembed?format=json&url='+enc);
    return j?{state:'ok',t:j.title||'',show:j.author_name||''}:c?gone(c):{state:'unsure',code:0}}
  if(h==='spreaker.com'){
    const id=p.pathname.match(/(\d+)\/?$/);if(!id||!/^\/episode\//.test(p.pathname))return{state:'notepisode'};
    const[c,j]=await json('https://api.spreaker.com/v2/episodes/'+id[1]),e=j?.response?.episode;
    return e?{state:'ok',t:e.title||'',show:e.show?.title||'',min:Math.round((e.duration||0)/60000)}:c===404||c===410?gone(404):{state:'unsure',code:c}}
  if(h==='podcasts.apple.com'){
    const i=p.searchParams.get('i'),s=p.pathname.match(/id(\d+)/);if(!i||!s)return{state:'notepisode'};
    const[c,j]=await json(`https://itunes.apple.com/lookup?id=${s[1]}&entity=podcastEpisode&limit=200&country=il`);
    const e=j?.results?.find(x=>String(x.trackId)===i);
    return e?{state:'ok',t:e.trackName||'',show:e.collectionName||'',min:Math.round((e.trackTimeMillis||0)/60000)}:{state:'open',code:c}}
  return{state:'open'}}
const words=s=>{try{s=decodeURIComponent(s)}catch{}return String(s).toLowerCase().replace(/[\u0591-\u05c7"'״׳`’”“]/g,'').replace(/[^\u05d0-\u05eaa-z0-9]+/g,' ').trim().split(' ').filter(Boolean)};
const near=(a,b)=>a===b||(a.length>3&&b.length>3&&(a.includes(b)||b.includes(a)));
const part=(a,b)=>{const A=words(a),B=words(b);return A.length&&B.length?A.filter(x=>B.some(y=>near(x,y))).length/A.length:0};
globalThis.Links={look,like:(a,b)=>Math.max(part(a,b),part(b,a))};
})();
