#!/usr/bin/env python3
"""Edição regional 19h 24/12/2026: item 769 (fio rompido na Gaivota + Celesc)
na mesma URL do tempo e item 770 (ambulância extra Morro dos Conventos) nova."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'
def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

# fontes curtas
for slug_curto, titulo_f, url_f, materia in [
 ("VENTO2026-10", "Gaivota em Foco — fio de alta tensão rompido na Terceira Avenida, Balneário Gaivota, 24/12/2026",
  "https://www.instagram.com/p/DhWEk1Bh4Ii/", "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"),
 ("CELESC2026-01", "News Total, com nota da Celesc — ventania deixa 3,6 mil unidades sem energia no Sul de SC, 24/12/2026",
  "https://newstotal.com.br/quase-50-mil-casas-ficam-sem-energia-eletrica-na-vespera-de-natal-em-30-municipios-de-sc-apos-forte-temporal/",
  "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"),
 ("BOMBEIROS2026-01", "Corpo de Bombeiros Militar, 17º Batalhão — ambulância extra no Morro dos Conventos de 25/12 a 10/01, 24/12/2026",
  "https://www.instagram.com/reel/DhWI4YBiQuc/", "ararangua-bombeiros-ambulancia-extra-morro-conventos-25-dezembro-10-janeiro"),
 ("BOMBEIROS2026-02", "Corpo de Bombeiros Militar de Santa Catarina — nove ambulâncias extras nos balneários na Estação Verão 2026/2027",
  "https://www.cbm.sc.gov.br/index.php/area-noticias-geral/noticias-institucionais/estacao-verao-2026-2027-cbmsc-reforca-litoral-com-ambulancias-extras-nos-principais-balnearios-na-abertura-da-alta-temporada-2",
  "ararangua-bombeiros-ambulancia-extra-morro-conventos-25-dezembro-10-janeiro"),
]:
    r = subprocess.run(["python3", str(BASE/"tools/fonte_curta.py"), "registrar", slug_curto, titulo_f, url_f, materia],
                       capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
por_slug = {d["slug"]: d for d in dados}

# ---------- ATUALIZAÇÃO TEMPO (769 + Celesc) ----------
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
TITULO = "Fio de alta tensão se rompe na Terceira Avenida, em Balneário Gaivota, e 3,6 mil unidades seguem sem energia no Sul após a ventania"
SUB = "Moradores ficaram sem poder sair de casa pelo risco elétrico e a Polícia Militar isolou a área até a chegada da Celesc; rajadas chegaram a 80 km/h no Sul, segundo a companhia"
RESUMO = "Fio de alta tensão rompido na Terceira Avenida, na Gaivota, prendeu moradores em casa; Celesc registra 3,6 mil unidades sem energia em Santa Rosa do Sul, Gaivota e Arroio do Silva"
UPDATE = ("Atualização — 24/12/2026 hr19:00: um fio de alta tensão se rompeu na Terceira Avenida, em Balneário Gaivota, "
"na tarde desta quinta-feira (24), véspera de Natal, e moradores de um imóvel ficaram impossibilitados de sair de casa "
"pelo risco elétrico, segundo o Gaivota em Foco, que divulgou a ocorrência às 17h34. A Polícia Militar esteve no local e "
"auxiliou no isolamento da área até a chegada da Celesc; até esta atualização, não havia informação sobre feridos nem "
"sobre a liberação da via. No Sul catarinense, as rajadas chegaram a 80 quilômetros por hora e cerca de 7 mil unidades "
"consumidoras de Santa Rosa do Sul, Balneário Gaivota e Balneário Arroio do Silva chegaram a ficar sem energia; parte do "
"fornecimento foi restabelecida e, na tarde desta quinta, cerca de 3,6 mil unidades seguiam sem luz, segundo a Celesc. "
"Cinco equipes de plantão atuam na recuperação do sistema elétrico na região, com uma equipe pesada acionada para "
"recompor postes caídos, inclusive em vias atingidas pela queda de estruturas e fiação. Serviço — onde: Terceira Avenida, "
"em Balneário Gaivota, e municípios do Sul sem energia; quando: tarde desta quinta (24); como o morador se protege: não se "
"aproximar de fio caído ou rompido e não sair de casa se o fio estiver sobre o imóvel ou a calçada; emergência: Bombeiros "
"193 e Defesa Civil 199; ocorrências na rede elétrica: Celesc pelo 0800 048 0196 ou pelo aplicativo da companhia. O aviso "
"amarelo (perigo potencial) de tempestade do Instituto Nacional de Meteorologia (INMET) segue válido nesta quinta até as "
"23h59, com novo aviso amarelo no Natal (25) e aviso laranja (perigo) no sábado (26). O Portal LivreSom atualizará esta "
"matéria assim que houver confirmação da liberação da Terceira Avenida, de feridos e da normalização da energia.")
x = por_slug[SLUG]
old_titulo, old_sub, old_resumo = x["titulo"], x["subtitulo"], x["resumo"]
x["titulo"], x["subtitulo"], x["resumo"] = TITULO, SUB, RESUMO
x["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 19:00"
x["fonte_nome"] = ("Gaivota em Foco, fio de alta tensão rompido na Terceira Avenida, 24/12 às 17h34; "
 "Celesc, nota sobre a ventania e unidades sem energia no Sul, divulgada pelo News Total em 24/12; "
 "2Linhas, ocorrências registradas pelo Corpo de Bombeiros Militar, 24/12 às 16h39; "
 "Corpo de Bombeiros Militar, 17º Batalhão, mobilização em Araranguá e região, 24/12 às 17h03; "
 "Portal Agora, Sombrio Sincero, 2Linhas e Gaiva TV, registros da tarde de 24/12; "
 "Defesa Civil de Santa Catarina, avisos nº 226/2026 (24/12 às 11h30) e nº 228/2026 (24/12 às 11h); "
 "INMET, avisos amarelos de tempestade de 24/12 e do Natal (25/12) até as 23h59 e aviso laranja de sábado (26); "
 "Climatempo, dados divulgados pelo Sombrio Sincero em 24/12 às 14h10; MET Norway")
assert x["corpo"][0].startswith("⏳")
if not any(c.startswith("Atualização — 24/12/2026 hr19:00") for c in x["corpo"]):
    x["corpo"].insert(1, UPDATE)

narr_tempo = ("Fio de alta tensão se rompe na Terceira Avenida, em Balneário Gaivota, e três mil e seiscentas unidades seguem "
"sem energia no Sul após a ventania. Atualização das dezenove horas desta quinta-feira, vinte e quatro de dezembro, véspera "
"de Natal. Um fio de alta tensão se rompeu na Terceira Avenida, em Balneário Gaivota, na tarde desta quinta, e moradores de "
"um imóvel ficaram impossibilitados de sair de casa pelo risco elétrico, segundo o Gaivota em Foco. A Polícia Militar isolou "
"a área até a chegada da Celesc. Até esta atualização, não havia informação sobre feridos nem sobre a liberação da via. No Sul "
"catarinense, as rajadas chegaram a oitenta quilômetros por hora. Cerca de sete mil unidades consumidoras de Santa Rosa do "
"Sul, Balneário Gaivota e Balneário Arroio do Silva chegaram a ficar sem energia. Parte do fornecimento foi restabelecida e, "
"na tarde desta quinta, cerca de três mil e seiscentas unidades seguiam sem luz, segundo a Celesc. Cinco equipes de plantão "
"atuam na recuperação do sistema elétrico, com uma equipe pesada para recompor postes caídos. Serviço: não se aproxime de fio "
"caído ou rompido. Em emergência, ligue um nove três, dos Bombeiros, ou um nove nove, da Defesa Civil. Ocorrências na rede "
"elétrica podem ser registradas na Celesc pelo zero oitocentos, zero quarenta e oito, zero um nove seis, ou pelo aplicativo da "
"companhia. O Instituto Nacional de Meteorologia, o I N M E T, mantém aviso amarelo de tempestade nesta quinta até as vinte e "
"três horas e cinquenta e nove minutos, novo aviso amarelo no Natal e aviso laranja no sábado. Narração: repórter do Portal LivreSom.")
(BASE / "narracao-tempo-19h-20261224.txt").write_text(narr_tempo + "\n", encoding="utf-8")
audio(f"{SLUG}-v29.mp3", narr_tempo, "avocado_v2:vdc_5723")  # Clima Solemn Pillar

hp = BASE / "noticias" / f"{SLUG}.html"; h = hp.read_text(encoding="utf-8")
h = h.replace(old_titulo, TITULO).replace(old_sub, SUB).replace(old_resumo, RESUMO)
h = h.replace("Clima · Sombrio e Balneário Gaivota · 24/12, 18:00", "Clima · Sombrio e Balneário Gaivota · 24/12, 19:00")
h = h.replace('"dateModified": "2026-12-24T18:00:00-03:00"', '"dateModified": "2026-12-24T19:00:00-03:00"')
h = h.replace(f"/audios/{SLUG}-v28.mp3", f"/audios/{SLUG}-v29.mp3")
CARDS19 = cards("⚡ Ventania na véspera de Natal — o que se sabe às 19h", [
 ("📍 Terceira Avenida, Gaivota", "Fio de alta tensão rompido; moradores sem poder sair de casa e área isolada pela Polícia Militar até a chegada da Celesc"),
 ("💨 Rajadas de 80 km/h", "Velocidade registrada no Sul catarinense durante a ventania da tarde desta quinta (24), segundo a Celesc"),
 ("💡 3,6 mil sem energia", "Unidades consumidoras ainda sem luz em Santa Rosa do Sul, Balneário Gaivota e Balneário Arroio do Silva; eram cerca de 7 mil"),
 ("🛠️ 5 equipes em campo", "Equipes de plantão da Celesc na recuperação do sistema, com equipe pesada para recompor postes caídos"),
 ("📞 Celesc 0800 048 0196", "Registro de ocorrências na rede elétrica, também pelo aplicativo da companhia"),
 ("🚨 Emergência 193 · 199", "Bombeiros e Defesa Civil; nunca se aproxime de fio caído ou rompido"),
])
if "Atualização — 24/12/2026 hr19:00" not in h:
    anchor = "<p>Atualização — 24/12/2026 hr18:00:"
    assert anchor in h
    h = h.replace(anchor, f"<p>{UPDATE}</p>\n        {CARDS19}\n        {anchor}", 1)
FONTES19 = "".join(
 f'<li><span class="pl-fonte-titulo">{t}</span><br><a href="https://fonte.livresom.com/{s}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{s}</a></li>'
 for t, s in [
  ("Gaivota em Foco — fio de alta tensão rompido na Terceira Avenida, Balneário Gaivota, 24/12/2026", "VENTO2026-10"),
  ("News Total, com nota da Celesc — ventania deixa 3,6 mil unidades sem energia no Sul de SC, 24/12/2026", "CELESC2026-01")])
if "VENTO2026-10" not in h:
    h = h.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + FONTES19, 1)
travas(h, SLUG)
assert "hr19:00" in h and "CELESC2026-01" in h
hp.write_text(h, encoding="utf-8")
print("tempo atualizado", len(h))

# ---------- NOVA: AMBULÂNCIA EXTRA (770) ----------
slug_a = "ararangua-bombeiros-ambulancia-extra-morro-conventos-25-dezembro-10-janeiro"
assert slug_a not in por_slug
src = ImageOps.exif_transpose(Image.open(BASE / "instagram/capas-1900-20261224/morro-conventos-wikimedia.jpg")).convert("RGB")
# crop central 16:9 sem esticar
w, hh = src.size; alvo = int(w * 9 / 16)
src = src.crop((0, max(0, (hh - alvo)//2), w, max(0, (hh - alvo)//2) + alvo)).resize((1200, 675))
dest = BASE / "images" / f"{slug_a}-20261224.webp"
if not dest.exists():
    for q in (80, 74, 68, 62, 56, 50, 44):
        src.save(dest, "WEBP", quality=q, method=6)
        if dest.stat().st_size <= 120000: break
og = BASE / "images" / f"{slug_a}-20261224-og.jpg"
if not og.exists():
    src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
print("capa", dest.name, dest.stat().st_size, "og", og.stat().st_size)
corpo_a = [
 "⏳ Validade deste serviço: ambulância extra de prontidão no posto do Morro dos Conventos, em Araranguá, de 25 de dezembro de 2026 a 10 de janeiro de 2027, das 8h às 20h.",
 "Quem passar o Natal e o Ano-Novo no litoral de Araranguá e Balneário Arroio do Silva terá reforço no atendimento de emergência: de sexta-feira (25), dia de Natal, até 10 de janeiro, uma ambulância extra ficará de prontidão no posto dos Bombeiros do Morro dos Conventos, das 8h às 20h, segundo o 17º Batalhão de Bombeiros Militar, que anunciou o reforço nesta quinta-feira (24).",
 "O Morro dos Conventos é um dos nove pontos do litoral catarinense com ambulância extra na Estação Verão 2026/2027 do Corpo de Bombeiros Militar de Santa Catarina (CBMSC), ao lado de balneários como Balneário Camboriú, Bombinhas, Garopaba, Praia do Rosa, em Imbituba, Laguna e Farol de Santa Marta. O reforço acompanha o aumento do movimento no litoral, onde os atendimentos crescem quase 10% na temporada em relação ao restante do ano, segundo a corporação.",
 "No primeiro fim de semana da alta temporada, entre 18 e 21 de dezembro, os bombeiros militares realizaram 359 atendimentos nas regiões que receberam ambulância extra e os guarda-vidas fizeram 70 salvamentos nas praias do estado, sem nenhum óbito registrado, segundo o CBMSC. A operação de verão mantém ainda equipes nos 32 municípios do litoral catarinense, com 2.334 guarda-vidas civis voluntários em 519 postos.",
 "Para aproveitar a praia com segurança, a orientação dos Bombeiros é escolher praias com guarda-vidas, entrar na água em frente aos postos e consultar no aplicativo CBMSC Cidadão as condições do mar, as bandeiras e os postos ativos mais próximos.",
 "Serviço — onde: posto dos Bombeiros no Morro dos Conventos, em Araranguá, com reforço para o litoral de Araranguá e Balneário Arroio do Silva. Quando: de 25 de dezembro de 2026 a 10 de janeiro de 2027, das 8h às 20h. Quanto: serviço público, sem custo para o morador. Como o morador acessa: em emergência, ligue 193, do Corpo de Bombeiros; na praia, procure o posto de guarda-vidas mais próximo.",
 "Por Maikon Cristian — Portal LivreSom, com informações do 17º Batalhão de Bombeiros Militar e do Corpo de Bombeiros Militar de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
art_a = {
 "slug": slug_a,
 "titulo": "Bombeiros terão ambulância extra no Morro dos Conventos, em Araranguá, de 25 de dezembro a 10 de janeiro",
 "subtitulo": "Reforço de prontidão no posto do Morro dos Conventos vale das 8h às 20h e atende o litoral de Araranguá e Balneário Arroio do Silva na Estação Verão; emergência é pelo 193",
 "resumo": "Ambulância extra dos Bombeiros fica de prontidão no Morro dos Conventos, em Araranguá, de 25/12 a 10/01, das 8h às 20h, para o litoral de Araranguá e Arroio do Silva",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "cidades_keys": ["ararangua", "arroio-do-silva"],
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-24", "hora": "19:00",
 "imagem": slug_a + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Vista do alto do farol do Morro dos Conventos, em Araranguá, com paredão de pedra, dunas e mar ao fundo. Foto: Roger Eliodoro Condras, via Wikimedia Commons",
 "imagem_tipo": "real",
 "img_alt": "Vista do alto do Morro dos Conventos, em Araranguá, com paredão de pedra coberto de vegetação à direita, faixa de dunas e praia ao centro e mar ao fundo",
 "fonte_nome": "17º Batalhão de Bombeiros Militar, anúncio de 24/12/2026 às 18h14; Corpo de Bombeiros Militar de Santa Catarina, Estação Verão 2026/2027",
 "fontes": [{"titulo": "Corpo de Bombeiros Militar, 17º Batalhão — ambulância extra no Morro dos Conventos de 25/12 a 10/01, 24/12/2026",
             "slug_curto": "BOMBEIROS2026-01"},
            {"titulo": "Corpo de Bombeiros Militar de Santa Catarina — nove ambulâncias extras nos balneários na Estação Verão 2026/2027",
             "slug_curto": "BOMBEIROS2026-02"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Saúde · Araranguá · 24/12, 19:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_a + ".mp3", "corpo": corpo_a,
}
narr_a = (art_a["titulo"] + ". " + " ".join(corpo_a[1:])).replace(
 "Corpo de Bombeiros Militar de Santa Catarina (CBMSC)", "Corpo de Bombeiros Militar de Santa Catarina, o C B M S C").replace(
 "CBMSC Cidadão", "C B M S C Cidadão").replace("segundo o CBMSC", "segundo o C B M S C").replace(
 "ligue 193", "ligue um nove três").replace("8h às 20h", "oito horas às vinte horas").replace(
 "359 atendimentos", "trezentos e cinquenta e nove atendimentos").replace(
 "70 salvamentos", "setenta salvamentos").replace("2.334 guarda-vidas", "dois mil trezentos e trinta e quatro guarda-vidas").replace(
 "519 postos", "quinhentos e dezenove postos").replace("32 municípios", "trinta e dois municípios").replace(
 "quase 10%", "quase dez por cento")
audio(art_a["audio"], narr_a, "avocado_v2:qvd_03311")  # Saúde Peculiar Root
dados.insert(1, art_a)
print("topo:", [d["slug"] for d in dados[:5]], len(dados))

# página + sitemaps
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
pagina = gp.render_artigo(art_a, dados)
cards_a = cards("🚑 Ambulância extra no Morro dos Conventos — serviço", [
 ("📍 Onde", "Posto dos Bombeiros no Morro dos Conventos, em Araranguá, reforçando o litoral de Araranguá e Balneário Arroio do Silva"),
 ("🗓️ Quando", "De 25 de dezembro de 2026 a 10 de janeiro de 2027, das 8h às 20h"),
 ("🚨 Emergência: 193", "Telefone do Corpo de Bombeiros; na praia, procure o posto de guarda-vidas mais próximo"),
 ("🏖️ Praia segura", "Escolha praias com guarda-vidas, entre na água em frente aos postos e confira o mar no aplicativo CBMSC Cidadão"),
 ("📊 Estação Verão", "Morro dos Conventos é um dos nove pontos do litoral de SC com ambulância extra na temporada 2026/2027"),
 ("💰 Quanto custa", "Serviço público, sem custo para o morador"),
])
ancora = "<p>Quem passar o Natal"
assert ancora in pagina
pagina = pagina.replace(ancora, cards_a + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug_a}-20261224.webp",
                        f"https://portal.livresom.com/images/{slug_a}-20261224-og.jpg")
pagina = re.sub(r'("dateModified": ")[^"]+', r"\g<1>2026-12-24T19:00:00-03:00", pagina, count=1)
travas(pagina, slug_a)
(BASE / "noticias" / f"{slug_a}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug_a, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug_a}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-24T19:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art_a['titulo'])}</news:title>\n"
 f"      <news:keywords>{art_a['cidade']}, {art_a['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=30):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("noticias.json", len(dados))
