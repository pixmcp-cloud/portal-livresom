#!/usr/bin/env python3
"""Edição 12h 25/12/2026 — Defesa Civil SC atualização nº 228/2026 (11h30).
Onda de calor com temperaturas extremas até sábado (26); risco MUITO ALTO nas
áreas litorâneas (Sombrio e Balneário Gaivota). Mesma URL da matéria do tempo
(anti-duplicidade), capa mantida, áudio v36 voz Clima. Números conferidos na
página oficial aberta em 25/12/2026."""
import html as H, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
VOZ_CLIMA = "avocado_v2:vdc_5723"
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    tts = (texto.replace("Maikon", "Máikon").replace("INMET", "I N M E T")
           .replace("AMESC", "A M E S C").replace("CELESC", "Celesc"))
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=tts, capture_output=True, text=True, timeout=900)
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
fl["links"].setdefault("TEMPO2026-09", {
    "titulo": "Defesa Civil SC — Onda de calor com temperaturas extremas persiste até o sábado (26), atualização nº 228/2026 de 25/12 às 11h30",
    "url": "https://defesacivil.sc.gov.br/atualizacao-onda-de-calor-com-temperaturas-extremas-persiste-ate-o-sabado-26/",
    "materia": SLUG,
    "criado": "2026-12-25"})
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

tempo = next(d for d in dados if d["slug"] == SLUG)
titulo = "Sombrio e Balneário Gaivota sob risco muito alto de calor extremo; sábado pode passar de 40°C no Litoral"
subtitulo = ("Atualização nº 228/2026 da Defesa Civil de Santa Catarina, das 11h30 desta sexta (25): "
             "onda de calor persiste até sábado (26), com máximas de 36°C a 39°C podendo superar 41°C "
             "no Litoral e pico de 40°C a 43°C no sábado; temporais seguem no fim de semana")
resumo = ("Defesa Civil SC, atualização 228/2026 das 11h30 de 25/12: risco muito alto de calor extremo "
          "nas áreas litorâneas, incluindo Sombrio e Balneário Gaivota; máximas de 36°C a 39°C podendo "
          "passar de 41°C e pico de 40°C a 43°C no sábado (26)")
validade = ("⏳ Validade deste alerta: atualização nº 228/2026 da Defesa Civil de Santa Catarina, elaborada "
            "em 25/12/2026 às 11h30 — onda de calor com temperaturas extremas de sexta-feira (25) a sábado "
            "(26), risco muito alto nas áreas litorâneas e no Baixo e Médio Vale do Itajaí; segue valendo o "
            "aviso nº 229/2026, das 10h10 de hoje, de temporais de sexta (25) a domingo (27), o aviso "
            "amarelo de tempestade do INMET hoje até as 23h59, incluindo Sombrio e Balneário Gaivota, e o "
            "aviso laranja do INMET no sábado (26); balanço de energia do painel Informa CELESC das 10h30 "
            "de hoje, recorte dinâmico da área de concessão. A partir de domingo (27), a frente fria baixa "
            "as temperaturas; depois disso, considere encerrado e confira a atualização mais recente.")
bloco = ("Atualização — 25/12/2026 hr12:00: a onda de calor com temperaturas extremas persiste em Santa "
         "Catarina nesta sexta-feira (25), dia de Natal, e até o sábado (26), segundo a atualização "
         "nº 228/2026 da Secretaria da Proteção e Defesa Civil de Santa Catarina, elaborada às 11h30 de "
         "hoje pelos meteorologistas Eduardo Cho-Luck e Nicolle Reis. O risco para ocorrências associadas "
         "às temperaturas extremas e ao desconforto térmico é muito alto nas áreas litorâneas e no Baixo e "
         "Médio Vale do Itajaí — faixa que inclui Sombrio e Balneário Gaivota —, alto em parte do "
         "Meio-Oeste, nos Planaltos e no Alto Vale do Itajaí e moderado no Extremo-Oeste, no Oeste e em "
         "parte do Meio-Oeste. As noites e madrugadas seguem abafadas, com mínimas entre 25°C e 28°C no "
         "Litoral. Ao longo do dia, com o predomínio do sol, as máximas ficam entre 36°C e 39°C, podendo "
         "superar os 40°C e, pontualmente, ultrapassar os 41°C, sobretudo no Litoral, onde a umidade "
         "relativa do ar mais elevada aumenta o desconforto térmico. O pico da onda de calor acontece no "
         "sábado (26), com temperaturas entre 40°C e 43°C em áreas do Litoral. A partir de domingo (27), "
         "com o avanço de uma frente fria vinda do Rio Grande do Sul, as temperaturas baixam em todo o "
         "estado e os termômetros ficam por volta dos 30°C. O calor extremo se soma aos temporais do fim "
         "de semana do aviso nº 229/2026, das 10h10 de hoje, e ao aviso amarelo de tempestade do INMET "
         "até as 23h59 de hoje em Sombrio e Balneário Gaivota, com aviso laranja no sábado (26). A Defesa "
         "Civil recomenda permanecer, sempre que possível, em ambientes frescos e ventilados, com "
         "temperaturas inferiores a 32°C, manter a hidratação consumindo água regularmente mesmo sem "
         "sentir sede, evitar bebidas alcoólicas, reduzir a exposição direta ao sol e usar roupas leves, "
         "folgadas e de cores claras. O calor persistente pode causar desidratação, insolação e mal-estar, "
         "principalmente em crianças, idosos, gestantes, animais, pessoas com doenças crônicas e "
         "trabalhadores expostos ao sol; nunca deixe crianças ou animais sozinhos dentro de veículos, "
         "mesmo por curtos períodos. Na energia, o último balanço confirmado da Celesc, das 10h30 de hoje, "
         "registrava 148 unidades sem luz em Sombrio e 227 na regional Criciúma, com Balneário Gaivota "
         "fora da lista de interrupções naquele recorte. Serviço — onde: áreas litorâneas de Santa "
         "Catarina, com atenção redobrada em Sombrio, Balneário Gaivota e nos municípios da AMESC; "
         "quando: sexta (25) e sábado (26), com alívio a partir de domingo (27); como o morador se "
         "protege: hidratação constante, sombra e ambiente ventilado nas horas mais quentes, atenção a "
         "crianças, idosos e pessoas com doenças crônicas; emergência: Defesa Civil 199 e Bombeiros 193; "
         "falta de energia: Celesc pelo 0800 048 0196 ou pelo aplicativo. O Portal LivreSom atualiza "
         "esta matéria com o próximo boletim da Defesa Civil e com o novo balanço da Celesc.")
if not any(p.startswith("Atualização — 25/12/2026 hr12:00") for p in tempo["corpo"]):
    tempo["corpo"][0] = validade
    tempo["corpo"].insert(1, bloco)
tempo["titulo"] = titulo; tempo["subtitulo"] = subtitulo; tempo["resumo"] = resumo
tempo["fonte_nome"] = ("Defesa Civil de Santa Catarina, atualização nº 228/2026 de 25/12 às 11h30 e aviso "
                       "nº 229/2026 das 10h10; INMET, avisos amarelo de hoje e laranja de sábado (26); "
                       "Informa CELESC, painel das 10h30")
tempo["label"] = "Tempo · Sombrio e AMESC · 25/12, 12:00"
if not any(f.get("slug_curto") == "TEMPO2026-09" for f in tempo.get("fontes", [])):
    tempo["fontes"] = [{"titulo": "Defesa Civil SC — Onda de calor com temperaturas extremas até o sábado (26), atualização nº 228/2026 de 25/12 às 11h30",
                        "slug_curto": "TEMPO2026-09"}] + tempo.get("fontes", [])
tempo["audio"] = tempo["slug"] + "-v36.mp3"
tempo["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
dados.remove(tempo); dados.insert(1, tempo)
audio(tempo["audio"], titulo + ". " + validade + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET e da Celesc. Narração: repórter do Portal LivreSom.",
      VOZ_CLIMA)

hp = BASE / "noticias" / f"{tempo['slug']}.html"
pagina = hp.read_text(encoding="utf-8")
if "25/12/2026 hr12:00" not in pagina:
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
    cards_html = cards("🌡️ Calor extremo no Litoral — atualização 228/2026, das 11h30", [
        ("🔴 Risco muito alto no Litoral", "Sombrio e Balneário Gaivota na faixa de risco muito alto para calor extremo e desconforto térmico, segundo a Defesa Civil SC"),
        ("🌡️ Sexta (25): máximas de 36°C a 39°C", "Podendo superar 40°C e, pontualmente, ultrapassar 41°C, sobretudo no Litoral"),
        ("🥵 Sábado (26): pico de 40°C a 43°C", "Pico da onda de calor em áreas do Litoral, segundo a atualização das 11h30"),
        ("🌙 Noites abafadas: mínimas de 25°C a 28°C", "Madrugadas quentes no Litoral nesta sexta (25) e no sábado (26)"),
        ("❄️ Domingo (27): frente fria alivia", "Frente fria vinda do Rio Grande do Sul baixa as temperaturas para cerca de 30°C"),
        ("💧 Proteção: água e sombra", "Hidratação mesmo sem sede, ambiente ventilado abaixo de 32°C e atenção a crianças, idosos e gestantes"),
        ("⛈️ Temporais seguem no fim de semana", "Aviso 229/2026 da Defesa Civil e aviso amarelo do INMET hoje até 23h59; laranja no sábado (26)"),
        ("📞 Emergência: 199 e 193", "Defesa Civil 199, Bombeiros 193; falta de energia na Celesc pelo 0800 048 0196"),
    ])
    pagina = re.sub(r'(<div class="artigo-corpo">\s*<p>).*?(</p>)',
                    lambda m: m.group(1) + H.escape(validade) + m.group(2) + cards_html + f"\n        <p>{H.escape(bloco)}</p>",
                    pagina, count=1, flags=re.S)
    pagina = re.sub(r'dateModified": "[^"]+"', 'dateModified": "2026-12-25T12:00:00-03:00"', pagina, count=1)
    pagina = pagina.replace("-v35.mp3", "-v36.mp3")
    fonte_li = ('<li><span class="pl-fonte-titulo">Defesa Civil SC — Onda de calor com temperaturas extremas até o sábado (26), atualização nº 228/2026 de 25/12 às 11h30</span><br>'
                '<a href="https://fonte.livresom.com/TEMPO2026-09" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-09</a></li>')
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
