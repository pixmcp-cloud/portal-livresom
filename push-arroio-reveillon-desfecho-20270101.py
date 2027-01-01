import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="arroio-silva-reveillon-jonas-thiago"
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}")
    if st!=200: return None
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200,(f,st)
    return base64.b64decode(b["content"])
def blob_sha(data): return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
st,ref=req("GET",API+"/git/ref/heads/main");head=ref["object"]["sha"];print("main",head)
remote=json.loads(fetch("noticias.json",head)); staged=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
r={d["slug"]:d for d in remote}; s={d["slug"]:d for d in staged}
assert set(r)==set(s) and len(remote)==len(staged)
alterados=[k for k in s if s[k]!=r[k]]
print("remote",len(remote),"staged",len(staged),"alterados",alterados)
assert alterados==[SLUG],alterados
assert staged[0]==remote[0] and staged[1]["slug"]==SLUG
remote_fontes=json.loads(fetch("fontes-links.json",head))
local_fontes=json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
assert "ARROIOREVEILLON2026-05" not in remote_fontes["links"]
remote_fontes["links"]["ARROIOREVEILLON2026-05"]=local_fontes["links"]["ARROIOREVEILLON2026-05"]
merged_fontes=(json.dumps(remote_fontes,ensure_ascii=False,indent=2)+"\n").encode()
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode()
marker="## 2027-01-01 11:58 (Brasília) — Réveillon do Arroio do Silva: desfecho da virada atualizado na mesma URL (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Base sincronizada com a main oficial 79026263e41f antes de editar (noticias.json, fontes-links, sitemap-news e feed adotados do remoto; página, home-audio, sitemap, LOG-REGRAS e página municipal idênticos; catálogo 671, Alpha fixada em 1º, sem restaurar local velho, sem force push). Texto e 4 fotos oficiais enviados pelo Maikon às 11:58; duplicidade conferida: matéria do Réveillon já existia, ATUALIZADA na mesma URL noticias/arroio-silva-reveillon-jonas-thiago.html, sem duplicar, e movida para logo depois da Alpha fixada.
- Desfecho completo da redação: mesmo com chuva, multidão na praça central e na orla na quinta-feira (31); Jonas & Thiago às 21h30, contagem regressiva e fogos às 23h59, Banda Matusa nas primeiras horas de 2027; fala do prefeito Jorge Luiz Freitas ao lado da primeira-dama Luzia (saúde, paz e prosperidade); fogos conforme legislação, limite de ruído até 100 decibéis, em Centro, Plataforma, Jardim Atlântico e Praia da Caçamba; programação de verão sexta (1º) Banda Três & Um, sábado (2) Elton & Everton e domingo (3) música na Praça; patrocínio Rede Furnas, De Bem Tintas, Unesc, Sicredi e Salvetti Atacadista. Cards premium separados, histórico anterior preservado abaixo, bloco Fontes único no final.
- Capa nova fogos/multidão inteira com blur timbrada -limpo (conferida visualmente) + OG 1200x630, galeria com as outras 3 fotos oficiais inteiras com blur, crédito Prefeitura de Balneário Arroio do Silva/divulgação. Áudio novo só do fato novo -v5 (sino 3s + narração 1,15x, voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 66,2s, mean -21,7/max -2,5 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte ARROIOREVEILLON2026-05 só no bloco final, dateModified 2027-01-01T11:58-03:00.
- Catálogo 671 com Alpha em 1º e Réveillon do Arroio em 2º, feed.xml regenerado, sitemap lastmod 2027-01-01, página municipal do Arroio atualizada pelo gerador oficial, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.994 páginas), editorial_municipal PASS (671 registros, 0 regressões), verify_portal PASS, fonte_curta validar (704 links, 0 erros). Sem mudança de identidade/layout/feed, nada na Telemensagem Alpha, sem gastos. Instagram só @portallivresom maior: carrossel/story prontos em instagram/arroio-reveillon-desfecho-20270101 marcando @prefeiturabalnearioarroiodosilva; resultado da publicação e conferência ao vivo registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode()
files={}
for f in ["noticias.json","feed.xml","home-audio.json","sitemap.xml","sitemap-news.xml",
 "cidades/arroio-do-silva.html","arroio-reveillon-desfecho-20270101.py",
 f"noticias/{SLUG}.html",f"audios/{SLUG}-v5.mp3",
 "images/balneario-arroio-silva-reveillon-virada-2027-fogos-multidao-20270101-limpo.webp",
 "images/balneario-arroio-silva-reveillon-virada-2027-fogos-multidao-20270101-og-limpo.jpg",
 "images/balneario-arroio-silva-reveillon-virada-2027-palco-multidao-20270101-limpo.webp",
 "images/balneario-arroio-silva-reveillon-virada-2027-matusa-praca-20270101-limpo.webp",
 "images/balneario-arroio-silva-reveillon-virada-2027-multidao-guarda-chuvas-20270101-limpo.webp"]:
    data=(BASE/f).read_bytes(); remoto=fetch(f,head)
    if remoto is not None and blob_sha(remoto)==blob_sha(data):
        print("igual ao remoto, fora do commit:",f);continue
    files[f]=data
files["fontes-links.json"]=merged_fontes
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-arroio-reveillon-desfecho-20270101.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}");tree_sha=ci["tree"]["sha"];tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]});print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree});assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Reveillon Arroio do Silva: desfecho da virada 2027, mesma URL","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st;print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd);print("main atualizada",upd["object"]["sha"]);print("OK push")
