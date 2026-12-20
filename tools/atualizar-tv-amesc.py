"""TV AMESC: catálogo incremental de fontes públicas, sem chave de API."""
import argparse, datetime as dt, html, json, re, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
UTC=dt.timezone.utc
NS={'a':'http://www.w3.org/2005/Atom','yt':'http://www.youtube.com/xml/schemas/2015'}
LOCAL={'Sombrio','Balneário Gaivota'}
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def date(s):
    d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
    return d.replace(tzinfo=UTC) if d.tzinfo is None else d.astimezone(UTC)
def key(x): return x['platform'],x['id']
def link(p,i):
    if p=='youtube' and re.fullmatch(r'[A-Za-z0-9_-]{11}',i): return 'https://www.youtube.com/watch?v='+i
    if p=='instagram' and re.fullmatch(r'[A-Za-z0-9_-]{5,32}',i): return 'https://www.instagram.com/reel/'+i+'/'
    if p=='facebook' and re.fullmatch(r'\d{5,25}',i): return 'https://www.facebook.com/reel/'+i+'/'
    raise ValueError('identificador inválido')
def thumbnail(x):
    # Capa sempre (ordem Maikon 14/12/2026): YouTube usa a thumbnail real do vídeo;
    # Instagram exige capa foto-realista do assunto já hospedada no portal.
    if x['platform']=='youtube': return '/images/capa-video-yt-'+x['id']+'.jpg'
    t=x.get('thumbnail')
    if isinstance(t,str) and re.fullmatch(r'/images/[A-Za-z0-9._-]+',t): return t
    raise ValueError('vídeo sem capa: '+x['platform']+'/'+x['id'])
def validate(x,now):
    for k in ('platform','id','title','city','source','published'):
        if not isinstance(x.get(k),str) or not x[k].strip(): raise ValueError('campo inválido '+k)
    link(*key(x))
    if date(x['published'])>now: raise ValueError('data futura')
    if not isinstance(x.get('embed'),bool) or (x['platform'] in ('instagram','facebook') and x['embed']): raise ValueError('embed inválido')
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'PortalLivreSom-TV/1.0'})
    with urllib.request.urlopen(req,timeout=8) as r:
        if urllib.parse.urlsplit(r.geturl()).hostname not in {'www.youtube.com','youtube.com','i.ytimg.com'}: raise ValueError('origem inesperada')
        data=r.read(4*1024*1024+1)
        if len(data)>4*1024*1024: raise ValueError('resposta excessiva')
        return data
def channel(s,fetch):
    if s['kind']=='youtube-channel': cid=s['channel']
    elif s['kind']=='youtube-handle':
        h=s['handle']
        if not re.fullmatch(r'[A-Za-z0-9_.-]{1,50}',h): raise ValueError('handle inválido')
        p=fetch('https://www.youtube.com/@'+h).decode(errors='replace')
        match=re.search(r'"channelMetadataRenderer"\s*:\s*\{.{0,20000}?"externalId"\s*:\s*"(UC[A-Za-z0-9_-]{22})"',p,re.S)
        if not match: raise ValueError('canal não confirmado')
        cid=match.group(1)
    else: raise ValueError('fonte não autorizada')
    if not re.fullmatch(r'UC[A-Za-z0-9_-]{22}',cid): raise ValueError('canal inválido')
    return cid
def feed(raw,s,cid,now):
    root=ET.fromstring(raw)
    if root.tag!='{'+NS['a']+'}feed' or root.findtext('yt:channelId',namespaces=NS) not in (cid,cid[2:]): raise ValueError('feed de outro canal')
    items=[]
    for e in root.findall('a:entry',NS):
        vid=e.findtext('yt:videoId',namespaces=NS);owner=e.findtext('yt:channelId',namespaces=NS)
        pub=e.findtext('a:published',namespaces=NS);title=e.findtext('a:title',namespaces=NS)
        if owner!=cid or not vid or not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid) or not pub or not title: continue
        try: d=date(pub)
        except ValueError: continue
        if not now-dt.timedelta(days=30)<=d<=now or re.fullmatch(r'\s*(teste|test|transmissão de teste)\s*',title,re.I): continue
        items.append(dict(platform='youtube',id=vid,title=title,source=s['name'],city=s['city'],published=pub,url=link('youtube',vid),origin='official-feed',source_type=s.get('source_type','institutional'),embed=False,source_evidence=s['evidence'],channel_id=cid,thumbnail='/images/capa-video-yt-'+vid+'.jpg'))
    return items
def embed(i,fetch):
    try:
        data=json.loads(fetch('https://www.youtube.com/oembed?'+urllib.parse.urlencode({'url':link('youtube',i),'format':'json'})))
        markup=html.unescape(data.get('html',''))
        if data.get('type')=='video' and re.search(r'https://(?:www\.)?youtube(?:-nocookie)?\.com/embed/'+re.escape(i)+r'(?=[?"\s/]|$)',markup): return True,True
    except urllib.error.HTTPError as e:
        if e.code in (404,410): return False,False
        if e.code==401: return False,None
    except (OSError,ValueError,TypeError): pass
    return None,None
def collect(old,sources,editorial,now,fetch=get):
    items={};errors=[];ok=[];new=0;checked={}
    for x in old['items']:
        validate(x,now);items.setdefault(key(x),dict(x))
    def check(i):
        if i not in checked: checked[i]=embed(i,fetch)
        return checked[i]
    for x in editorial['items']:
        validate(x,now)
        if x.get('reviewed') is not True or not x.get('source_evidence','').startswith('https://'): raise ValueError('entrada sem revisão editorial')
        k=key(x)
        if k in items: continue
        item=dict(x,origin='editorial',url=link(*k),embed=False)
        if item['platform']=='youtube':
            em,av=check(item['id']);item['embed']=em is True
            if av is not None:item['available']=av
        items[k]=item;new+=1
    for s in sorted(sources['sources'],key=lambda x:x['city'] not in LOCAL):
        try:
            cid=channel(s,fetch)
            candidates=feed(fetch('https://www.youtube.com/feeds/videos.xml?channel_id='+cid),s,cid,now)
            ok.append(s['name'])
            for x in sorted(candidates,key=lambda x:date(x['published']),reverse=True)[:5]:
                k=key(x)
                if k in items: continue
                em,av=check(x['id'])
                if em is True and av is True:items[k]=dict(x,embed=True,available=True);new+=1
        except (OSError,ValueError,TypeError,KeyError,ET.ParseError) as e:
            errors.append({'source':s['name'],'error':type(e).__name__+': '+str(e)[:120]})
    for x in sorted(items.values(),key=lambda x:date(x['published']),reverse=True)[:8]:
        if x['platform']!='youtube':continue
        em,av=check(x['id'])
        if em is not None:x['embed']=em
        if av is not None:x['available']=av
    for x in items.values():
        x['thumbnail']=thumbnail(x)
        if x['platform']=='youtube' and fetch is get:
            destino=ROOT/x['thumbnail'].lstrip('/')
            if not destino.is_file():
                data=get('https://i.ytimg.com/vi/'+x['id']+'/hqdefault.jpg')
                if data[:2]!=b'\xff\xd8' or len(data)<3000: raise ValueError('capa inválida '+x['id'])
                destino.write_bytes(data)
    result=sorted(items.values(),key=lambda x:(date(x['published']),x['city'] in LOCAL,x['id']),reverse=True)
    return dict(version=1,items=result,checked_at=now.isoformat(),source_errors=errors,sources_checked=ok,new_count=new)
def main():
    p=argparse.ArgumentParser();p.add_argument('--dry-run',action='store_true');args=p.parse_args()
    now=dt.datetime.now(UTC);path=ROOT/'tv-amesc.json';old=read(path)
    data=collect(old,read(ROOT/'tools/tv-amesc-sources.json'),read(ROOT/'tools/tv-amesc-editorial.json'),now)
    assert {key(x) for x in old['items']}<={key(x) for x in data['items']}
    assert len(data['items'])==len({key(x) for x in data['items']})
    print(json.dumps(dict(total=len(data['items']),new=data['new_count'],sources_checked=data['sources_checked'],source_errors=data['source_errors']),ensure_ascii=False))
    if args.dry_run:return
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');temp.replace(path)
    with (ROOT/'LOG-MESTRE-PORTAL.md').open('a',encoding='utf-8') as f:
        f.write('\n- '+now.astimezone(ZoneInfo('America/Sao_Paulo')).strftime('%d/%m/%Y %H:%M:%S BRT')+' — TV AMESC automático: '+str(data['new_count'])+' novos vídeos; '+str(len(data['items']))+' preservados; '+str(len(data['sources_checked']))+' fontes consultadas; '+str(len(data['source_errors']))+' falhas. Catálogo atualizado, matérias intactas. Detalhes em tv-amesc.json. Sem gastos.\n')
if __name__=='__main__':main()
