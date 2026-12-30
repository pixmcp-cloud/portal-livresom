import base64,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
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
assert head==Path("/tmp/gemeos-HEAD.txt").read_text().strip(),"main moveu"
log=fetch("LOG-MESTRE-PORTAL.md",head).decode()
marker="## 2026-12-30 00:15 (Brasília) — Coluna 05 gêmeos premium: prefeitos azul/verde (Muse)"
assert marker not in log
entry=f"""{marker}
- Maikon achou a coluna simples e pediu premium com cada prefeito desde a emancipação, verde Arroio e azul Gaivota, fotos reais creditadas. Mesma URL maikon/coluna-05-aniversario-dos-balnearios-gemeos.html, capa/destaque preservados.
- Timeline distritos 1988/1990, plebiscito, Leis 10.054/10.055 29/12/1995, instalação 01/01/1997, bolos 31 anos. Cards azuis Gaivota: Everaldo João Ferreira 1997-2000, Valcir Ferreira Pereira 2001-2004 (sem foto segura localizada, card com inicial, sem inventar rosto), Adroaldo Tiscoski 2005-2008, João Alberto Bonamigo 2009-2012, Ronaldo Pereira da Silva 2013-2020, Kekinha 2021-2028. Cards verdes Arroio: José Hélio Borges 1997-2000, Paulo Pedroso Vitor 2001-2008, Evandro Scaini 2009-2016/2021-2026 (renúncia 31/03/2026), Juscelino Guimarães Mineiro 2017-2020, Jorge Luiz Freitas desde 31/03/2026.
- 10 fotos reais creditadas (prefeituras/TSE Dados Abertos/podcast divulgação), fontes GEMEOS2026-05 a 07 no bloco final. Áudio completo novo -v2 Astonished Cello 76,2s com lista de prefeitos, player compacto meta única.
"""
merged=(log.rstrip("\n")+"\n\n"+entry).encode()
files={"maikon/coluna-05-aniversario-dos-balnearios-gemeos.html":(BASE/"maikon/coluna-05-aniversario-dos-balnearios-gemeos.html").read_bytes(),
"fontes-links.json":Path("/tmp/gemeos-fontes.json").read_bytes(),
"audios/coluna-maikon-05-balnearios-gemeos-20261230-v2.mp3":(BASE/"audios/coluna-maikon-05-balnearios-gemeos-20261230-v2.mp3").read_bytes(),
"coluna-gemeos-premium-20261230.py":(BASE/"coluna-gemeos-premium-20261230.py").read_bytes(),
"push-coluna-gemeos-premium-20261230.py":Path(__file__).read_bytes(),
"LOG-MESTRE-PORTAL.md":merged}
for p in sorted((BASE/"images/prefeitos-gemeos").glob("*.jpg")):
 files[f"images/prefeitos-gemeos/{p.name}"]=p.read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}");tree=[]
for path,data in files.items():
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st);tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]});print(path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":ci["tree"]["sha"],"tree":tree});assert st in (200,201)
st,commit=req("POST",API+"/git/commits",{"message":"00:15 30/12/2026: coluna gemeos premium prefeitos azul verde fotos","tree":nt["sha"],"parents":[head]})
assert st in (200,201);print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False});assert st==200
print("main",upd["object"]["sha"])
