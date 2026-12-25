#!/usr/bin/env python3
"""Atualização urgente 25/12/2026 10h30 — balanço Informa CELESC (item 778).
Mesma URL da matéria da ventania/tempo (anti-duplicidade) + Bom Dia AMESC
25/12 atualizado. Recorte conferido ao vivo no painel às 10h30: regional
Criciúma 227 acidentais (Sombrio 148, Araranguá 57, Santa Rosa do Sul 22);
SC 3.044 sem energia (3.037 acidentais, 7 programadas, 99,92% normal).
Gaivota e Arroio do Silva fora da lista de municípios com interrupção."""
import html as H, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
VOZES = {"servico": "avocado_v2:vdc_5723_pt_br_2324b424", "clima": "avocado_v2:vdc_5723"}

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

# ---------- infográfico regenerado com o recorte das 10h30 ----------
CAPA = "energia-celesc-sombrio-148-regional-227-natal-20261225-1030"
def infografico():
    webp = BASE / "images" / f"{CAPA}.webp"; og = BASE / "images" / f"{CAPA}-og.jpg"
    if webp.exists() and og.exists():
        print("infografico existe"); return
    im = Image.new("RGB", (1400, 800), (4, 26, 46)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1400, 14], fill=(255, 190, 40))
    FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    def f(p, s): return ImageFont.truetype(p, s)
    d.text((60, 42), "PORTAL LIVRESOM   •   ENERGIA NA AMESC", font=f(FB, 30), fill=(255, 190, 40))
    d.text((60, 92), "Natal ainda sem luz em parte da região", font=f(FB, 54), fill=(255, 255, 255))
    d.text((60, 162), "Painel CELESC • 25 de dezembro de 2026, 10h30", font=f(FR, 32), fill=(170, 205, 235))
    d.rounded_rectangle([60, 228, 500, 628], 24, fill=(10, 48, 80))
    d.rounded_rectangle([540, 228, 1340, 628], 24, fill=(10, 48, 80))
    d.text((92, 256), "REGIONAL CRICIÚMA", font=f(FB, 27), fill=(170, 205, 235))
    d.text((92, 300), "227", font=f(FB, 150), fill=(255, 190, 40))
    d.text((92, 470), "unidades sem energia", font=f(FB, 32), fill=(255, 255, 255))
    d.text((92, 516), "Todas por interrupções\nacidentais", font=f(FR, 28), fill=(200, 220, 240))
    d.text((92, 592), "3 municípios listados", font=f(FB, 27), fill=(255, 255, 255))
    d.text((580, 256), "UNIDADES AFETADAS POR MUNICÍPIO", font=f(FB, 27), fill=(170, 205, 235))
    linhas = [("Sombrio", 148), ("Araranguá", 57), ("Santa Rosa do Sul", 22)]
    y = 322
    for nome, n in linhas:
        d.text((580, y), nome, font=f(FB, 32), fill=(255, 255, 255))
        t = str(n); bb = d.textbbox((0, 0), t, font=f(FB, 32))
        d.text((1300 - (bb[2] - bb[0]), y), t, font=f(FB, 32), fill=(255, 190, 40))
        d.rounded_rectangle([580, y + 46, 1300, y + 62], 8, fill=(40, 80, 115))
        d.rounded_rectangle([580, y + 46, 580 + int(720 * n / 148), y + 62], 8, fill=(255, 190, 40))
        y += 104
    d.text((60, 656), "Sombrio: Raizeira 80 • Maracanã 47 • Morro da Canoa 17 • Inferninho 4",
           font=f(FB, 29), fill=(255, 255, 255))
    d.text((60, 702), "Gaivota e Arroio do Silva não apareciam com interrupções na tabela da Celesc.",
           font=f(FR, 27), fill=(200, 220, 240))
    d.text((60, 744), "Fonte: Informa CELESC — celgeoweb.celesc.com.br/desktop.html • Recorte da área de concessão.",
           font=f(FR, 23), fill=(150, 180, 210))
    for q in (82, 76, 70, 64, 58):
        im.save(webp, "WEBP", quality=q, method=6)
        if webp.stat().st_size <= 140000: break
    im.crop((100, 85, 1300, 715)).save(og, "JPEG", quality=86, optimize=True)
    print("infografico", webp.stat().st_size, og.stat().st_size)
infografico()

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
fl["links"].setdefault("CELESC2026-02", {
    "titulo": "Informa CELESC — painel de interrupções, visão geral de 25/12/2026 às 10h30",
    "url": "https://celgeoweb.celesc.com.br/desktop.html",
    "materia": "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus",
    "criado": "2026-12-25"})
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---------- matéria da ventania/tempo: mesma URL ----------
tempo = next(d for d in dados if d["slug"] == "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus")
titulo = "Natal: Celesc registra 148 unidades sem luz em Sombrio; regional Criciúma soma 227 às 10h30"
subtitulo = ("Painel Informa CELESC das 10h30 desta sexta (25): Raizeira concentra 80 das 148 unidades "
             "de Sombrio; Balneário Gaivota e Balneário Arroio do Silva não aparecem com interrupções "
             "na regional; Natal segue com sol, calor de até 35°C e temporal isolado à tarde")
resumo = ("Celesc, painel das 10h30 de 25/12: Sombrio tem 148 unidades sem luz (Raizeira 80, Maracanã 47, "
          "Morro da Canoa 17, Inferninho 4), Araranguá 57 e Santa Rosa do Sul 22; regional Criciúma soma 227")
validade = ("⏳ Validade deste alerta: balanço de energia do painel Informa CELESC, visão geral de "
            "25/12/2026 às 10h30 — painel informativo e dinâmico, válido para aquele recorte na área de "
            "concessão da Celesc; Natal (25) com sol, calor de até 35°C e temporais isolados à tarde, "
            "segundo a Defesa Civil de Santa Catarina (previsão nº 359/2026, de 25/12 às 5h), e aviso "
            "amarelo de tempestade do INMET hoje até as 23h59, incluindo Sombrio e Balneário Gaivota; "
            "frente fria no sábado (26), com aviso laranja do INMET das 0h às 23h59. Depois disso, "
            "considere encerrado e confira a atualização mais recente.")
bloco = ("Atualização — 25/12/2026 hr10:30: a Celesc registrava 148 unidades consumidoras sem energia em "
         "Sombrio na manhã desta sexta-feira (25), dia de Natal, segundo o painel oficial Informa CELESC, "
         "visão geral das 10h30. Em Sombrio, as interrupções se concentravam na Raizeira, com 80 unidades, "
         "seguida por Maracanã, com 47, Morro da Canoa, com 17, e Inferninho, com 4. A regional Criciúma "
         "somava 227 unidades com interrupções, todas acidentais e nenhuma programada: além das 148 de "
         "Sombrio, eram 57 em Araranguá (Coloninha 47 e Sanga da Areia - AGA 10) e 22 em Santa Rosa do Sul "
         "(Barro Preto 13 e Sanga da Areia 9) — os três municípios fecham exatamente o total da regional. "
         "Balneário Gaivota e Balneário Arroio do Silva não apareciam na lista de municípios com "
         "interrupção da regional nesse recorte, depois da ventania da véspera de Natal que deixou bairros "
         "da Gaivota sem luz. O painel é informativo e dinâmico e cobre a área de concessão da Celesc: o "
         "recorte mostra a melhora do fornecimento, mas não prova a hora exata do retorno em cada endereço "
         "nem garante o fornecimento de cooperativas ou de todos os imóveis. Na tarde de ontem (24), o "
         "balanço divulgado era de cerca de 3,6 mil unidades sem energia em Santa Rosa do Sul, Balneário "
         "Gaivota e Balneário Arroio do Silva. Em toda Santa Catarina, a Celesc mostrava às 10h30 um total "
         "de 3.044 unidades sem energia, sendo 3.037 por desligamentos acidentais e 7 programados, com "
         "99,92% das unidades com fornecimento normal. Serviço — onde: Sombrio, Araranguá e Santa Rosa do "
         "Sul; quando: recorte das 10h30 desta sexta (25); como o morador registra falta de energia: "
         "Celesc pelo 0800 048 0196 ou pelo aplicativo da companhia, sem nunca se aproximar de fio caído ou "
         "rompido; emergência: Bombeiros 193 e Defesa Civil 199. O Portal LivreSom atualiza esta matéria "
         "com o próximo balanço da Celesc e com o boletim do tempo das 11h de hoje.")
if not any(p.startswith("Atualização — 25/12/2026 hr10:30") for p in tempo["corpo"]):
    tempo["corpo"][0] = validade
    tempo["corpo"].insert(1, bloco)
tempo["titulo"] = titulo; tempo["subtitulo"] = subtitulo; tempo["resumo"] = resumo
tempo["fonte_nome"] = ("Informa CELESC, painel de interrupções de 25/12/2026 às 10h30; Defesa Civil de "
                       "Santa Catarina, previsão nº 359/2026 de 25/12 às 5h; INMET, avisos amarelo de hoje "
                       "e laranja de sábado (26)")
tempo["label"] = "Energia · Sombrio e AMESC · 25/12, 10:30"
tempo["imagem"] = CAPA + ".webp"; tempo["img_w"] = 1400; tempo["img_h"] = 800
tempo["imagem_credito"] = "Arte Portal LivreSom / fonte Informa CELESC"
tempo["imagem_tipo"] = "original"
tempo["img_alt"] = ("Infográfico do Portal LivreSom com dados do painel Informa CELESC das 10h30 de "
                    "25/12/2026: regional Criciúma com 227 unidades sem energia, Sombrio 148, Araranguá 57 "
                    "e Santa Rosa do Sul 22")
for k in ("ararangua", "santa-rosa-do-sul", "arroio-do-silva"):
    if k not in tempo["cidades_keys"]:
        tempo["cidades_keys"].append(k)
if not any(f.get("slug_curto") == "CELESC2026-02" for f in tempo.get("fontes", [])):
    tempo["fontes"] = [{"titulo": "Informa CELESC — painel de interrupções, visão geral de 25/12/2026 às 10h30",
                        "slug_curto": "CELESC2026-02"}] + tempo.get("fontes", [])
tempo["audio"] = tempo["slug"] + "-v34.mp3"
tempo["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
dados.remove(tempo); dados.insert(1, tempo)
audio(tempo["audio"], titulo + ". " + validade + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom, com informações da Celesc, da Defesa Civil de Santa Catarina e do INMET. Narração: repórter do Portal LivreSom.",
      VOZES["clima"])

hp = BASE / "noticias" / f"{tempo['slug']}.html"
pagina = hp.read_text(encoding="utf-8")
if "25/12/2026 hr10:30" not in pagina:
    pagina = re.sub(r"<title>.*?</title>", f"<title>{H.escape(titulo)} — Portal LivreSom</title>", pagina, count=1, flags=re.S)
    for prop in ("description", "og:description", "twitter:description"):
        pagina = re.sub(r'(<meta (?:name|property)="' + prop + r'" content=")[^"]*(")',
                        lambda m: m.group(1) + H.escape(resumo, quote=True) + m.group(2), pagina, count=1)
    for prop in ("og:title", "twitter:title"):
        pagina = re.sub(r'(<meta (?:name|property)="' + prop + r'" content=")[^"]*(")',
                        lambda m: m.group(1) + H.escape(titulo, quote=True) + m.group(2), pagina, count=1)
    for prop in ("og:image", "twitter:image"):
        pagina = re.sub(r'(<meta (?:name|property)="' + prop + r'" content=")[^"]*(")',
                        lambda m: m.group(1) + f"https://portal.livresom.com/images/{CAPA}-og.jpg" + m.group(2), pagina, count=1)
    pagina = re.sub(r'("headline": ")[^"]*(")', lambda m: m.group(1) + titulo + m.group(2), pagina, count=1)
    pagina = re.sub(r'("description": ")[^"]*(")', lambda m: m.group(1) + resumo + m.group(2), pagina, count=1)
    pagina = pagina.replace("https://portal.livresom.com/images/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus.webp",
                            f"https://portal.livresom.com/images/{CAPA}.webp")
    pagina = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + H.escape(titulo) + m.group(2), pagina, count=1, flags=re.S)
    pagina = re.sub(r'(<p class="artigo-subtitulo">).*?(</p>)', lambda m: m.group(1) + H.escape(subtitulo) + m.group(2), pagina, count=1, flags=re.S)
    pagina = re.sub(r'<img src="\.\./images/defesa-civil-aviso-temporais[^"]*" alt="[^"]*">',
                    f'<img src="../images/{CAPA}.webp" alt="{H.escape(tempo["img_alt"], quote=True)}">', pagina, count=1)
    pagina = pagina.replace("<figcaption>Imagem ilustrativa</figcaption>",
                            "<figcaption>Arte Portal LivreSom / fonte Informa CELESC</figcaption>", 1)
    cards_html = cards("⚡ Energia na AMESC — painel Celesc das 10h30 desta sexta (25)", [
        ("🔌 Sombrio: 148 unidades sem luz", "Raizeira 80 · Maracanã 47 · Morro da Canoa 17 · Inferninho 4"),
        ("🔌 Araranguá: 57 unidades", "Coloninha 47 · Sanga da Areia - AGA 10"),
        ("🔌 Santa Rosa do Sul: 22 unidades", "Barro Preto 13 · Sanga da Areia 9"),
        ("✅ Gaivota e Arroio do Silva fora da lista", "Os dois municípios não apareciam com interrupções na regional Criciúma às 10h30"),
        ("⚡ Regional Criciúma: 227", "Todas as interrupções acidentais, nenhuma programada, segundo a Celesc"),
        ("📞 Sem luz? 0800 048 0196", "Registre a ocorrência na Celesc ou pelo aplicativo; nunca se aproxime de fio caído"),
    ])
    pagina = re.sub(r'(<div class="artigo-corpo">\s*<p>).*?(</p>)',
                    lambda m: m.group(1) + H.escape(validade) + m.group(2) + cards_html + f"\n        <p>{H.escape(bloco)}</p>",
                    pagina, count=1, flags=re.S)
    pagina = re.sub(r'dateModified": "[^"]+"', 'dateModified": "2026-12-25T10:30:00-03:00"', pagina, count=1)
    pagina = pagina.replace("-v33.mp3", "-v34.mp3")
    fonte_li = ('<li><span class="pl-fonte-titulo">Informa CELESC — painel de interrupções, visão geral de 25/12/2026 às 10h30</span><br>'
                '<a href="https://fonte.livresom.com/CELESC2026-02" target="_blank" rel="nofollow noopener">fonte.livresom.com/CELESC2026-02</a></li>')
    pagina = pagina.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + fonte_li, 1)
travas(pagina, tempo["slug"])
hp.write_text(pagina, encoding="utf-8")
print("pagina tempo", len(pagina))

# ---------- Bom Dia AMESC 25/12 atualizado ----------
bd = next(d for d in dados if d["slug"] == "bom-dia-amesc-2026-12-25")
bd_sub = ("Celesc registra 148 unidades sem luz em Sombrio às 10h30 e Gaivota fora da lista de "
          "interrupções; Defesa Civil SC prevê calor de até 35°C hoje e frente fria no sábado (26); "
          "Ponte Pênsil reabre às 7h e cinema de Sombrio reabre no feriado")
bd["subtitulo"] = bd_sub
bd["resumo"] = ("Sexta-feira (25), Natal: Celesc com 148 unidades sem luz em Sombrio às 10h30, sol, calor "
                "de até 35°C, temporal isolado à tarde, BR-101, agenda do feriado e horóscopo")
bd["label"] = "Serviço · Sombrio · 25/12, 06:00 · atualizado às 10:30"
bd["fonte_nome"] = ("Informa CELESC, Defesa Civil de Santa Catarina, INMET, Polícia Rodoviária Federal "
                    "e prefeituras de Balneário Gaivota e de Torres")
if not any(f.get("slug_curto") == "CELESC2026-02" for f in bd.get("fontes", [])):
    bd["fontes"] = [{"titulo": "Informa CELESC — painel de interrupções, visão geral de 25/12/2026 às 10h30",
                     "slug_curto": "CELESC2026-02"}] + bd.get("fontes", [])
velho_tempo = ("Da ventania da véspera, equipes da Celesc seguem no restabelecimento da energia em "
               "Balneário Gaivota e na região; quem ainda estiver sem luz pode registrar a ocorrência "
               "pelo 0800 048 0196 ou pelo aplicativo da Celesc, sem nunca se aproximar de fio caído ou rompido.")
novo_tempo = ("Da ventania da véspera, o painel da Celesc das 10h30 de hoje registrava 148 unidades sem "
              "energia em Sombrio — Raizeira 80, Maracanã 47, Morro da Canoa 17 e Inferninho 4 —, 57 em "
              "Araranguá e 22 em Santa Rosa do Sul, somando 227 na regional Criciúma, todas acidentais; "
              "Balneário Gaivota e Balneário Arroio do Silva não apareciam na lista de municípios com "
              "interrupção nesse recorte. Quem ainda estiver sem luz pode registrar a ocorrência pelo "
              "0800 048 0196 ou pelo aplicativo da Celesc, sem nunca se aproximar de fio caído ou rompido.")
velha_manchete = "a ventania da véspera de Natal deixou bairros de Balneário Gaivota sem energia e derrubou"
nova_manchete = ("a ventania da véspera de Natal deixou bairros de Balneário Gaivota sem energia — às "
                 "10h30 de hoje, a Celesc registrava 148 unidades sem luz em Sombrio e a Gaivota fora da "
                 "lista de interrupções — e derrubou")
for i, p in enumerate(bd["corpo"]):
    if velho_tempo in p:
        bd["corpo"][i] = p.replace(velho_tempo, novo_tempo)
    if velha_manchete in bd["corpo"][i]:
        bd["corpo"][i] = bd["corpo"][i].replace(velha_manchete, nova_manchete)
assert any("148 unidades sem" in p for p in bd["corpo"])
bd["audio"] = "bom-dia-amesc-2026-12-25-v2.mp3"
audio(bd["audio"], bd["titulo"] + ". " + " ".join(bd["corpo"]), VOZES["servico"])

bp = BASE / "noticias" / "bom-dia-amesc-2026-12-25.html"
pagina_b = bp.read_text(encoding="utf-8")
if "hr10:30" not in pagina_b and "148 unidades sem luz em Sombrio às 10h30" not in pagina_b:
    pagina_b = re.sub(r'(<p class="artigo-subtitulo">).*?(</p>)',
                      lambda m: m.group(1) + H.escape(bd_sub) + m.group(2), pagina_b, count=1, flags=re.S)
    assert H.escape(velho_tempo) in pagina_b
    pagina_b = pagina_b.replace(H.escape(velho_tempo), H.escape(novo_tempo), 1)
    assert H.escape(velha_manchete) in pagina_b
    pagina_b = pagina_b.replace(H.escape(velha_manchete), H.escape(nova_manchete), 1)
    card_energia = ('<div class="pl-servico-card"><b>⚡ Energia: Sombrio com 148 sem luz às 10h30</b>'
                    '<span>Regional Criciúma soma 227 unidades; Gaivota e Arroio do Silva fora da lista de '
                    'interrupções da Celesc nesse recorte</span></div>')
    ancora = '<div class="pl-servico-card"><b>🌡️ Sol e calor de até 35°C</b>'
    assert ancora in pagina_b
    pagina_b = pagina_b.replace(ancora, card_energia + ancora, 1)
    pagina_b = re.sub(r'dateModified": "[^"]+"', 'dateModified": "2026-12-25T10:30:00-03:00"', pagina_b, count=1)
    pagina_b = pagina_b.replace("bom-dia-amesc-2026-12-25.mp3", "bom-dia-amesc-2026-12-25-v2.mp3")
    fonte_li = ('<li><span class="pl-fonte-titulo">Informa CELESC — painel de interrupções, visão geral de 25/12/2026 às 10h30</span><br>'
                '<a href="https://fonte.livresom.com/CELESC2026-02" target="_blank" rel="nofollow noopener">fonte.livresom.com/CELESC2026-02</a></li>')
    if '<ul class="pl-fontes-lista">' in pagina_b:
        pagina_b = pagina_b.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + fonte_li, 1)
travas(pagina_b, bd["slug"])
bp.write_text(pagina_b, encoding="utf-8")
print("pagina bom dia", len(pagina_b))

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

# sitemap lastmod das duas URLs
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
for slug in (tempo["slug"], bd["slug"]):
    u = f"https://portal.livresom.com/noticias/{slug}.html"
    sm = re.sub(r"(<loc>" + re.escape(u) + r"</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-25", sm)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in (tempo, bd):
    mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[art["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", art["slug"], ha[art["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("OK")
