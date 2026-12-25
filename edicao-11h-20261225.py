#!/usr/bin/env python3
"""Edição 11h 25/12/2026 — aviso Defesa Civil SC nº 229/2026 (item 781).
Mesma URL da matéria da ventania/tempo (anti-duplicidade). Aviso elaborado
25/12 às 10h10, conferido na fonte primária: temporais sexta (25) a domingo
(27), risco ALTO áreas laranja / MODERADO amarelas; domingo chuva intensa,
alagamentos/enxurradas pontuais. Cor do Litoral Sul no mapa não afirmada
(texto oficial não a traz). Celesc: último recorte confirmado 10h30."""
import html as H, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
VOZ_CLIMA = "avocado_v2:vdc_5723"

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def cards(titulo, itens):
    c = f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
fl["links"].setdefault("TEMPO2026-08", {
    "titulo": "Defesa Civil SC — Temporais com fortes rajadas de vento e chuva pontualmente intensa entre sexta (25) e domingo (27), aviso nº 229/2026 de 25/12 às 10h10",
    "url": "https://defesacivil.sc.gov.br/temporais-com-fortes-rajadas-de-vento-e-chuva-pontualmente-intensa-entre-a-sexta-feira-25-e-domingo-27/",
    "materia": "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus",
    "criado": "2026-12-25"})
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

tempo = next(d for d in dados if d["slug"] == "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus")
titulo = "Natal na AMESC: Defesa Civil eleva risco de temporais no fim de semana; Sombrio tinha 148 sem luz às 10h30"
subtitulo = ("Aviso nº 229/2026 da Defesa Civil de Santa Catarina, das 10h10 desta sexta (25): temporais "
             "seguem até domingo (27), com risco de destelhamento, dano na rede elétrica e queda de "
             "árvores; no domingo, chuva intensa pode causar alagamentos pontuais")
resumo = ("Defesa Civil SC, aviso 229/2026 das 10h10 de 25/12: temporais de sexta (25) a domingo (27) em "
          "SC, risco alto nas áreas em laranja e moderado nas em amarelo; Sombrio tinha 148 unidades sem "
          "luz no painel Celesc das 10h30")
validade = ("⏳ Validade deste alerta: aviso nº 229/2026 da Defesa Civil de Santa Catarina, elaborado em "
            "25/12/2026 às 10h10, válido de sexta-feira (25) a domingo (27) — temporais com risco alto nas "
            "áreas em laranja do mapa e moderado nas áreas em amarelo; aviso amarelo de tempestade do "
            "INMET hoje até as 23h59, incluindo Sombrio e Balneário Gaivota, e aviso laranja no sábado "
            "(26); balanço de energia do painel Informa CELESC das 10h30 de hoje, recorte dinâmico da área "
            "de concessão. Depois de domingo (27), considere encerrado e confira a atualização mais recente.")
bloco = ("Atualização — 25/12/2026 hr11:00: os temporais de verão continuam em Santa Catarina nesta "
         "sexta-feira (25), dia de Natal, e ao longo do fim de semana, segundo o aviso nº 229/2026 da "
         "Secretaria da Proteção e Defesa Civil de Santa Catarina, elaborado às 10h10 de hoje pelos "
         "meteorologistas Fernando Rafael, Nicolle Reis e Eduardo Cho-Luck. Entre sexta (25) e sábado "
         "(26), o risco é alto nas áreas em laranja do mapa oficial e moderado nas áreas em amarelo para "
         "destelhamentos, danos na rede elétrica e queda de galhos e árvores. No domingo (27), aumentam "
         "as condições para chuvas intensas, com acumulados pontualmente mais elevados e risco alto nas "
         "áreas em laranja e moderado nas em amarelo para alagamentos e enxurradas pontuais. O aviso é "
         "mais forte que a previsão nº 359/2026 das 5h de hoje, que apontava risco baixo a moderado de "
         "temporais nesta sexta e moderado no sábado. Para Sombrio e Balneário Gaivota, segue valendo o "
         "aviso amarelo de tempestade do INMET até as 23h59 de hoje, com calor de até 35°C e temporal "
         "isolado à tarde, e o aviso laranja do INMET no sábado (26), com a chegada de uma frente fria. "
         "A Defesa Civil reforça a importância de acompanhar os boletins diários, porque os modelos de "
         "previsão mudam. Na energia, o último balanço confirmado da Celesc, das 10h30 de hoje, registrava "
         "148 unidades sem luz em Sombrio, 57 em Araranguá e 22 em Santa Rosa do Sul, somando 227 na "
         "regional Criciúma, com Balneário Gaivota e Balneário Arroio do Silva fora da lista de "
         "interrupções naquele recorte. Serviço — onde: Santa Catarina, com atenção redobrada em Sombrio, "
         "Balneário Gaivota e nos municípios da AMESC atingidos pela ventania da véspera; quando: sexta "
         "(25) a domingo (27); como o morador se protege: recolher objetos soltos do quintal e da sacada, "
         "não se abrigar sob árvores nem perto de fiação durante rajadas, evitar áreas alagadas no domingo "
         "e nunca se aproximar de fio caído; emergência: Defesa Civil 199 e Bombeiros 193; falta de "
         "energia: Celesc pelo 0800 048 0196 ou pelo aplicativo. O Portal LivreSom atualiza esta matéria "
         "com o próximo boletim da Defesa Civil e com o novo balanço da Celesc.")
if not any(p.startswith("Atualização — 25/12/2026 hr11:00") for p in tempo["corpo"]):
    tempo["corpo"][0] = validade
    tempo["corpo"].insert(1, bloco)
tempo["titulo"] = titulo; tempo["subtitulo"] = subtitulo; tempo["resumo"] = resumo
tempo["fonte_nome"] = ("Defesa Civil de Santa Catarina, aviso nº 229/2026 de 25/12 às 10h10; INMET, avisos "
                       "amarelo de hoje e laranja de sábado (26); Informa CELESC, painel das 10h30")
tempo["label"] = "Tempo · Sombrio e AMESC · 25/12, 11:00"
if not any(f.get("slug_curto") == "TEMPO2026-08" for f in tempo.get("fontes", [])):
    tempo["fontes"] = [{"titulo": "Defesa Civil SC — Temporais entre sexta (25) e domingo (27), aviso nº 229/2026 de 25/12 às 10h10",
                        "slug_curto": "TEMPO2026-08"}] + tempo.get("fontes", [])
tempo["audio"] = tempo["slug"] + "-v35.mp3"
tempo["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
dados.remove(tempo); dados.insert(1, tempo)
audio(tempo["audio"], titulo + ". " + validade + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET e da Celesc. Narração: repórter do Portal LivreSom.",
      VOZ_CLIMA)

hp = BASE / "noticias" / f"{tempo['slug']}.html"
pagina = hp.read_text(encoding="utf-8")
if "25/12/2026 hr11:00" not in pagina:
    pagina = re.sub(r"<title>.*?</title>", f"<title>{H.escape(titulo)} — Portal LivreSom</title>", pagina, count=1, flags=re.S)
    for prop in ("description", "og:description", "twitter:description"):
        pagina = re.sub(r'(<meta (?:name|property)="' + prop + r'" content=")[^"]*(")',
                        lambda m: m.group(1) + H.escape(resumo, quote=True) + m.group(2), pagina, count=1)
    for prop in ("og:title", "twitter:title"):
        pagina = re.sub(r'(<meta (?:name|property)="' + prop + r'" content=")[^"]*(")',
                        lambda m: m.group(1) + H.escape(titulo, quote=True) + m.group(2), pagina, count=1)
    pagina = re.sub(r'("headline": ")[^"]*(")', lambda m: m.group(1) + titulo + m.group(2), pagina, count=1)
    pagina = re.sub(r'("description": ")[^"]*(")', lambda m: m.group(1) + resumo + m.group(2), pagina, count=1)
    pagina = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + H.escape(titulo) + m.group(2), pagina, count=1, flags=re.S)
    pagina = re.sub(r'(<p class="artigo-subtitulo">).*?(</p>)', lambda m: m.group(1) + H.escape(subtitulo) + m.group(2), pagina, count=1, flags=re.S)
    cards_html = cards("⛈️ Temporais no Natal e no fim de semana — aviso 229/2026, das 10h10", [
        ("🔴 Sexta (25) e sábado (26): risco alto nas áreas em laranja", "Destelhamento, dano na rede elétrica e queda de galhos e árvores, segundo a Defesa Civil SC"),
        ("🟡 Áreas em amarelo: risco moderado", "Mesmos tipos de ocorrência, em menor intensidade, no mapa oficial do aviso"),
        ("🌧️ Domingo (27): chuva intensa", "Acumulados pontualmente elevados, com risco de alagamentos e enxurradas pontuais"),
        ("🟡 INMET hoje até 23h59: aviso amarelo", "Inclui Sombrio e Balneário Gaivota; calor de até 35°C e temporal isolado à tarde"),
        ("🟠 Sábado (26): aviso laranja do INMET", "Frente fria chega ao sul de Santa Catarina"),
        ("⚡ Energia às 10h30: Sombrio 148 sem luz", "Regional Criciúma soma 227; Gaivota fora da lista de interrupções da Celesc nesse recorte"),
        ("📞 Emergência: 199 e 193", "Defesa Civil 199, Bombeiros 193; falta de energia na Celesc pelo 0800 048 0196"),
    ])
    pagina = re.sub(r'(<div class="artigo-corpo">\s*<p>).*?(</p>)',
                    lambda m: m.group(1) + H.escape(validade) + m.group(2) + cards_html + f"\n        <p>{H.escape(bloco)}</p>",
                    pagina, count=1, flags=re.S)
    pagina = re.sub(r'dateModified": "[^"]+"', 'dateModified": "2026-12-25T11:00:00-03:00"', pagina, count=1)
    pagina = pagina.replace("-v34.mp3", "-v35.mp3")
    fonte_li = ('<li><span class="pl-fonte-titulo">Defesa Civil SC — Temporais entre sexta (25) e domingo (27), aviso nº 229/2026 de 25/12 às 10h10</span><br>'
                '<a href="https://fonte.livresom.com/TEMPO2026-08" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-08</a></li>')
    pagina = pagina.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + fonte_li, 1)
travas(pagina, tempo["slug"])
hp.write_text(pagina, encoding="utf-8")
print("pagina tempo", len(pagina))

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
mp3 = BASE / "audios" / tempo["audio"]
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[tempo["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{tempo['audio']}"}
print("home-audio", ha[tempo["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("OK")
