#!/usr/bin/env python3
"""Edicao 21h 29/12/2026: coletor 990+991 (Torres/Reveillon) e 994 (Arroio 31 anos), mesmas URLs.
Item 993 (Gaivota) ja atualizado as 20h50 por reportagem de campo, nao duplicar."""
import json, re, subprocess
from datetime import datetime, timedelta, timezone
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
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):  # Jorge Luiz Freitas = prefeito do Arroio, legitimo
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 637, len(dados)

UPD_TORRES = ("Atualização — 29/12 às 21h: a estrutura do Réveillon de Torres, na Praia Grande, passou nesta terça-feira (29) por pré-checagem da Prefeitura, "
 "com o secretário de Turismo, Gabriel de Mello, o secretário de Planejamento e Participação Cidadã, Rubem Enedir Machado Silveira, e a diretora de Captação de Recursos e Projetos, "
 "Giane Farias, conferindo os pontos da montagem e os ajustes finais de estrutura, organização e segurança para as duas noites de festa, quarta-feira (30) e quinta-feira (31). "
 "Também nesta terça, as secretarias de Turismo e de Planejamento receberam o tenente Telles e a equipe da Patrulha Ambiental da Brigada Militar (PATRAM) para a vistoria técnica "
 "do espetáculo pirotécnico: foram confirmados o local de instalação dos fogos e a medição da distância do ponto de instalação para a aferição dos decibéis, conforme a lei municipal, "
 "com limite de 100 decibéis a 100 metros no espetáculo oficial. A Prefeitura reforçou que fogos com estampido são proibidos para particulares em todo o município. "
 "A programação das duas noites e os bloqueios de trânsito já publicados nesta matéria seguem valendo.")
UPD_ARROIO = ("Atualização — 29/12 às 21h: a noite de aniversário de 31 anos de Balneário Arroio do Silva começou nesta terça-feira (29) no palco principal da Praça Central, "
 "com o cantor Ruan Machado abrindo a programação, segundo a Prefeitura. Às 20h19, a Prefeitura anunciou que a abertura oficial das comemorações estava para começar, "
 "seguida do show nacional da banda Ira!, já publicado nesta matéria. A festa é gratuita.")

atualizadas = [
 dict(slug="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis", upd=UPD_TORRES,
      audio_novo="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis-v4.mp3",
      subtitulo="Estrutura na Praia Grande passou por pré-checagem da Prefeitura nesta terça (29) e fogos foram vistoriados com a PATRAM, com limite de 100 decibéis a 100 metros; festas quarta (30) e quinta (31)",
      resumo="Torres: estrutura do Réveillon na Praia Grande pré-checada e fogos vistoriados com a PATRAM nesta terça (29); limite de 100 decibéis e proibição de fogos com estampido para particulares",
      cards_html=cards("🎆 Réveillon de Torres — vistorias desta terça-feira (29)",
        [("🔍 Estrutura", ["Pré-checagem na Praia Grande", "Ajustes finais de estrutura,", "organização e segurança"]),
         ("🎇 Fogos vistoriados", ["Prefeitura e PATRAM", "Local de instalação confirmado", "Medição de distância p/ decibéis"]),
         ("🔇 Limite oficial", ["100 decibéis a 100 metros", "Fogos com estampido proibidos", "para particulares no município"]),
         ("📅 Festas", ["Quarta-feira (30) e quinta (31)", "Praia Grande, à beira-mar", "Programação e bloqueios abaixo"])]),
      fontes=[{"titulo": "Prefeitura de Torres — pré-checagem da estrutura do Réveillon na Praia Grande, 29/12/2026",
               "slug_curto": "REVEILLON2026-06",
               "url": "https://www.instagram.com/p/Dhi_icop-ez/"},
              {"titulo": "Prefeitura de Torres — vistoria técnica dos fogos do Réveillon com a PATRAM, 29/12/2026",
               "slug_curto": "REVEILLON2026-07",
               "url": "https://www.instagram.com/p/DhjC-H2QqUM/"}],
      tts=("Atualização do Portal LivreSom. A estrutura do Réveillon de Torres, na Praia Grande, passou nesta terça-feira, dia vinte e nove, por pré-checagem da Prefeitura, "
           "com ajustes finais de estrutura, organização e segurança para as duas noites de festa, quarta-feira, dia trinta, e quinta-feira, dia trinta e um. "
           "Também nesta terça, a Prefeitura recebeu o tenente Telles e a equipe da Patrulha Ambiental da Brigada Militar, a P A T R A M, para a vistoria técnica dos fogos da virada: "
           "foram confirmados o local de instalação e a medição da distância para a aferição dos decibéis, com limite de cem decibéis a cem metros no espetáculo oficial. "
           "Fogos com estampido são proibidos para particulares em todo o município. Narração: repórter do Portal LivreSom.")),
 dict(slug="balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central", upd=UPD_ARROIO,
      audio_novo="balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central-v2.mp3",
      subtitulo="Ruan Machado abriu a noite desta terça (29) no palco principal; abertura oficial anunciada às 20h19, seguida do show nacional do Ira!, gratuito",
      resumo="Balneário Arroio do Silva 31 anos: Ruan Machado abriu a noite desta terça (29) e abertura oficial precede o show do Ira! na Praça Central",
      cards_html=cards("🎂 31 anos do Arroio — a noite desta terça-feira (29)",
        [("🎤 Abertura da noite", ["Ruan Machado no palco principal", "Praça Central"]),
         ("🎉 Abertura oficial", ["Anunciada às 20h19", "pela Prefeitura"]),
         ("🎸 Show nacional", ["Banda Ira!", "Logo após a abertura oficial"]),
         ("🎟️ Entrada", ["Gratuita", "Programação completa abaixo"])]),
      fontes=[{"titulo": "Prefeitura de Balneário Arroio do Silva — noite dos 31 anos: Ruan Machado e abertura oficial, 29/12/2026",
               "slug_curto": "ARROIO31ANOS2026-02",
               "url": "https://www.instagram.com/prefeituradoarroio/"}],
      tts=("Atualização do Portal LivreSom. A noite de aniversário de trinta e um anos de Balneário Arroio do Silva começou nesta terça-feira, dia vinte e nove, "
           "no palco principal da Praça Central, com o cantor Ruan Machado abrindo a programação, segundo a Prefeitura. "
           "Às vinte horas e dezenove minutos, a Prefeitura anunciou que a abertura oficial das comemorações estava para começar, seguida do show nacional da banda Ira. "
           "A festa é gratuita. Narração: repórter do Portal LivreSom.")),
]

for u in atualizadas:
    item = next(d for d in dados if d["slug"] == u["slug"])
    assert u["upd"][:40] not in " ".join(item["corpo"]), u["slug"]
    item["corpo"] = [u["upd"]] + item["corpo"]
    item["subtitulo"] = u["subtitulo"]; item["resumo"] = u["resumo"]
    item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 21:00 de 29/12", item["label"])
    if "atualizado às 21:00 de 29/12" not in item["label"]:
        item["label"] = item["label"] + " · atualizado às 21:00 de 29/12"
    audio_antigo = item["audio"]; item["audio"] = u["audio_novo"]
    for f in u["fontes"]:
        if f["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
            item.setdefault("fontes", []).append({"titulo": f["titulo"], "slug_curto": f["slug_curto"]})
    audio(u["audio_novo"], u["tts"], "avocado_v2:vdc_5723_pt_br_2324b424")
    p = BASE / "noticias" / (u["slug"] + ".html"); h = p.read_text(encoding="utf-8")
    if u["upd"][:40] in h:
        travas(h); print("html ja atualizado", u["slug"]); continue
    h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-29T21:00:00-03:00"', h, count=1)
    assert audio_antigo in h, audio_antigo
    h = h.replace("/audios/" + audio_antigo, "/audios/" + u["audio_novo"])
    ancora = '<div class="artigo-corpo">'
    assert ancora in h
    h = h.replace(ancora, ancora + "\n        " + u["cards_html"] + f"<p>{u['upd']}</p>", 1)
    assert "</ul></section>" in h
    for f in u["fontes"]:
        h = h.replace("</ul></section>",
            f'<li><span class="pl-fonte-titulo">{f["titulo"]}</span><br>'
            f'<a href="https://fonte.livresom.com/{f["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{f["slug_curto"]}</a></li></ul></section>', 1)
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
                r'\g<1>2026-12-29', sm)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("catalogo", len(dados), dados[0]["slug"])
print("OK edicao 21h")
