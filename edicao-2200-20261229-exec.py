#!/usr/bin/env python3
"""Edicao 22h 29/12/2026: coletor 996 (tempo, mesma URL). Item 995 sem confirmacao oficial, nao publicar."""
import json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#9a3412);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista):
    return CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>' + '<br>'.join(l) + '</span></div>' for t, l in lista) + '</div>'
def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:400]); assert x.returncode == 0 and bruto.exists(), x.stderr[:500]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]; bruto.unlink(); print("audio", nome, mp3.stat().st_size)
def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
print("catalogo antes", len(dados))

SLUG = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
UPD = ("Atualização — 29/12 às 22h: a Defesa Civil de Santa Catarina renovou o alerta de temporais isolados para esta noite. "
 "O alerta nº 206485/2026, enviado às 20h40 desta terça-feira (29) e válido até a 1h de quarta-feira (30), prevê temporais isolados com raios, "
 "rajadas de vento, granizo e alagamentos pontuais nas próximas horas para o Meio-Oeste, o Planalto Sul e o Litoral Sul — faixa que inclui Sombrio e Balneário Gaivota. "
 "É a prorrogação do alerta anterior, que valia até as 20h30. Quem estiver na rua nesta noite deve redobrar o cuidado e acompanhar os boletins. "
 "Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.")
AUDIO_NOVO = SLUG + "-v9.mp3"
FONTE = {"titulo": "Defesa Civil de Santa Catarina — alerta nº 206485/2026, enviado em 29/12/2026 às 20h40, válido até a 1h de 30/12: temporais isolados no Litoral Sul",
         "slug_curto": "TEMPO2026-41",
         "url": "https://recebiumalerta.uape.com.br/sc/alerta-moderado-de-tempestade-local-convectiva-206485-2026"}
TTS = ("Atualização do Portal LivreSom. A Defesa Civil de Santa Catarina renovou o alerta de temporais isolados para esta noite. "
 "O alerta, enviado às vinte horas e quarenta minutos desta terça-feira, dia vinte e nove, vale até a uma hora da madrugada de quarta-feira, dia trinta, "
 "e prevê temporais isolados com raios, rajadas de vento, granizo e alagamentos pontuais para o Meio-Oeste, o Planalto Sul e o Litoral Sul, "
 "faixa que inclui Sombrio e Balneário Gaivota. É a prorrogação do alerta anterior, que valia até as vinte horas e trinta minutos. "
 "Em emergência, ligue para a Defesa Civil pelo um nove nove, ou para o Corpo de Bombeiros pelo um nove três. "
 "Narração: repórter do Portal LivreSom.")

item = next(d for d in dados if d["slug"] == SLUG)
assert UPD[:40] not in " ".join(item["corpo"])
item["corpo"] = [UPD] + item["corpo"]
item["subtitulo"] = ("Defesa Civil renovou o alerta de temporais isolados no Litoral Sul: válido até a 1h de quarta (30), "
                     "com raios, rajadas, granizo e alagamentos pontuais; calor forte na quarta (30) e virada com tempo seco predominante")
item["resumo"] = ("Sombrio e Balneário Gaivota: Defesa Civil renova alerta de temporais isolados no Litoral Sul até a 1h de quarta (30), "
                  "com raios, rajadas de vento, granizo e alagamentos pontuais")
item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 22:00 de 29/12", item["label"])
audio_antigo = item["audio"]; item["audio"] = AUDIO_NOVO
if FONTE["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
    item.setdefault("fontes", []).append({"titulo": FONTE["titulo"], "slug_curto": FONTE["slug_curto"]})
audio(AUDIO_NOVO, TTS, "avocado_v2:vdc_5723")
p = BASE / "noticias" / (SLUG + ".html"); h = p.read_text(encoding="utf-8")
assert UPD[:40] not in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-29T22:00:00-03:00"', h, count=1)
assert audio_antigo in h, audio_antigo
h = h.replace("/audios/" + audio_antigo, "/audios/" + AUDIO_NOVO)
ancora = '<div class="artigo-corpo">'
assert ancora in h
cards_html = cards("⛈️ Alerta de temporais — noite desta terça-feira (29)",
    [("🕐 Validade", ["Alerta das 20h40 desta terça (29)", "Válido até a 1h de quarta (30)"]),
     ("📍 Onde", ["Litoral Sul, Planalto Sul e Meio-Oeste", "Inclui Sombrio e Balneário Gaivota"]),
     ("⚡ O que pode vir", ["Temporais isolados com raios", "Rajadas de vento e granizo", "Alagamentos pontuais"]),
     ("📞 Emergência", ["Defesa Civil: 199", "Corpo de Bombeiros: 193"])])
h = h.replace(ancora, ancora + "\n        " + cards_html + f"<p>{UPD}</p>", 1)
assert "</ul></section>" in h
h = h.replace("</ul></section>",
    f'<li><span class="pl-fonte-titulo">{FONTE["titulo"]}</span><br>'
    f'<a href="https://fonte.livresom.com/{FONTE["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{FONTE["slug_curto"]}</a></li></ul></section>', 1)
travas(h)
p.write_text(h, encoding="utf-8")
print("atualizada", SLUG, item["label"])
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
mp3 = BASE / "audios" / AUDIO_NOVO
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                     capture_output=True, text=True)
ha[SLUG] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{AUDIO_NOVO}"}
vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
print("home-audio", SLUG, ha[SLUG],
      [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", FONTE["slug_curto"], FONTE["titulo"],
                    FONTE["url"], SLUG], cwd=BASE, capture_output=True, text=True)
print("fonte", FONTE["slug_curto"], r.stdout, r.stderr); assert r.returncode == 0

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + SLUG + r'\.html</loc>\s*<lastmod>)[^<]+',
            r'\g<1>2026-12-29', sm)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("catalogo", len(dados), dados[0]["slug"])
print("OK edicao 22h")
