import base64,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom";API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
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
assert head.startswith("d58b59953feb"),"main avancou: reconciliar"
remote=json.loads(fetch("noticias.json",head));staged=json.loads((BASE/"noticias.json").read_text())
assert len(remote)==len(staged)==643 and staged[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode()
marker="## 2026-12-30 10:17 (Brasília) — Gaivota 31 anos: multidão, bênção, Everaldo e programação de fim de ano (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo 643, Alpha fixada em 1º, arquivos idênticos por MD5, sem restaurar local velho, sem force push). Texto e 6 fotos enviados pelo Maikon às 10:17 de 30/12; duplicidade conferida: matéria dos 31 anos já existia, ATUALIZADA na mesma URL noticias/{SLUG}.html, sem duplicar.
- Bloco datado 30/12 10:17 no topo: multidão na terça (29), prefeito/vice/vereadores, bênção de pastor e padre, primeiro prefeito Dr. Everaldo João Ferreira com Elania, Kekinha desceu do palco e entrevistou turistas, bolo de 31 metros da equipe da secretária Téia Santos, coral de Parabéns, DJ Cardoso e GDÓ, fala de agradecimento aos emancipacionistas. Cards premium separados e programação: 30/12 Garota Verão 93 19h30, DJ Marlon Borges e Plano B; 31/12 Réveillon 21h DJ Marlon Borges, 22h Novos Garotos, 00h fogos sem estampidos, Elton e Éverton. Divergências nomeadas valor a valor: texto da Prefeitura cita Avenida Beira-Mar x confirmação no local Terceira Avenida; Garota Verão 19h30 (Prefeitura) x transmissão Gaiva TV 20h.
- Capa nova foto real da multidão inteira com blur timbrada (-limpo) + OG 1200x630, galeria com as 6 fotos (multidão, grupo, Everaldo, Kekinha, bolo, público), crédito Prefeitura de Balneário Gaivota/divulgação. Áudio novo só do fato novo -v9.mp3 (sino 3s + 1.15x, 51,5s, mean -20,9/max -2,5 dB), player compacto meta portal:audio exatamente 1, travas zeradas, Fonte GAIVOTA2026-15 no bloco final.
- feed.xml regenerado (50), home-audio, fontes-links, sitemap-news e lista municipal da Gaivota pelo gerador oficial atualizados, catálogo 643 com Alpha em 1º. Validações saída zero: portal_identity PASS (1.945 páginas), editorial_municipal PASS (643, 0 regressões), verify_portal PASS, fonte_curta validar (593 links, 0 erros). Sem mudança layout/identidade/feed, nada na Alpha, Instagram SOMENTE @portallivresom (carrossel 3 cards + story em instagram/gaivota-31-multidao-20261230/, marcando @prefeiturabalneariogaivota), sem gastos. Conferência ao vivo e Instagram a seguir.
"""
merged=(remote_log.rstrip("\n")+"\n\n"+entry).encode()
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap-news.xml",f"noticias/{SLUG}.html","cidades/gaivota.html",
"gaivota-31-multidao-20261230.py",
"images/balneario-gaivota-31-anos-multidao-beira-mar-20261229-limpo.webp",
"images/balneario-gaivota-31-anos-multidao-beira-mar-20261229-og-limpo.jpg",
"images/balneario-gaivota-31-anos-grupo-20261229-limpo.webp",
"images/balneario-gaivota-31-anos-kekinha-20261229-limpo.webp",
"images/balneario-gaivota-31-anos-everaldo-20261229-limpo.webp",
"images/balneario-gaivota-31-anos-bolo-20261229-limpo.webp",
"images/balneario-gaivota-31-anos-multidao2-20261229-limpo.webp",
f"audios/{SLUG}-v9.mp3",
"instagram/gaivota-31-multidao-20261230/gerar-cards.py","instagram/gaivota-31-multidao-20261230/legenda.txt",
"instagram/gaivota-31-multidao-20261230/card-01-capa-limpo.jpg","instagram/gaivota-31-multidao-20261230/card-02-limpo.jpg",
"instagram/gaivota-31-multidao-20261230/card-03-limpo.jpg","instagram/gaivota-31-multidao-20261230/story-limpo.jpg"]:
 files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged
files["push-gaivota-31-multidao-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}");tree=[]
for path,data in files.items():
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st);tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]});print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":ci["tree"]["sha"],"tree":tree});assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"10:17 30/12/2026: Gaivota 31 anos multidao bencao Everaldo programacao fim de ano mesma URL","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st;print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd);print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged);print("local sincronizado")
