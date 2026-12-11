"""Refresh official IBGE snapshot. Run in QA; review diff and update guard before publishing."""
import json,urllib.request as u,re,datetime,unicodedata
from pathlib import Path
from decimal import Decimal
R=Path(__file__).resolve().parents[1]
def fetch(url):
 with u.urlopen(u.Request(url,headers={'User-Agent':'PortalLivreSom/1.0 (+https://portal.livresom.com/)'}),timeout=30) as f:return json.load(f)
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c)).replace('/rs','').strip()
options=re.findall(r'<option value="([^"]+)">([^<]+)</option>',(R/'index.html').read_text(encoding='utf-8'))
assert len(options)==17
municipios=[]
for uf in (42,43):municipios.extend((uf,m) for m in fetch(f'https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf}/municipios'))
cities=[]
for slug,name in options:
 if slug=='todas':continue
 uf=43 if slug=='torres' else 42
 matches=[m for state,m in municipios if state==uf and norm(m['nome'])==norm(name)]
 assert len(matches)==1,(slug,name,matches)
 cities.append({'slug':slug,'nome':name,'uf':'RS' if uf==43 else 'SC','ibge':str(matches[0]['id'])})
ids=','.join(c['ibge'] for c in cities)
base='https://apisidra.ibge.gov.br/values/'
paths={'censo':f't/4714/n6/{ids}/v/93,6318,614/p/2022','estimativa':f't/6579/n6/{ids}/v/9324/p/last','historico':f't/202/n6/{ids}/v/93/p/2010'}
data={k:fetch(base+p)[1:] for k,p in paths.items()}
for k,rows in data.items():assert len(rows)==(48 if k=='censo' else 16),(k,len(rows))
years={x['D3C'] for x in data['estimativa']};assert len(years)==1
year=int(years.pop());assert year>=2026
for c in cities:
 id=c['ibge']; vals={x['D2C']:Decimal(x['V']) for x in data['censo'] if x['D1C']==id}
 e=[x for x in data['estimativa'] if x['D1C']==id]; h=[x for x in data['historico'] if x['D1C']==id]
 assert len(e)==len(h)==1 and h[0]['D4C']==h[0]['D5C']=='0'
 c.update(censo2010=int(h[0]['V']),censo2022=int(vals['93']),estimativa=int(e[0]['V']),area2022=float(vals['6318']),densidade2022=float(vals['614']))
 assert min(c['censo2010'],c['censo2022'],c['estimativa'],c['area2022'])>0
 assert abs(c['censo2022']/c['area2022']-c['densidade2022'])<0.06,c
print('IBGE',year,len(cities),[(c['nome'],c['censo2022'],c['estimativa']) for c in cities])
out={'consultado_em':datetime.datetime.now().astimezone().isoformat(timespec='seconds'),'ano_estimativa':year,'referencia_estimativa':f'{year}-07-01','fontes':{k:base+p for k,p in paths.items()},'cidades':cities}
(R/'cidades.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
