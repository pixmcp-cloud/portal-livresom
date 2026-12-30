import base64,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom";API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="arroio-silva-reveillon-jonas-thiago"
def req(m,u,data=None):
 r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
 if data:r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.build_opener().open(r,timeout=300) as x:return x.status,read_json_response(x)
 except urllib.error.HTTPError as e:
  try:return e.code,read_json_response(e)
  except Exception:return e.code,{}
def fetch(f,ref):
 st,c=req("GET",f"{API}/contents/{f}?ref={ref}");assert st==200,(f,st)
 if c.get("content"):return base64.b64decode(c["content"])
 st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200
 return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main");head=ref["object"]["sha"];print("main",head)
assert head.startswith("e0e19ef4e0e1"),"main avancou: reconciliar"
remote=json.loads(fetch("noticias.json",head));staged=json.loads((BASE/"noticias.json").read_text())
assert len(remote)==len(staged)==643 and staged[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode()
marker="## 2026-12-30 10:43 (Brasília) — Réveillon Balneário Arroio do Silva: Jonas & Thiago, fogos em 4 pontos, Matusa e lei sem estampido (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo 643, Alpha fixada em 1º, noticias.json e Log idênticos por MD5, sem restaurar local velho, sem force push). Texto e foto enviados pelo Maikon às 10:43 de 30/12; duplicidade conferida: matéria dedicada do Réveillon já existia (10/12), ATUALIZADA na mesma URL noticias/{SLUG}.html, sem duplicar.
- Bloco datado 30/12 10:43 no topo: quinta (31/12) gratuito na área central, Jonas & Thiago 21h30, pirotécnico 23h59, Banda Matusa 00h20, fogos com efeitos coloridos e limite de ruído de até 100 decibéis em quatro pontos (Centro, Plataforma, Jardim Atlântico e Praia da Caçamba), patrocínio Rede Furnas, De Bem Tintas, Unesc, Sicredi e Salvetti Atacadista, Lei Municipal nº 1.214 de 28/04/2026 proibindo fogos com estampido. Cards premium separados e programação: 30/12 Jeito Louco 22h; 01/01 Música na Praça 20h e Três & Um 22h30; 02/01 ginástica 9h, Música 20h e Elton & Everton 22h30; 03/01 Beach Summer carros antigos 9h e Música 18h.
- Capa nova foto real dos fogos/multidão inteira com blur timbrada (-limpo, conferida visualmente) + OG 1200x630, crédito Prefeitura de Balneário Arroio do Silva/divulgação. Áudio novo só do fato novo -v2.mp3 (sino 3s + 1.15x, 61,2s, mean -21,5/max -2,5 dB), player compacto meta portal:audio exatamente 1, travas zeradas, Fonte ARROIOREVEILLON2026-01 no bloco final.
- feed.xml regenerado (50), home-audio, fontes-links, sitemap-news e lista municipal do Arroio pelo gerador oficial atualizados, catálogo 643 com Alpha em 1º. Validações saída zero: portal_identity PASS (1.945 páginas), editorial_municipal PASS (643, 0 regressões), verify_portal PASS, fonte_curta validar (594 links, 0 erros). Sem mudança layout/identidade/feed, nada na Alpha, Instagram SOMENTE @portallivresom (carrossel 3 cards + story em instagram/arroio-reveillon-20261230/, marcando @prefeiturabalnearioarroiodosilva), sem gastos. Conferência ao vivo e Instagram a seguir.
"""
merged=(remote_log.rstrip("\n")+"\n\n"+entry).encode()
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap-news.xml",f"noticias/{SLUG}.html","cidades/arroio-do-silva.html",
"arroio-reveillon-20261230.py",
"images/balneario-arroio-silva-reveillon-fogos-multidao-20261230-limpo.webp",
"images/balneario-arroio-silva-reveillon-fogos-multidao-20261230-og-limpo.jpg",
f"audios/{SLUG}-v2.mp3",
"instagram/arroio-reveillon-20261230/gerar-cards.py","instagram/arroio-reveillon-20261230/legenda.txt",
"instagram/arroio-reveillon-20261230/card-01-capa-limpo.jpg","instagram/arroio-reveillon-20261230/card-02-limpo.jpg",
"instagram/arroio-reveillon-20261230/card-03-limpo.jpg","instagram/arroio-reveillon-20261230/story-limpo.jpg"]:
 files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged
files["push-arroio-reveillon-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}");tree=[]
for path,data in files.items():
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st);tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]});print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":ci["tree"]["sha"],"tree":tree});assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"10:43 30/12/2026: Reveillon Arroio do Silva Jonas Thiago fogos 4 pontos Matusa lei sem estampido mesma URL","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st;print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd);print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged);print("local sincronizado")
