import base64,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom";API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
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
assert head==Path("/tmp/mdb-HEAD.txt").read_text().strip(),"main moveu - reconciliar"
log=fetch("LOG-MESTRE-PORTAL.md",head).decode()
marker="## 2026-12-30 16:43 (Brasília) — Coluna 06 do Maikon: MDB não traiu a direita (Muse)"
assert marker not in log
entry=f"""{marker}
- Maikon aprovou o texto ("perfeito .. faça a matéria pra minha coluna") e pediu imagem da Esplanada, bem construída, com símbolo do MDB e o Brasil, e 5 opções de capa para escolher. Coluna de Opinião Crítica fora do feed/RSS regional: maikon/coluna-06-mdb-nao-traiu-a-direita-nunca-foi-da-direita.html, texto integral aprovado, cards premium ponto a ponto (17x10, cobertura total, três ministérios, Centrão, migração pro PL, máquina municipal, fatia ideológica), nota de que nomes de ministérios são negociação sem anúncio oficial completo, Fontes MDB2026-01 a 03 no final.
- Capa provisória opção 1 (Esplanada/Congresso, símbolo MDB + mapa do Brasil, moldura telejornal premium, legenda só "Imagem ilustrativa"); 5 opções salvas em your_files/capa-coluna-mdb-opcao-1..5-limpo.jpg para escolha dele, troca na mesma URL com arquivo novo. OG 1200x630 da opção 1.
- Áudio completo Astonished Cello 233,2s, sino 3s + 1.15x, mean -23,1 dB/max -2,5 dB, player compacto meta portal:audio exatamente 1, travas player antigo e código cru zeradas. maikon.html/colunistas.html/colunas.json atualizados pelo gerador oficial, sitemap +1. Validações saída zero: identity PASS 1.959 páginas, editorial_municipal PASS (653 registros, 0 regressões), verify_portal PASS, fonte_curta 624 links 0 erros. Sem mudança layout/feed/home, Alpha fixada preservada, nada na menor/Alpha.
"""
files={p:(BASE/p).read_bytes() for p in ["maikon/coluna-06-mdb-nao-traiu-a-direita-nunca-foi-da-direita.html","maikon.html","colunistas.html","colunas.json","fontes-links.json","sitemap.xml","images/maikon-coluna-06-mdb-esplanada-20261230-limpo.jpg","images/maikon-coluna-06-mdb-esplanada-og-20261230-limpo.jpg","audios/coluna-maikon-06-mdb-nunca-foi-da-direita-20261230.mp3","push-coluna-mdb-20261230.py"]}
files["LOG-MESTRE-PORTAL.md"]=(log.rstrip("\n")+"\n\n"+entry).encode()
st,ci=req("GET",f"{API}/git/commits/{head}");tree=[]
for path,data in files.items():
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st);tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]});print(path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":ci["tree"]["sha"],"tree":tree});assert st in (200,201)
st,commit=req("POST",API+"/git/commits",{"message":"16:43 30/12/2026: coluna 06 Maikon MDB nunca foi da direita","tree":nt["sha"],"parents":[head]})
assert st in (200,201);print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False});assert st==200
print("main",upd["object"]["sha"])
