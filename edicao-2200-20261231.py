#!/usr/bin/env python3
"""Edição 22h 31/12/2026 — item 1080 do coletor: movimento do Réveillon de Torres às 20h57.
Atualização na mesma URL, sem matéria nova, sem estimar público."""
import importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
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

slug = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 669, len(dados)
art = next(d for d in dados if d["slug"] == slug)
assert "hr22:00" not in art["corpo"][0]
bloco_txt = ("Atualização — 31/12/2026 hr22:00: a Praia Grande, em Torres, ganha movimento para a virada nesta "
 "quinta-feira (31). Em registro das 20h57 divulgado pelo perfil @torreseuamoeucuido, moradores e turistas começam a "
 "ocupar a orla para a celebração da chegada de 2027. A programação da noite segue a já publicada nesta matéria: "
 "Cardoso DJ às 20h, Night Glow com Balões às 21h, Banda dos 80 às 22h, fogos sem estampido à meia-noite e "
 "Os Paralamas do Sucesso à 00h15, com acesso livre e gratuito à orla. Os bloqueios de trânsito na orla e no Centro, "
 "válidos até as 8h de sexta-feira (1º), também seguem como publicado abaixo.")
art["corpo"] = [bloco_txt] + art["corpo"]
art["label"] = "Eventos · Torres · 11/12, 18:00 · atualizado às 22:00 de 31/12"
art["resumo"] = ("Réveillon de Torres: Praia Grande ganha movimento para a virada nesta quinta (31), em registro das 20h57; "
 "fogos sem estampido à meia-noite e Paralamas do Sucesso à 00h15")
art["audio"] = slug + "-v9.mp3"
if not any(f["slug_curto"] == "REVEILLON2026-12" for f in art.get("fontes", [])):
    art.setdefault("fontes", []).append(
        {"titulo": "@torreseuamoeucuido — Praia Grande de Torres ganha movimento para a virada, registro das 20h57 de 31/12/2026",
         "slug_curto": "REVEILLON2026-12"})
audio(art["audio"],
 "Atualização do Réveillon de Torres. A Praia Grande ganha movimento para a virada nesta quinta-feira, dia trinta e um. "
 "Em registro das vinte horas e cinquenta e sete minutos, divulgado pelo perfil Torres Eu Amo e Eu Cuido, moradores e turistas "
 "começam a ocupar a orla para a celebração da chegada de dois mil e vinte e sete. "
 "A programação segue a já publicada: Banda dos Oitenta às vinte e duas horas, fogos sem estampido à meia-noite e "
 "Os Paralamas do Sucesso à zero hora e quinze minutos, com acesso livre e gratuito à orla. "
 "Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
pagina = gp.render_artigo(art, dados)
ancora = "<p>Atualização — 31/12/2026 hr22:00"
assert ancora in pagina
bloco = cards("🎆 Réveillon de Torres — movimento na Praia Grande", [
 ("📍 Onde", ["Praia Grande, orla de Torres/RS", "Acesso livre e gratuito"]),
 ("🕘 Registro das 20h57", ["Moradores e turistas ocupam a orla", "Fonte: @torreseuamoeucuido"]),
 ("🎶 Programação da noite", ["Banda dos 80 às 22h", "Fogos sem estampido à meia-noite", "Paralamas do Sucesso à 00h15"]),
 ("🚧 Trânsito", ["Bloqueios na orla e no Centro", "Válidos até as 8h de sexta (1º)"])])
pagina = pagina.replace(ancora, bloco + ancora, 1)
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial", "Jorge Luiz Pimentel"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
pagina = pagina.replace('"dateModified": "2026-12-11T18:00:00-03:00"', '"dateModified": "2026-12-31T22:00:00-03:00"')
assert "REVEILLON2026-12" in pagina and "-v9.mp3" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina atualizada", slug, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:3]])
r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", "REVEILLON2026-12",
                    art["fontes"][-1]["titulo"], "https://www.instagram.com/reel/Dhof6qiBdsz/", slug],
                   cwd=BASE, capture_output=True, text=True)
print("fonte", r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[slug] = {"seconds": dur(BASE / "audios" / art["audio"]), "src": f"/audios/{art['audio']}"}
print("home-audio", ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
# poda sitemap-news 48h (sem URL nova; data original preservada)
agora = datetime(2026, 12, 31, 22, 0, tzinfo=timezone(timedelta(hours=-3)))
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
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
print("sitemap-news manter", len(manter), "removidos", len(removidos))
print("OK edicao 22h")
