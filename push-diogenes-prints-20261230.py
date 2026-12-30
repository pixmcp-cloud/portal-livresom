import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
 r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
 if data: r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.build_opener().open(r,timeout=300) as x: return x.status, read_json_response(x)
 except urllib.error.HTTPError as e:
  try: return e.code, read_json_response(e)
  except Exception: return e.code,{}
def fetch(f,ref):
 st,c=req("GET",f"{API}/contents/{f}?ref={ref}"); assert st==200,(f,st)
 if c.get("content"): return base64.b64decode(c["content"])
 st,b=req("GET",f"{API}/git/blobs/{c['sha']}"); assert st==200
 return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main"); head=ref["object"]["sha"]; print("main",head)
# trava: artigo remoto não mudou desde a sincronização (2752d5a) ou, se mudou, parar
remote_art=fetch("brasil-e-mundo/diogenes-goleiro-santos-morto-lancha-buzios-quatro-mortos.html",head).decode("utf-8")
assert "Futebol brasileiro de luto" not in remote_art, "já atualizado remotamente"
assert "brasil-mundo-diogenes-goleiro-santos-20261230-1200" in remote_art, "artigo remoto divergiu da base sincronizada — parar"
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2026-12-30 12:28 (Brasília) — Brasil e Mundo: Diógenes atualizado com prints das notas dos clubes (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Ordem expressa do Maikon às 12:27 ("vc via mostrar todos os prints na matéria"): matéria do jornalista Maikon atualizada na MESMA URL brasil-e-mundo/diogenes-goleiro-santos-morto-lancha-buzios-quatro-mortos.html com seção "Atualização — 30/12/2026 hr12:28 · Futebol brasileiro de luto", os 12 prints reais dos posts oficiais em cards separados (Santos, Corinthians, Atlético Mineiro, Athletico Paranaense, Red Bull Bragantino, Coritiba, Internacional, Paraná Clube, Joinville, Clube do Remo, TNT Sports Brasil e ESPN Brasil como compilações), crédito Reprodução/Instagram oficial, sem recorte que esconda conta/texto.
- Texto lista os confirmados: CBF, Ministério do Esporte, Federação Cearense, Santos, Palmeiras (Isaac, irmão e goleiro sub-17, sem ferimentos graves e com suporte), Corinthians, São Paulo, Flamengo, Vasco, Fluminense, Botafogo, Grêmio, Internacional, Atlético Mineiro, Cruzeiro, Bahia, Vitória, Athletico Paranaense, Red Bull Bragantino, Chapecoense, Coritiba, Paraná Clube, Joinville, Inter de Limeira, ASA, Remo, Porto Velho EC, Floresta EC e Macaé.
- Capa nova arquivo novo images/brasil-mundo-diogenes-goleiro-santos-moldura-20261230-1228.webp no padrão moldura telejornal premium aprovado hoje (peça vermelha lisa única, barra branca encaixada, cantos arredondados, caixa preta PORTAL branco/LIVRESOM vermelho, letreiro 12:28), OG/JSON-LD/brasil-mundo.json apontando para ela; áudio novo -v2 (59,1s, Astonished Cello) narrando só o fato novo, player compacto via meta portal:audio exatamente 1; Fontes no final DIOGENES2026-01 a 05 (TNT, ESPN e Paraná somados).
- Validações saída zero: portal_identity --check PASS (1.951 páginas), editorial_municipal PASS (646 registros); Brasil e Mundo fora do feed regional/RSS, sem duplicar no Instagram. Conferência ao vivo e IndexNow registrados a seguir.
"""
files={}
for f in ["brasil-e-mundo/diogenes-goleiro-santos-morto-lancha-buzios-quatro-mortos.html","brasil-mundo.json","fontes-links.json","images/brasil-mundo-diogenes-goleiro-santos-moldura-20261230-1228.webp","audios/diogenes-goleiro-santos-morto-lancha-buzios-quatro-mortos-v2.mp3"]:
 files[f]=(BASE/f).read_bytes()
for slug in ["santos","corinthians","atletico-mineiro","athletico-paranaense","red-bull-bragantino","coritiba","internacional","parana-clube","joinville","clube-do-remo","tnt-sports","espn-brasil"]:
 f=f"images/diogenes-nota-{slug}-20261230.webp"; files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files["push-diogenes-prints-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]
tree=[]
for path,data in files.items():
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st)
 tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Brasil e Mundo 30/12 12:28: Diogenes com prints das notas dos clubes, capa moldura telejornal e audio do fato novo","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
