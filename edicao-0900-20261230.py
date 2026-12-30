#!/usr/bin/env python3
"""Edicao 09h 30/12/2026: coletor 1009 (Garota Verao Gaivota) e 1010 (Torres/Reveillon), mesmas URLs.
Item 1011 (Morro Grande) segue apurar, sem atualizar. Sem revarrer."""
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
assert len(dados) == 643, len(dados)

UPD_GAIVOTA = ("Atualização — 30/12/2026 hr09:00: a escolha da Garota Verão 2026/2027 é hoje, quarta-feira (30), "
 "a partir das 20h, em Balneário Gaivota, com acompanhamento ao vivo pelos canais da Gaiva TV e do Portal C1 no YouTube "
 "e pela Rádio 93 FM, segundo a Gaiva TV nesta manhã. O show da Banda Plano B depois da escolha segue confirmado. "
 "O local exato do desfile e a gratuidade para o público serão atualizados nesta matéria assim que a organização divulgar.")
UPD_TORRES = ("Atualização — 30/12/2026 hr09:00: a Prefeitura de Torres informou nesta manhã, em parceria com o Ministério Público "
 "e a Patrulha Ambiental da Brigada Militar (PATRAM), a distribuição gratuita de até 10 mil protetores auriculares de uso individual "
 "e o empréstimo gratuito de até 100 abafadores sonoros, em modelos infantis e adultos, para pessoas neurodivergentes no Réveillon. "
 "A retirada é na estrutura da Saúde, na Rua Almirante Barroso, esquina com a Avenida Beira-Mar, em frente ao quiosque da Baianinha. "
 "Para o empréstimo do abafador, é preciso apresentar documento com foto e devolver o equipamento ao final do evento. "
 "A Prefeitura pede uso consciente: retirar somente quem realmente precisar, para atender quem mais necessita.")

atualizadas = [
 dict(slug="balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv", upd=UPD_GAIVOTA,
      audio_novo="balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv-v3.mp3",
      subtitulo="Escolha é hoje, quarta-feira (30), a partir das 20h, ao vivo na Gaiva TV, no Portal C1 e na Rádio 93 FM; show da Banda Plano B depois e local a confirmar",
      resumo="Garota Verão em Balneário Gaivota é hoje (30) a partir das 20h, ao vivo na Gaiva TV, no Portal C1 e na Rádio 93 FM; Banda Plano B depois da escolha",
      cards_html=cards("👑 Garota Verão 93 FM — hoje em Balneário Gaivota",
        [("🕗 Hoje, a partir das 20h", ["Quarta-feira, 30 de dezembro", "Escolha da Garota Verão 2026/2027"]),
         ("📺 Onde assistir ao vivo", ["Gaiva TV e Portal C1 no YouTube", "Rádio 93 FM"]),
         ("🎸 Depois da escolha", ["Show da Banda Plano B", "Já confirmado"]),
         ("📍 Local", ["Balneário Gaivota", "Local exato a confirmar", "pela organização"])]),
      fontes=[{"titulo": "Gaiva TV — Garota Verão 93 FM hoje a partir das 20h em Balneário Gaivota, 30/12/2026",
               "slug_curto": "GAROTAVERAO2026-01",
               "url": "https://www.instagram.com/p/DhkdkM2zPQ3/"}],
      tts=("Atualização do Portal LivreSom. A escolha da Garota Verão dois mil e vinte e seis, dois mil e vinte e sete, é hoje, "
           "quarta-feira, dia trinta, a partir das vinte horas, em Balneário Gaivota, com acompanhamento ao vivo pelos canais da Gaiva TV "
           "e do Portal C1 no YouTube e pela Rádio noventa e três F M, segundo a Gaiva TV nesta manhã. O show da Banda Plano B depois da "
           "escolha segue confirmado. O local exato do desfile será atualizado na matéria assim que a organização divulgar. "
           "Narração: repórter do Portal LivreSom.")),
 dict(slug="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis", upd=UPD_TORRES,
      audio_novo="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis-v5.mp3",
      subtitulo="Até 10 mil protetores auriculares gratuitos e até 100 abafadores por empréstimo para pessoas neurodivergentes; retirada na estrutura da Saúde, na Rua Almirante Barroso esquina com a Avenida Beira-Mar",
      resumo="Réveillon de Torres: protetores auriculares gratuitos e abafadores por empréstimo para pessoas neurodivergentes, com retirada na Rua Almirante Barroso esquina com a Beira-Mar",
      cards_html=cards("🎧 Réveillon de Torres — protetores e abafadores gratuitos",
        [("🎧 Protetores auriculares", ["Distribuição gratuita", "Até 10 mil unidades", "Uso individual"]),
         ("🧩 Abafadores sonoros", ["Empréstimo gratuito", "Até 100 unidades", "Modelos infantis e adultos",
           "Para pessoas neurodivergentes"]),
         ("📍 Onde retirar", ["Estrutura da Saúde", "Rua Almirante Barroso esquina", "com a Avenida Beira-Mar",
           "Em frente ao quiosque da Baianinha"]),
         ("🪪 Para o empréstimo", ["Documento com foto", "Devolver o equipamento", "ao final do evento"])]),
      fontes=[{"titulo": "Prefeitura de Torres — protetores auriculares e abafadores gratuitos no Réveillon, 30/12/2026",
               "slug_curto": "REVEILLON2026-08",
               "url": "https://www.instagram.com/reel/DhkgPqxtSZ7/"}],
      tts=("Atualização do Portal LivreSom. A Prefeitura de Torres informou nesta manhã, em parceria com o Ministério Público e a "
           "Patrulha Ambiental da Brigada Militar, a P A T R A M, a distribuição gratuita de até dez mil protetores auriculares de uso "
           "individual e o empréstimo gratuito de até cem abafadores sonoros, em modelos infantis e adultos, para pessoas "
           "neurodivergentes no Réveillon. A retirada é na estrutura da Saúde, na Rua Almirante Barroso, esquina com a Avenida "
           "Beira-Mar, em frente ao quiosque da Baianinha. Para o empréstimo do abafador, é preciso apresentar documento com foto e "
           "devolver o equipamento ao final do evento. Narração: repórter do Portal LivreSom.")),
]

for u in atualizadas:
    item = next(d for d in dados if d["slug"] == u["slug"])
    assert u["upd"][:40] not in " ".join(item["corpo"]), u["slug"]
    item["corpo"] = [u["upd"]] + item["corpo"]
    item["subtitulo"] = u["subtitulo"]; item["resumo"] = u["resumo"]
    item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 09:00 de 30/12", item["label"])
    if "atualizado às 09:00 de 30/12" not in item["label"]:
        item["label"] = item["label"] + " · atualizado às 09:00 de 30/12"
    audio_antigo = item["audio"]; item["audio"] = u["audio_novo"]
    for f in u["fontes"]:
        if f["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
            item.setdefault("fontes", []).append({"titulo": f["titulo"], "slug_curto": f["slug_curto"]})
    audio(u["audio_novo"], u["tts"], "avocado_v2:vdc_5723_pt_br_2324b424")
    p = BASE / "noticias" / (u["slug"] + ".html"); h = p.read_text(encoding="utf-8")
    if u["upd"][:40] in h:
        travas(h); print("html ja atualizado", u["slug"]); continue
    h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T09:00:00-03:00"', h, count=1)
    assert audio_antigo in h, audio_antigo
    h = h.replace("/audios/" + audio_antigo, "/audios/" + u["audio_novo"])
    ancora = '<div class="artigo-corpo">'
    assert ancora in h
    h = h.replace(ancora, ancora + "\n        " + u["cards_html"] + f"<p>{u['upd']}</p>", 1)
    for f in u["fontes"]:
        li = (f'<li><span class="pl-fonte-titulo">{f["titulo"]}</span><br>'
              f'<a href="https://fonte.livresom.com/{f["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{f["slug_curto"]}</a></li>')
        if "</ul></section>" in h:
            h = h.replace("</ul></section>", li + "</ul></section>", 1)
        else:
            bloco = ('<style>.pl-fontes{margin:22px 0 6px;padding:14px 16px;border:1px solid #c3ced8;border-radius:14px}'
                     '.pl-fontes-titulo{font-size:1.05rem;margin:0 0 8px}.pl-fontes-lista{margin:0;padding-left:18px}'
                     '.pl-fontes-lista li{margin:6px 0}.pl-fontes-lista a{word-break:break-all}</style>'
                     f'<section class="pl-fontes" aria-label="Fontes"><h2 class="pl-fontes-titulo">Fontes</h2>'
                     f'<ul class="pl-fontes-lista">{li}</ul></section>')
            ancora_fim = "<p>Por Maikon Cristian — Portal LivreSom, com informações do Garota Verão 93 FM e da Gaiva TV. Narração: repórter do Portal LivreSom.</p>\n        </div>"
            assert ancora_fim in h
            h = h.replace(ancora_fim, ancora_fim.replace("\n        </div>", "") + "\n    " + bloco + "\n        </div>", 1)
    travas(h)
    p.write_text(h, encoding="utf-8")
    print("atualizada", u["slug"], item["label"])

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for u in atualizadas:
    mp3 = BASE / "audios" / u["audio_novo"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    ha[u["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{u['audio_novo']}"}
    vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print("home-audio", u["slug"], ha[u["slug"]],
          [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for u in atualizadas:
    for f in u["fontes"]:
        r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"],
                            f["url"], u["slug"]], cwd=BASE, capture_output=True, text=True)
        print("fonte", f["slug_curto"], r.stdout, r.stderr); assert r.returncode == 0

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
for u in atualizadas:
    sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + u["slug"] + r'\.html</loc>\s*<lastmod>)[^<]+',
                r'\g<1>2026-12-30', sm)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("catalogo", len(dados), dados[0]["slug"])
print("OK edicao 09h")
