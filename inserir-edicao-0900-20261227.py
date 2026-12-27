#!/usr/bin/env python3
"""Insere a matéria urgente CELESC nos catálogos locais (base = main
sincronizada) e finaliza derivados. Push reconcilia sobre a main vigente."""
import html as H, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
BASE = Path(__file__).resolve().parent
slug = "criciuma-frentista-assaltado-posto-prospera-madrugada-domingo-27-dezembro"
art = json.loads((BASE / ".tmp-edicao-0900-20261227/registro.json").read_text(encoding="utf-8"))
assert art["slug"] == slug
assert (BASE / "noticias" / f"{slug}.html").exists()
assert (BASE / "audios" / art["audio"]).exists()

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert slug not in {d["slug"] for d in dados}, "já inserida"
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
for d in dados:
    if d["slug"]=="bom-dia-amesc-2026-12-27":
        d["audio"]="bom-dia-amesc-2026-12-27-v2.mp3"
dados.insert(1, art)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]], "ordem", art["ordem"])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
novas = {
 "POLICIA2026-01": {"titulo": "Vitrine do Sul — frentista é assaltado em posto de combustíveis em Criciúma (Engeplus/Polícia Militar), 27/12/2026",
    "url": "https://www.vitrinedosul.com.br/noticia/7326/frentista-e-assaltado-em-posto-de-combustiveis-em-criciuma-cn-81318",
    "materia": slug, "criado": "2026-12-27"},
 "TRANSITO2026-01": {"titulo": "Vale Digital Play — Freeway e BR-101 fluem na manhã de domingo; monitoramento Motiva Gaúcha/Brigada Militar das 07h49–07h51, 27/12/2026",
    "url": "https://valedigitalplay.com.br/noticia/freeway-flui-na-manha-de-domingo-e-retorno-do-natal-deve-lotar-as-rodovias-do-litoral",
    "materia": "bom-dia-amesc-2026-12-27", "criado": "2026-12-27"},
 "TEMPO2026-28": {"titulo": "INMET via Mundo Latino — alerta laranja de tempestade em 553 cidades neste domingo (27), das 11h às 23h59",
    "url": "https://mundolatino.com.br/alerta-laranja-tempestade-553-cidades-domingo/",
    "materia": "bom-dia-amesc-2026-12-27", "criado": "2026-12-27"},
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
           "      </news:publication>\n      <news:publication_date>2026-12-27T09:00:00-03:00</news:publication_date>\n"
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
mp3b = BASE / "audios" / "bom-dia-amesc-2026-12-27-v2.mp3"
outb = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3b)], capture_output=True, text=True)
ha["bom-dia-amesc-2026-12-27"] = {"seconds": round(float(outb.stdout.strip()), 3), "src": "/audios/bom-dia-amesc-2026-12-27-v2.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug], ha["bom-dia-amesc-2026-12-27"])

subprocess.run(["python3", "tools/gerar-feed.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
