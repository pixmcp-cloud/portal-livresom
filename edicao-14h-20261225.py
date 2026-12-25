#!/usr/bin/env python3
"""Edição 14h 25/12/2026 — MetSul: frente fria alivia calor a partir de domingo.
Mesma URL da matéria do tempo, capa mantida, áudio v37 voz Clima.
Fonte conferida na página da MetSul aberta em 25/12/2026 (publicado 11h40,
atualizado 13h01, Brasília)."""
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
fl["links"].setdefault("TEMPO2026-10", {
    "titulo": "MetSul Meteorologia — Frente fria que vai aliviar onda de calor no Sul tem data para chegar, 25/12/2026",
    "url": "https://metsul.com/2026-12-25-frente-fria-calor/",
    "materia": SLUG,
    "criado": "2026-12-25"})
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

tempo = next(d for d in dados if d["slug"] == SLUG)
titulo = "Frente fria chega no sábado e alivia o calor em Sombrio e Balneário Gaivota a partir de domingo, diz MetSul"
subtitulo = ("Análise da MetSul Meteorologia desta sexta (25), atualizada às 13h01: calor forte segue no Natal "
             "e no sábado (26), com instabilidade da tarde para a noite de sábado em Santa Catarina e "
             "temperaturas mais baixas no domingo (27); risco muito alto de calor extremo segue valendo hoje")
resumo = ("MetSul, 25/12: frente fria avança pelo Rio Grande do Sul no sábado (26), induz instabilidade da tarde "
          "para a noite em Santa Catarina e alivia o calor em Sombrio e Balneário Gaivota a partir de domingo (27)")
validade = ("⏳ Validade deste alerta: análise da MetSul Meteorologia publicada em 25/12/2026 às 11h40 e "
            "atualizada às 13h01 — calor forte nesta sexta (25) e no sábado (26), instabilidade localizada "
            "da tarde para a noite de sábado em Santa Catarina e alívio do calor a partir de domingo (27) e "
            "no começo da semana. Seguem valendo a atualização nº 228/2026 da Defesa Civil de Santa Catarina, "
            "das 11h30 de hoje, de risco muito alto de calor extremo nas áreas litorâneas, o aviso nº 229/2026, "
            "das 10h10, de temporais de sexta (25) a domingo (27), o aviso amarelo de tempestade do INMET hoje "
            "até as 23h59, incluindo Sombrio e Balneário Gaivota, e o aviso laranja do INMET no sábado (26). "
            "Depois de domingo (27), considere encerrado e confira a atualização mais recente.")
bloco = ("Atualização — 25/12/2026 hr14:00: a frente fria que vai encerrar a onda de calor no Sul chega no "
         "fim de semana, segundo a MetSul Meteorologia, em análise publicada às 11h40 e atualizada às 13h01 "
         "desta sexta-feira (25), dia de Natal. No começo do sábado (26), o sistema se intensifica entre o "
         "Uruguai, o Oeste e o Sul do Rio Grande do Sul e, no decorrer do dia, avança pelo estado gaúcho com "
         "chuva e temporais isolados, perdendo organização ao longo do caminho. A aproximação da frente deve "
         "induzir instabilidade localizada da tarde para a noite de sábado em Santa Catarina: com a atmosfera "
         "quente, nuvens carregadas isoladas podem gerar chuva localmente forte e temporais localizados, "
         "incluindo o Litoral Sul e a região da AMESC. Para Santa Catarina, a MetSul indica calor forte ainda "
         "neste Natal (25) e no sábado (26), com temperaturas mais baixas no decorrer do domingo (27) e queda "
         "no começo da semana na maior parte do interior catarinense — o alívio também alcança Sombrio e "
         "Balneário Gaivota, onde o risco muito alto de calor extremo da atualização nº 228/2026 da Defesa "
         "Civil de Santa Catarina, das 11h30 de hoje, segue valendo nesta sexta e no sábado, com pico de "
         "40°C a 43°C em áreas do Litoral. A MetSul lembra que frente fria no verão não significa frio: o "
         "sistema derruba a temperatura, mas o calor continua, e o calorão deve retornar na semana que vem. "
         "Serviço — onde: Santa Catarina, incluindo Sombrio, Balneário Gaivota e os municípios da AMESC; "
         "quando: instabilidade da tarde para a noite de sábado (26), alívio do calor no domingo (27) e no "
         "começo da semana; como o morador se protege: acompanhar os avisos da Defesa Civil e do INMET antes "
         "de pegar estrada ou ir à praia, manter a hidratação nas horas mais quentes e evitar exposição ao "
         "sol; emergência: Defesa Civil 199 e Bombeiros 193; falta de energia: Celesc pelo 0800 048 0196 ou "
         "pelo aplicativo. O Portal LivreSom atualiza esta matéria com os boletins de sábado e com o desfecho "
         "do fim de semana.")
if not any(p.startswith("Atualização — 25/12/2026 hr14:00") for p in tempo["corpo"]):
    tempo["corpo"][0] = validade
    tempo["corpo"].insert(1, bloco)
tempo["titulo"] = titulo; tempo["subtitulo"] = subtitulo; tempo["resumo"] = resumo
tempo["fonte_nome"] = ("MetSul Meteorologia, análise de 25/12 atualizada às 13h01; Defesa Civil de Santa "
                       "Catarina, atualização nº 228/2026 das 11h30 e aviso nº 229/2026 das 10h10; INMET, "
                       "avisos amarelo de hoje e laranja de sábado (26)")
tempo["label"] = "Tempo · Sombrio e AMESC · 25/12, 14:00"
if not any(f.get("slug_curto") == "TEMPO2026-10" for f in tempo.get("fontes", [])):
    tempo["fontes"] = [{"titulo": "MetSul Meteorologia — Frente fria que vai aliviar onda de calor no Sul, 25/12/2026",
                        "slug_curto": "TEMPO2026-10"}] + tempo.get("fontes", [])
tempo["audio"] = tempo["slug"] + "-v37.mp3"
tempo["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
dados.remove(tempo); dados.insert(1, tempo)
audio(tempo["audio"], titulo + ". " + validade + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom, com informações da MetSul Meteorologia, da Defesa Civil de Santa Catarina e do INMET. Narração: repórter do Portal LivreSom.",
      VOZ_CLIMA)

hp = BASE / "noticias" / f"{tempo['slug']}.html"
pagina = hp.read_text(encoding="utf-8")
if "25/12/2026 hr14:00" not in pagina:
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
    cards_html = cards("❄️ Frente fria no fim de semana — MetSul, 25/12 às 13h01", [
        ("🥵 Sexta (25) e sábado (26): calor forte", "Calor segue no Natal e no sábado em Santa Catarina, segundo a MetSul; risco muito alto no Litoral segue valendo"),
        ("⛈️ Sábado (26) à tarde e à noite: instabilidade", "Aproximação da frente pode gerar chuva localmente forte e temporais localizados em Santa Catarina"),
        ("🌡️ Domingo (27): alívio do calor", "Temperaturas mais baixas no decorrer de domingo e queda no começo da semana"),
        ("☀️ Frente fria não é frio no verão", "O sistema derruba a temperatura, mas o calor continua; calorão retorna na semana que vem, diz a MetSul"),
        ("📞 Emergência: 199 e 193", "Defesa Civil 199, Bombeiros 193; falta de energia na Celesc pelo 0800 048 0196"),
    ])
    pagina = re.sub(r'(<div class="artigo-corpo">\s*<p>).*?(</p>)',
                    lambda m: m.group(1) + H.escape(validade) + m.group(2) + cards_html + f"\n        <p>{H.escape(bloco)}</p>",
                    pagina, count=1, flags=re.S)
    pagina = re.sub(r'dateModified": "[^"]+"', 'dateModified": "2026-12-25T14:00:00-03:00"', pagina, count=1)
    pagina = pagina.replace("-v36.mp3", "-v37.mp3")
    fonte_li = ('<li><span class="pl-fonte-titulo">MetSul Meteorologia — Frente fria que vai aliviar onda de calor no Sul, 25/12/2026</span><br>'
                '<a href="https://fonte.livresom.com/TEMPO2026-10" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-10</a></li>')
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
