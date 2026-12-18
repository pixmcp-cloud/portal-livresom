#!/usr/bin/env python3
"""Atualização CEI Criança Feliz (Sombrio) — desfecho 18/12/2026.
Ordem assinada de manhã, R$ 680 mil. Mesma URL, bloco datado, áudio -v2.
Fonte oficial: Instagram @prefeituradesombrio 18/12 (conferido) + edital 119/2026.
"""
import hashlib, importlib.util, json, subprocess, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = Path(__file__).resolve().parent
SLUG = "sombrio-prefeita-gislaine-entrega-ordem-servico-reforma-cei-crianca-feliz-raizeira"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (default/Educação)

def api(method, path):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(r, timeout=120) as resp:
        return resp.status, read_json_response(resp)

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

# --- sincronização: main atual e blob SHA dos arquivos que vou tocar ---
_, ref = api("GET", "/repos/pixmcp-cloud/portal-livresom/git/ref/heads/main")
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
_, commit = api("GET", f"/repos/pixmcp-cloud/portal-livresom/git/commits/{atual}")
_, tree = api("GET", f"/repos/pixmcp-cloud/portal-livresom/git/trees/{commit['tree']['sha']}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
for rel in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml",
            "home-audio.json", "LOG-MESTRE-PORTAL.md", f"noticias/{SLUG}.html"]:
    local = gitsha((BASE / rel).read_bytes())
    print(rel, "OK idêntico" if local == remote.get(rel) else "DIVERGE")
    assert local == remote.get(rel), f"{rel} diverge da main — parar e reconciliar"
Path("/tmp/cei-main-sha.txt").write_text(atual)

# --- atualização do registro ---
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art = next(d for d in dados if d["slug"] == SLUG)
dados.remove(art)

art["titulo"] = ("Sombrio assina ordem de serviço da reforma do CEI Criança Feliz, "
                 "na Raizeira, com investimento de R$ 680 mil")
art["subtitulo"] = ("Ordem foi assinada na manhã desta sexta (18), no gabinete da prefeita "
                    "Gislaine Cunha; são R$ 580 mil de recursos próprios do município e "
                    "R$ 100 mil de emenda da deputada estadual Ana Campagnolo")
art["resumo"] = ("A Prefeitura de Sombrio assinou na manhã desta sexta-feira (18) a ordem de "
                 "serviço da reforma e ampliação do CEI Criança Feliz, no bairro Raizeira, "
                 "com investimento de R$ 680 mil")
art["data"] = "2026-12-18"; art["hora"] = "12:35"
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
art["label"] = "Educação · Sombrio · 18/12, 12:35"
art["audio"] = f"{SLUG}-v2.mp3"
art["fonte_nome"] = "Prefeitura de Sombrio"
art["corpo"] = [
 "Atualização — 18/12/2026 hr12:35: a ordem de serviço da reforma e ampliação do CEI Criança Feliz foi assinada na manhã desta sexta-feira (18), no gabinete da prefeita Gislaine Cunha, em Sombrio. O investimento é de R$ 680 mil — R$ 580 mil de recursos próprios do município e R$ 100 mil de emenda parlamentar da deputada estadual Ana Campagnolo.",
 "A obra vai trocar o telhado por estrutura metálica com telhas termoacústicas, reformar os banheiros, recuperar os pisos e renovar por completo as instalações elétricas e hidrossanitárias da unidade. O projeto prevê ainda um solário em estrutura metálica com cobertura de policarbonato, um pergolado de madeira na entrada no lugar do antigo toldo e pintura interna e externa, incluindo os muros.",
 "“Estamos destinando R$ 580 mil de recursos próprios do município para essa obra, com muita economia e responsabilidade. Esta obra de reforma e ampliação vai atender às necessidades da unidade e proporcionar melhores condições de trabalho aos profissionais e mais conforto às crianças”, destacou a prefeita Gislaine Cunha no ato. Participaram da assinatura o vice-prefeito, secretários municipais, vereadores, servidores, a diretora do CEI, professoras, pedagogas, monitoras e auxiliares da unidade, além de representantes da comunidade.",
 "📍 Serviço: CEI Criança Feliz — Rua Manoel Floriano Borges, nº 251, bairro Raizeira, Sombrio. A reforma geral foi licitada pela Concorrência nº 119/2026, com área de intervenção de 612,07 m². O Portal LivreSom acompanha o início e o andamento da obra e atualiza esta matéria com os próximos detalhes confirmados pela Prefeitura.",
]
dados.insert(1, art)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), "ordem", art["ordem"])

# --- áudio novo -v2 ---
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (art["titulo"] + ". " + " ".join(art["corpo"]) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", mp3.name, mp3.stat().st_size)

# --- página na mesma URL ---
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1
assert f"/audios/{SLUG}-v2.mp3" in pagina
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

# --- sitemap lastmod + sitemap-news título/data ---
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
import re
sm2 = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(SLUG) +
             r"\.html</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-18", sm)
(BASE / "sitemap.xml").write_text(sm2, encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
if SLUG in sn:
    sn = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(SLUG) +
                r"\.html</loc>.*?<news:publication_date>)[^<]+",
                r"\g<1>2026-12-18T12:35:00-03:00", sn, flags=re.S)
    sn = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(SLUG) +
                r"\.html</loc>.*?<news:title>)[^<]+",
                lambda m: m.group(1) + art["titulo"], sn, flags=re.S)
    (BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
