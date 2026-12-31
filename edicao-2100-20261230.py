#!/usr/bin/env python3
"""Edição 21h 30/12/2026 — executa o coletor 20:21, sem revarrer.
1045 nuvens em Sombrio: atualizar mesma URL do tempo. 1044 acidente
Rodovia José Tiscoski SEGURADO (sem confirmação primária)."""
import html as H, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
BASE = Path(__file__).resolve().parent
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#1e3a5f);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista):
    return CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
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
assert len(dados) == 658, len(dados)
slug = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
item = next(d for d in dados if d["slug"] == slug)
upd = ("Atualização — 30/12/2026 hr21:00: nuvens de aspecto imponente chamaram a atenção no céu de Sombrio no fim da tarde desta quarta-feira (30), "
 "em registros feitos em direção ao litoral e ao centro do município, segundo o 2linhas.com, com fotos creditadas a Romildo Black. "
 "O registro acontece dentro da janela de instabilidade já avisada pela Defesa Civil de Santa Catarina: na atualização nº 231/2026, das 9h de hoje, "
 "o órgão mantém temporais entre a tarde e a noite desta quarta, com duração até o início da madrugada de quinta-feira (31), com risco moderado a alto "
 "para destelhamentos, danos na rede elétrica, queda de galhos e árvores, alagamentos e enxurradas, acompanhados de raios, fortes rajadas de vento e granizo. "
 "Quem está em Sombrio e Balneário Gaivota nesta noite deve acompanhar os avisos oficiais e evitar áreas alagadas e proximidade de árvores e postes durante o temporal. "
 "Em emergência, ligue para a Defesa Civil pelo 199 ou para os Bombeiros pelo 193.")
assert upd[:40] not in " ".join(item["corpo"])
item["corpo"] = [upd] + item["corpo"]
item["subtitulo"] = "Nuvens imponentes no céu de Sombrio no fim da tarde desta quarta (30), dentro da janela de temporais avisada pela Defesa Civil até a madrugada de quinta (31)"
item["resumo"] = "Nuvens chamam a atenção em Sombrio no fim da tarde de quarta (30); Defesa Civil mantém risco de temporais até o início da madrugada de quinta (31) — emergência: 199 e 193"
item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 21:00 de 30/12", item["label"])
antigo = item["audio"]; item["audio"] = slug + "-v15.mp3"
fonte = {"titulo": "2linhas.com — nuvens de aspecto imponente no céu de Sombrio no fim da tarde de quarta-feira, 30/12/2026 (fotos de Romildo Black)",
         "slug_curto": "TEMPO2026-49", "url": "https://www.instagram.com/p/DhlwmUqJb98/"}
if fonte["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
    item.setdefault("fontes", []).append({"titulo": fonte["titulo"], "slug_curto": fonte["slug_curto"]})
audio(item["audio"],
 "Atualização do Portal LivreSom. Nuvens de aspecto imponente chamaram a atenção no céu de Sombrio no fim da tarde desta quarta-feira, dia trinta, "
 "em registros feitos em direção ao litoral e ao centro do município, segundo o dois linhas ponto com, com fotos creditadas a Romildo Black. "
 "A Defesa Civil de Santa Catarina mantém temporais entre a tarde e a noite de hoje, com duração até o início da madrugada de quinta-feira, dia trinta e um, "
 "com raios, fortes rajadas de vento e granizo. Quem está em Sombrio e Balneário Gaivota nesta noite deve acompanhar os avisos oficiais. "
 "Em emergência, ligue para a Defesa Civil pelo um nove nove, ou para os Bombeiros pelo um nove três. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723")
dados.remove(item); dados[1:1] = [item]
p = BASE / "noticias" / (slug + ".html"); h = p.read_text(encoding="utf-8")
assert upd[:40] not in h and antigo in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T21:00:00-03:00"', h, count=1)
h = h.replace("/audios/" + antigo, "/audios/" + item["audio"])
ancora = '<div class="artigo-corpo">'; assert ancora in h
bloco = cards("⛈️ Tempo nesta noite — Sombrio e Balneário Gaivota", [
 ("☁️ Fim da tarde", ["Nuvens imponentes no céu de Sombrio", "Registros em direção ao litoral e ao centro"]),
 ("⚠️ Aviso vigente", ["Defesa Civil SC nº 231/2026, das 9h", "Temporais até o início da madrugada de quinta (31)"]),
 ("🌩️ Riscos", ["Raios, rajadas fortes e granizo", "Alagamentos, queda de galhos e danos na rede elétrica"]),
 ("📞 Emergência", ["Defesa Civil: 199", "Bombeiros: 193"])])
h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{upd}</p>", 1)
li = (f'<li><span class="pl-fonte-titulo">{fonte["titulo"]}</span><br>'
      f'<a href="https://fonte.livresom.com/{fonte["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte["slug_curto"]}</a></li>')
assert "</ul></section>" in h
h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug, item["label"])
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:5]])
r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", fonte["slug_curto"], fonte["titulo"], fonte["url"], slug],
                   cwd=BASE, capture_output=True, text=True)
print("fonte", r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[slug] = {"seconds": dur(BASE / "audios" / item["audio"]), "src": f"/audios/{item['audio']}"}
print("home-audio", ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 21, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug + r'\.html</loc>\s*<lastmod>)[^<]+', r'\g<1>2026-12-30', sm)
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
print("sitemap-news manter", len(manter), "removidos", removidos)
print("OK edicao 21h")
