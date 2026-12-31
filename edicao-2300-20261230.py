#!/usr/bin/env python3
"""Edição 23h 30/12/2026 — executa o coletor 22:21, sem revarrer.
1050 Morro Grande: atualizar mesma URL com transfusão (ND Mais + post SAMU).
1046/1048/1042/1044/1038/1039/1027/1031 seguem apurar."""
import json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
BASE = Path(__file__).resolve().parent
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#COR);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista, cor="7f1d1d"):
    return CSS.replace("COR", cor) + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>' + '<br>'.join(l) + '</span></div>' for t, l in lista) + '</div>'
def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists(): print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:400]); assert x.returncode == 0 and bruto.exists(), x.stderr[:500]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]; bruto.unlink(); print("audio", nome, mp3.stat().st_size)
def dur(mp3):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print(mp3.name, [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()), 3)
def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial", "Jorge Luiz Pimentel"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 659, len(dados)
slug = "morro-grande-colisao-carro-caminhao-sc-447-motorista-gravemente-ferido"
item = next(d for d in dados if d["slug"] == slug)
upd = ("Atualização — 30/12/2026 hr23:00: o motorista gravemente ferido na colisão entre carro e caminhão na SC-447, em Morro Grande, "
 "recebeu transfusão de sangue ainda durante o atendimento aeromédico, antes de ser levado ao Hospital São José, em Criciúma, segundo o ND Mais. "
 "Em publicação nesta quarta-feira (30), o perfil do SAMU de Criciúma informou que a equipe aeromédica, com apoio do Serviço Aeropolicial (SAER), "
 "realizou transfusão de sangue total ainda na cena, estabilizou a vítima e a conduziu ao hospital de referência de Criciúma. "
 "A idade do motorista segue com divergência entre as fontes: ND Mais e Revista Única informam 81 anos, enquanto o Portal Engeplus registra 82 anos. "
 "O estado de saúde atualizado dele não foi divulgado até a noite desta quarta-feira (30). O Portal LivreSom atualizará esta matéria assim que houver boletim oficial sobre a recuperação do motorista.")
assert upd[:40] not in " ".join(item["corpo"])
item["corpo"] = [upd] + item["corpo"]
item["subtitulo"] = "Motorista recebeu transfusão de sangue no atendimento aeromédico após a colisão de terça-feira (29) na SC-447, em Morro Grande, e foi levado ao Hospital São José, em Criciúma; estado de saúde atualizado não foi divulgado"
item["resumo"] = "Morro Grande: motorista gravemente ferido na SC-447 recebeu transfusão de sangue no atendimento aeromédico e foi levado a Criciúma; idade diverge entre fontes (81 x 82 anos)"
item["label"] = "Trânsito · Morro Grande · 30/12, 06:00 · atualizado às 23:00 de 30/12"
antigo = item["audio"]; item["audio"] = slug + "-v2.mp3"
fonte = {"titulo": "SAMU Criciúma/SAER — transfusão de sangue total na cena da colisão carro x caminhão na SC-447, Morro Grande, publicação de 30/12/2026 (com ND Mais)",
         "slug_curto": "MORRO2026-03",
         "url": "https://www.instagram.com/p/DhmAaN8mWzD/"}
if fonte["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
    item.setdefault("fontes", []).append({"titulo": fonte["titulo"], "slug_curto": fonte["slug_curto"]})
audio(item["audio"],
 "Atualização do Portal LivreSom. O motorista gravemente ferido na colisão entre carro e caminhão na S C quatrocentos e quarenta e sete, em Morro Grande, "
 "recebeu transfusão de sangue ainda durante o atendimento aeromédico, antes de ser levado ao Hospital São José, em Criciúma, segundo o ND Mais. "
 "O perfil do SAMU de Criciúma informou que a equipe aeromédica, com apoio do Serviço Aeropolicial, o SAER, realizou transfusão de sangue total ainda na cena, "
 "estabilizou a vítima e a conduziu ao hospital de referência. A idade do motorista diverge entre as fontes: oitenta e um anos no ND Mais e na Revista Única, "
 "oitenta e dois anos no Portal Engeplus. O estado de saúde atualizado dele não foi divulgado até a noite desta quarta-feira, dia trinta. "
 "Narração: repórter do Portal LivreSom.",
 "avocado_v2:melody")
p = BASE / "noticias" / (slug + ".html"); h = p.read_text(encoding="utf-8")
assert upd[:40] not in h and antigo in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T23:00:00-03:00"', h, count=1)
h = h.replace("/audios/" + antigo, "/audios/" + item["audio"])
ancora = '<div class="artigo-corpo">'; assert ancora in h
bloco = cards("🚁 Atendimento aeromédico — Morro Grande", [
 ("🩸 Transfusão", ["Sangue total ainda na cena, segundo o SAMU de Criciúma", "Equipe aeromédica com apoio do SAER"]),
 ("🏥 Destino", ["Vítima estabilizada na cena", "Hospital São José, em Criciúma"]),
 ("📍 Onde foi", ["SC-447, km 36,5, perto do acesso ao Morro Chato", "Terça-feira (29), por volta das 16h30"]),
 ("⚠️ Idade diverge", ["81 anos: ND Mais e Revista Única", "82 anos: Portal Engeplus"])])
h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{upd}</p>", 1)
li = (f'<li><span class="pl-fonte-titulo">{fonte["titulo"]}</span><br>'
      f'<a href="https://fonte.livresom.com/{fonte["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte["slug_curto"]}</a></li>')
assert "</ul></section>" in h
h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug, item["label"])
dados.remove(item); dados[1:1] = [item]
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:4]])
r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", fonte["slug_curto"], fonte["titulo"], fonte["url"], slug],
                   cwd=BASE, capture_output=True, text=True)
print("fonte", fonte["slug_curto"], r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[slug] = {"seconds": dur(BASE / "audios" / item["audio"]), "src": f"/audios/{item['audio']}"}
print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 23, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug + r'\.html</loc>\s*<lastmod>)[^<]+',
            r'\g<1>2026-12-30', sm)
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=10):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
print("OK edicao 23h")
