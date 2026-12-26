#!/usr/bin/env python3
"""Edição regional 15h de 26/12/2026 — atualização na MESMA URL do tempo:
rajadas esvaziam a praia de Balneário Gaivota (registro @sombriosincero
14h14, crédito @canalcatarinense; sem confirmação de feridos/danos/
interdição) + máximas históricas no Litoral Norte segundo a MetSul
(Torres 39,4°C). Slug/data/capa preservados; blocos 14h/13h/12h do HTML
preservados (edição cirúrgica, sem regenerar a página)."""
import html as H, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
VOZ_CLIMA = "avocado_v2:vdc_5723"
slug = "sombrio-gaivota-sabado-calor-43-graus-frente-fria-temporal-tarde-26-dezembro"
audio = slug + "-v5.mp3"

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert dados[1]["slug"] == "sombrio-estrutura-obra-giassi-desaba-ventania-sabado-26-dezembro"
art = next(d for d in dados if d["slug"] == slug)
assert "hr15:00" not in json.dumps(art, ensure_ascii=False), "já atualizada"
assert art["audio"].endswith("-v4.mp3")

novos = [
 "Atualização — 26/12/2026 hr15:00: as rajadas da frente fria chegaram à orla de Balneário Gaivota no começo da tarde deste sábado (26) e esvaziaram a praia. Cadeiras, barracas e toalhas foram arrastadas pelo vento na faixa de areia, segundo registro em vídeo publicado pelo Sombrio Sincero (@sombriosincero) às 14h14, com crédito ao Canal Catarinense (@canalcatarinense). Até o fechamento desta edição, não havia confirmação oficial de feridos, danos ou interdição na orla da Gaivota; o Portal LivreSom atualizará esta matéria assim que a Prefeitura, a Defesa Civil ou o Corpo de Bombeiros confirmarem o desfecho.",
 "Antes da virada, o calor deste sábado (26) entrou para a história do Litoral Norte gaúcho. Segundo levantamento da MetSul Meteorologia, Torres registrou 39,4°C na estação do Instituto Nacional de Meteorologia (INMET), Morrinhos do Sul chegou a 39,6°C e Maquiné, a 39,5°C, entre as maiores máximas já observadas na região. Em Torres, a série de 1961 a 2020 tinha como maior temperatura 39,2°C, em 24 de janeiro de 1971; o recorde citado pela MetSul é de 41,4°C, no Natal de 2012. Com a chegada da frente fria, a temperatura caiu para a casa dos 23°C a 25°C.",
 "Serviço — onde: orla de Balneário Gaivota e demais praias do Litoral Sul e Norte; quando: tarde deste sábado (26), com alerta de rajadas de 66 a 89 km/h no Litoral Sul válido até as 15h50 e observação de temporais isolados até as 18h05, segundo a Defesa Civil de Santa Catarina; como se proteger: sair da faixa de areia e de áreas expostas durante o temporal, recolher objetos soltos, não se abrigar debaixo de árvores e não tocar em fiação caída. Emergências: Corpo de Bombeiros 193, Defesa Civil 199 e falta de energia na Celesc pelo 0800 048 0196, ligação gratuita.",
]
corpo = novos + list(art["corpo"])
corpo[-1] = ("Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de "
             "Santa Catarina, do INMET, do Sombrio Sincero e da MetSul Meteorologia. "
             "Narração: repórter do Portal LivreSom.")

subtitulo = ("Atualização das 15h: rajadas arrastam cadeiras e barracas e esvaziam a praia de "
             "Balneário Gaivota neste sábado (26); antes da frente fria, Torres registrou "
             "39,4°C, entre as maiores máximas da história do Litoral Norte, segundo a MetSul")
art.update({
 "subtitulo": subtitulo,
 "resumo": ("Rajadas de vento arrastaram cadeiras, barracas e toalhas e esvaziaram a praia de "
            "Balneário Gaivota no começo da tarde deste sábado (26); em Torres, a máxima de "
            "39,4°C ficou entre as maiores já registradas no Litoral Norte, segundo a MetSul"),
 "label": "Clima · Sombrio e Balneário Gaivota · 26/12, 05:00 · atualizado às 15:00",
 "fonte_nome": art["fonte_nome"] + ("; Sombrio Sincero (@sombriosincero), registro da orla de "
               "Balneário Gaivota de 26/12 às 14h14, crédito @canalcatarinense; MetSul "
               "Meteorologia, máximas históricas no Litoral Norte em 26/12/2026"),
 "fontes": art["fontes"] + [
   {"titulo": "Sombrio Sincero (@sombriosincero) — rajadas arrastam cadeiras e barracas na praia de Balneário Gaivota, crédito @canalcatarinense, 26/12/2026",
    "slug_curto": "TEMPO2026-19"},
   {"titulo": "MetSul Meteorologia — calor histórico no Litoral Norte: Torres 39,4°C neste sábado, 26/12/2026",
    "slug_curto": "TEMPO2026-20"}],
 "audio": audio, "corpo": corpo,
})

# fontes curtas oficiais (registra em fontes-links.json)
for curto, titulo, url in [
 ("TEMPO2026-19", art["fontes"][-2]["titulo"], "https://www.instagram.com/reel/Dha3KUYTq5T/"),
 ("TEMPO2026-20", art["fontes"][-1]["titulo"], "https://metsul.com/2026-12-26-calor-litoral-norte/")]:
    x = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", curto, titulo, url, slug],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte_curta", curto, x.returncode, x.stdout.strip()[:200], x.stderr.strip()[:200])
    assert x.returncode == 0

# ---- áudio novo v5: sino 3s + narração 1.15x, voz do Clima
mp3 = BASE / "audios" / audio
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    texto = texto.replace("Maikon", "Máikon")
    for a, b in [("39,4°C", "39 graus e 4 décimos"), ("39,6°C", "39 graus e 6 décimos"),
                 ("39,5°C", "39 graus e 5 décimos"), ("39,2°C", "39 graus e 2 décimos"),
                 ("41,4°C", "41 graus e 4 décimos"), ("0800 048 0196", "zero oitocentos, zero quarenta e oito, zero cento e noventa e seis"),
                 ("hr15:00", "às 15 horas"), ("hr14:00", "às 14 horas")]:
        texto = texto.replace(a, b)
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_CLIMA],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", audio, mp3.stat().st_size)

# ---- página: inserção cirúrgica (preserva blocos 14h/13h/12h e cards)
destino = BASE / "noticias" / f"{slug}.html"
pagina = destino.read_text(encoding="utf-8")
assert "hr15:00" not in pagina
CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

bloco = (
 cards("🌬️ Balneário Gaivota — rajadas na orla neste sábado (26)", [
  ("Praia esvaziada à tarde", "Cadeiras, barracas e toalhas arrastadas pelo vento na faixa de areia"),
  ("Registro às 14h14", "Vídeo do Sombrio Sincero, com crédito ao Canal Catarinense"),
  ("Sem feridos confirmados", "Até as 15h, sem confirmação oficial de feridos, danos ou interdição na orla"),
  ("Alerta até as 15h50", "Rajadas de 66 a 89 km/h no Litoral Sul, segundo a Defesa Civil de SC"),
 ]) +
 cards("🌡️ Torres — calor histórico antes da frente fria", [
  ("Torres: 39,4°C", "Estação do INMET; entre as maiores máximas da história do Litoral Norte"),
  ("Morrinhos do Sul: 39,6°C", "Maquiné: 39,5°C, segundo levantamento da MetSul Meteorologia"),
  ("Série 1961–2020: 39,2°C", "Maior marca anterior em Torres, em 24/01/1971; recorde de 41,4°C no Natal de 2012"),
  ("Virada à tarde", "Com a frente fria, temperatura caiu para 23°C a 25°C"),
 ]) +
 cards("☎️ Serviço — temporal e emergências", [
  ("Saia da faixa de areia", "Recolha objetos soltos e não se abrigue debaixo de árvores"),
  ("Bombeiros 193 · Defesa Civil 199", "Emergências durante o temporal deste sábado (26)"),
  ("Fiação caída: distância", "Nunca toque em fio caído ou rompido"),
  ("Falta de energia: Celesc", "0800 048 0196, ligação gratuita e atendimento 24 horas"),
 ]) +
 "\n        " + "\n        ".join(
   f"<p><strong>Atualização — 26/12/2026 hr15:00:</strong> {H.escape(novos[0].split(': ',1)[1])}</p>"
   if i == 0 else f"<p>{H.escape(p)}</p>" for i, p in enumerate(novos)) + "\n        ")
ancora = '<div class="artigo-corpo">\n        '
assert ancora in pagina
pagina = pagina.replace(ancora, ancora + bloco, 1)
pagina = pagina.replace(art["audio"].replace("-v5", "-v4"), audio)
pagina = pagina.replace('"dateModified": "2026-12-26T14:00:00-03:00"',
                        '"dateModified": "2026-12-26T15:00:00-03:00"', 1)
velho_sub = ("Atualização das 14h: vendaval esvazia a Praia dos Molhes, em Torres, e Defesa Civil "
             "de SC alerta para rajadas de 66 a 89 km/h no Litoral Sul até as 15h50, com temporais "
             "isolados até as 18h05 neste sábado (26)")
assert velho_sub in pagina
pagina = pagina.replace(velho_sub, subtitulo)
lis = "".join(
 f'<li><span class="pl-fonte-titulo">{H.escape(f["titulo"])}</span><br>'
 f'<a href="https://fonte.livresom.com/{f["slug_curto"]}" target="_blank" rel="nofollow noopener">'
 f'fonte.livresom.com/{f["slug_curto"]}</a></li>' for f in art["fontes"][-2:])
ancora_fontes = 'fonte.livresom.com/TEMPO2026-18</a></li></ul></section>'
assert ancora_fontes in pagina
pagina = pagina.replace(ancora_fontes, 'fonte.livresom.com/TEMPO2026-18</a></li>' + lis + '</ul></section>', 1)
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1 and audio in pagina
assert all(x in pagina for x in ("hr15:00", "hr14:00", "hr13:00", "hr12:00",
                                 "TEMPO2026-19", "TEMPO2026-20", "39,4°C", "Balneário Gaivota"))
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

# ---- catálogos locais (push reconcilia sobre a main vigente)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{audio}"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug])
subprocess.run(["python3", "tools/gerar-feed.py", "--limite", "50"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_freshness.py", "--prune-news-sitemap"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/fonte_curta.py", "validar"], cwd=BASE, check=True)
print("feed + municipal + sitemap-news + fonte_curta ok")
