#!/usr/bin/env python3
"""Insere a matéria urgente CELESC nos catálogos locais (base = main
sincronizada) e finaliza derivados. Push reconcilia sobre a main vigente."""
import html as H, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
BASE = Path(__file__).resolve().parent
slug = "passo-de-torres-lotofacil-3864-aposta-15-numeros-485-mil-27-dezembro"
art = json.loads((BASE / ".tmp-edicao-1400-20261227/registro.json").read_text(encoding="utf-8"))
assert art["slug"] == slug
assert (BASE / "noticias" / f"{slug}.html").exists()
assert (BASE / "audios" / art["audio"]).exists()

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert slug not in {d["slug"] for d in dados}, "já inserida"
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
dados.insert(1, art)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]], "ordem", art["ordem"])
# Jacinto Machado: atualizacao na mesma URL (corpo + audio -v3), sem redatar
upd=json.loads((BASE/".tmp-edicao-1400-20261227/jacinto-atualizacao.json").read_text(encoding="utf-8"))
for d in dados:
    if d["slug"]==upd["slug"]:
        if not any(p.startswith("Atualização e correção — 27/12/2026 hr14:00") for p in d["corpo"]):
            d["corpo"].insert(1, upd["atualizacao"])
        d["corpo"][0]=d["corpo"][0].replace("suspensão judicial dos editais nº 02 (parcial), 03 (exceto Assistente Social e Médico Veterinário) e 04/2026 (integral)",
            "suspensão judicial parcial dos editais nº 02 e 03/2026 (por lista de cargos) e integral do 04/2026")
        d["audio"]=upd["audio"]
        d["fonte_nome"]="Prefeitura de Jacinto Machado, Diário Oficial dos Municípios/SC (18/12/2026) e Legalle Concursos (27/12/2026)"
        print("jacinto atualizado no catalogo", d["data"], d["hora"], d["audio"])
        break
else:
    raise SystemExit("jacinto nao encontrado")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
novas = {
 "LOTERIA2026-01": {"titulo": "Caixa Econômica Federal — Lotofácil, resultado do concurso 3864 (27/12/2026)",
    "url": "https://loterias.caixa.gov.br/Paginas/LOTOFACIL.aspx", "materia": slug, "criado": "2026-12-27"},
 "SELETIVO2026-01": {"titulo": "Legalle Concursos — Processo Seletivo 01, 02, 03 e 04/2026 de Jacinto Machado (inscrições até 27/12, às 18h)",
    "url": "https://portal.editais.legalleconcursos.com.br/edital/ver/2584", "materia": "jacinto-machado-processo-seletivo-94-vagas-inscricoes-27-dezembro", "criado": "2026-12-27"},
 "SELETIVO2026-02": {"titulo": "Diário Oficial dos Municípios/SC — comunicado oficial de suspensão dos seletivos de Jacinto Machado, 18/12/2026",
    "url": "https://static.dom.sc.gov.br/atos/9151014", "materia": "jacinto-machado-processo-seletivo-94-vagas-inscricoes-27-dezembro", "criado": "2026-12-27"},
}
for k,v in novas.items():
    assert k not in links, k
    links[k]=v
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links ok", list(novas))

u = f"https://portal.livresom.com/noticias/{slug}.html"
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-27</lastmod>\n"
                    "    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("sitemap ok")

agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
           "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
           "      </news:publication>\n      <news:publication_date>2026-12-27T14:00:00-03:00</news:publication_date>\n"
           f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
           f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
if u not in sn:
    idx = sn.find("  <url>"); assert idx > 0
    sn = sn[:idx] + entrada + sn[idx:]
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter = set(), []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=10):
        continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter))

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
mp3 = BASE / "audios" / art["audio"]
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug])
mp3j=BASE/"audios"/upd["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3j)],capture_output=True,text=True)
ha[upd["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{upd['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio jacinto",ha[upd["slug"]])


subprocess.run(["python3", "tools/gerar-feed.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
