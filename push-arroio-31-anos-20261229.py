import base64,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom";STAGE=Path("/tmp/arroio31-staging")
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central"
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
assert head==(STAGE/"HEAD.txt").read_text().strip(),"main moveu; regerar"
remote=json.loads(fetch("noticias.json",head));staged=json.loads((BASE/"noticias.json").read_text())
print("remote",len(remote),"staged",len(staged))
assert len(remote)==len(staged)==638 and staged[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode()
marker="## 2026-12-30 00:08 (Brasília) — Arroio do Silva 31 anos: solenidade, parabéns e IRA! (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo 638, Alpha fixada em 1º, sem restaurar local velho, sem force push). Release da Prefeitura enviado pelo Maikon às 00:08 de 30/12 com 4 fotos; duplicidade conferida: matéria do aniversário já existia (anúncio 23/12, atualizada 29/12 21h), então ATUALIZADA na mesma URL noticias/{SLUG}.html, sem matéria nova duplicada.
- Desfecho no topo: terça 29/12 solenidade oficial, parabéns e show nacional IRA! 21h30 lotando a Praça Central; Ruan Machado 19h30, solenidade 20h30; fala do prefeito Jorge Luiz Freitas; vocação turística. Cards premium noite (19h30/20h30/21h30) e programação separada por dia: 30/12 Jeito Louco 22h; 31/12 Jonas & Thiago 21h30, pirotécnico 23h59, Matusa 00h20; 01/01 Música na Praça 20h, Três & Um 22h30; 02/01 ginástica 9h, Música 20h, Elton & Everton 22h30; 03/01 Beach Summer carros antigos 9h, Música 18h.
- Capa nova foto real IRA!/multidão inteira com blur timbrada (-limpo) + OG 1200x630, galeria solenidade/parabéns/IRA!, crédito Prefeitura de Balneário Arroio do Silva/divulgação. Áudio novo só do fato novo -v4.mp3 (sino 3s + 1.15x, 49,5s, mean -21,4/max -1,9 dB), player compacto meta portal:audio exatamente 1, travas zeradas, Fonte ARROIO31ANOS2026-03 no bloco final.
- feed.xml regenerado (50), home-audio, fontes-links e lista municipal de Arroio do Silva pelo gerador oficial atualizados, catálogo 638 com Alpha em 1º. Validações saída zero: portal_identity PASS (1.935 páginas), editorial_municipal PASS (638, 0 regressões), verify_portal PASS, fonte_curta validar (571 links, 0 erros). Sem mudança layout/identidade/feed, nada na Alpha, Instagram SOMENTE @portallivresom, sem gastos. Conferência ao vivo e Instagram a seguir.
"""
merged=(remote_log.rstrip("\n")+"\n\n"+entry).encode()
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json",f"noticias/{SLUG}.html","cidades/arroio-do-silva.html",
"arroio-31-anos-ira-20261229.py",
"images/balneario-arroio-silva-31-anos-ira-multidao-20261229-limpo.webp",
"images/balneario-arroio-silva-31-anos-ira-multidao-20261229-og-limpo.jpg",
"images/balneario-arroio-silva-31-anos-solenidade-20261229-limpo.webp",
"images/balneario-arroio-silva-31-anos-parabens-20261229-limpo.webp",
"images/balneario-arroio-silva-31-anos-ira-20261229-limpo.webp",
f"audios/{SLUG}-v4.mp3",
"instagram/arroio-31-anos-20261229/gerar-cards.py","instagram/arroio-31-anos-20261229/legenda.txt",
"instagram/arroio-31-anos-20261229/card-01-capa-limpo.jpg","instagram/arroio-31-anos-20261229/card-02-limpo.jpg",
"instagram/arroio-31-anos-20261229/card-03-limpo.jpg","instagram/arroio-31-anos-20261229/story-limpo.jpg"]:
 files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged
files["push-arroio-31-anos-20261229.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}");tree_sha=ci["tree"]["sha"];tree=[]
for path,data in files.items():
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st);tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]});print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree});assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"00:08 30/12/2026: Arroio do Silva 31 anos solenidade parabens IRA programacao ate 03/01","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st;print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd);print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged);print("local sincronizado")
