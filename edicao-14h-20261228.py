#!/usr/bin/env python3
"""Edição 14h segunda 28/12/2026 — coleta 13:21 itens 907/908/910.
910 atualiza matéria do tempo na mesma URL (INMET amarelo quarta 30,
Sombrio e Gaivota confirmados na lista RadarAlerta/INMET).
907 IPS Brasil Sombrio, 908 Torres salvamentos. 905/906/909 apuração."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_CLIMA = "avocado_v2:vdc_5723"
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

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
    assert voz.split(":")[-1].split("_")[0] in x.stdout or voz in x.stdout, x.stdout[:300]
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
def salvar_webp(im, destino, teto=120000):
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)
def capa_1200x800(origem, slug, foco_y=0.5):
    capa = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
    if capa.exists() and og.exists():
        print("capa existe", slug); return
    im = Image.open(origem).convert("RGB")
    w, h = im.size; alvo_h = int(w * 2 / 3)
    if alvo_h <= h:
        topo = int((h - alvo_h) * foco_y); im = im.crop((0, topo, w, topo + alvo_h))
    else:
        alvo_w = int(h * 3 / 2); esq = (w - alvo_w) // 2; im = im.crop((esq, 0, esq + alvo_w, h))
    im = im.resize((1200, 800), Image.LANCZOS)
    salvar_webp(im, capa)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("og", og.name, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 596, len(dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

# ---------- 910: atualização tempo ----------
SLUG_T = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
art_t = next(d for d in dados if d["slug"] == SLUG_T)
assert "TEMPO2026-35" not in str(art_t.get("fontes"))
atualizacao = ("Atualização — 28/12/2026, às 14h00: o Instituto Nacional de Meteorologia (INMET) mantém aviso amarelo de "
 "tempestade, de perigo potencial, para a quarta-feira (30), publicado no domingo (27), às 21h, e válido até as 23h59 de "
 "quarta (30). Sombrio e Balneário Gaivota estão na lista de municípios do aviso, que alcança 882 cidades, sendo 252 em "
 "Santa Catarina. Segundo o INMET, pode chover de 20 a 30 milímetros por hora, ou até 50 milímetros no dia, com ventos de "
 "40 a 60 km/h e possibilidade de granizo, além de baixo risco de corte de energia, queda de galhos e alagamentos. O aviso "
 "soma-se ao alerta amarelo vigente até as 23h59 de terça (29) e ao aviso nº 230/2026 da Defesa Civil de Santa Catarina, de "
 "temporais isolados entre segunda (28) e quarta (30). Em caso de rajadas, não fique embaixo de árvores nem perto de fiação "
 "caída; para receber alertas por SMS, envie o CEP para 40199. Emergências: Defesa Civil 199 e Bombeiros 193.")
art_t["corpo"].insert(2, atualizacao)
art_t["fontes"].append({"titulo": "INMET — aviso amarelo de tempestade (perigo potencial) para quarta-feira (30), via RadarAlerta",
                        "slug_curto": "TEMPO2026-35"})
art_t["audio"] = SLUG_T + "-v3.mp3"
texto_t = ("Atualização do tempo para Sombrio e Balneário Gaivota. " + atualizacao
 .replace("40199", "quatro zero um nove nove").replace("199", "um nove nove")
 .replace("193", "um nove três").replace("230/2026", "duzentos e trinta, de dois mil e vinte e seis")
 .replace("(INMET)", "(I N M E T)")
 + " Narração: repórter do Portal LivreSom.")
audio(art_t["audio"], texto_t, VOZ_CLIMA)

ARTIGOS = []
# ---------- 907: IPS Sombrio ----------
slug = "sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc"
corpo = [
 "Sombrio ficou em penúltimo lugar entre os 15 municípios da AMESC no Índice de Progresso Social (IPS Brasil) de 2026, com 58,73 pontos em uma escala de zero a 100. É o que mostra levantamento do XM News calculado sobre as notas divulgadas pelo IPS Brasil: Sombrio aparece em 14º na região, à frente apenas de São João do Sul, e entre as 38 últimas cidades de Santa Catarina — só 37 municípios catarinenses tiveram desempenho inferior.",
 "A média dos municípios catarinenses foi de 62,86 pontos, ou seja, 4,13 acima da nota de Sombrio. Na AMESC, quem lidera é Santa Rosa do Sul, com 65,52 pontos e a 64ª posição no estado. Balneário Gaivota ficou uma posição acima de Sombrio na região, com apenas 0,12 ponto a mais. Segundo o levantamento, Santa Rosa do Sul e Maracajá foram as únicas cidades da AMESC entre as cem primeiras de Santa Catarina, e Araranguá ficou em oitavo na região e em 178º no estado.",
 "O resultado mais crítico de Sombrio está na dimensão Oportunidades: 35,80 pontos e o 294º lugar em Santa Catarina, a segunda pior nota do estado nesse quesito, à frente só de Papanduva. Dentro das oportunidades, a inclusão social marcou 25,71 pontos e o 287º lugar estadual. Em água e saneamento, Sombrio fez 48,46 pontos e ficou em 262º no estado, também abaixo da média catarinense, segundo o levantamento do XM News sobre os dados do IPS Brasil.",
 "Nem tudo ficou abaixo da média. Em fundamentos do bem-estar, Sombrio marcou 70,01 pontos, acima até de Santa Rosa do Sul, que fez 69,68. O município também foi o 39º de Santa Catarina em qualidade do meio ambiente e o 50º em moradia. Esses pontos fortes, porém, não compensaram as notas baixas em oportunidades e nas necessidades básicas no cálculo geral do índice.",
 "O IPS Brasil reúne 57 indicadores, com anos de referência diferentes entre eles, e alerta que mudanças nos indicadores e no tratamento estatístico impedem a comparação direta entre as edições de 2024, 2025 e 2026. Por isso, o retrato vale para posicionar Sombrio em relação aos vizinhos nesta edição, e não para afirmar, sozinho, que a cidade melhorou ou piorou em relação aos anos anteriores.",
 "Serviço — onde: Sombrio e os demais municípios da AMESC. Quando: notas da edição 2026 do IPS Brasil, repercutidas nesta segunda-feira (28). Como consultar: as notas por dimensão e por indicador estão na base do IPS Brasil, e o levantamento regional completo foi publicado pelo XM News. O Portal LivreSom atualizará esta matéria com o posicionamento da Prefeitura de Sombrio sobre os resultados.",
 "Por Maikon Cristian — Portal LivreSom, com informações do levantamento do XM News sobre as notas do IPS Brasil 2026. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_SERVICO,
 "foto": "/tmp/ed1400/Cal%C3%A7ad%C3%A3o_de_sombrio_%28foto_de_drone%29.jpg", "foco_y": 0.45,
 "ancora": "<p>Sombrio ficou em penúltimo lugar",
 "cards": ("📊 Sombrio no IPS Brasil 2026 — as notas", [
   ("58,73 pontos", "14º entre 15 da AMESC, à frente só de São João do Sul"),
   ("Média de SC: 62,86", "Santa Rosa do Sul lidera a AMESC com 65,52"),
   ("Oportunidades: 35,80", "294º em SC, segunda pior nota do estado no quesito"),
   ("Inclusão social: 25,71", "287º em SC; água e saneamento 48,46, em 262º"),
   ("Bem-estar: 70,01", "Acima de Santa Rosa do Sul (69,68); meio ambiente 39º e moradia 50º em SC"),
 ]),
 "audio_extra": {"58,73": "cinquenta e oito vírgula setenta e três", "62,86": "sessenta e dois vírgula oitenta e seis",
  "4,13": "quatro vírgula treze", "65,52": "sessenta e cinco vírgula cinquenta e dois",
  "0,12": "zero vírgula doze", "35,80": "trinta e cinco vírgula oitenta",
  "25,71": "vinte e cinco vírgula setenta e um", "48,46": "quarenta e oito vírgula quarenta e seis",
  "70,01": "setenta vírgula zero um", "69,68": "sessenta e nove vírgula sessenta e oito",
  "(IPS Brasil)": "(I P S Brasil)", "IPS Brasil": "I P S Brasil"},
 "titulo": "Sombrio fica em penúltimo na AMESC em qualidade de vida no IPS Brasil 2026",
 "subtitulo": "Com 58,73 pontos, município ficou em 14º entre 15 da região e entre as 38 últimas de SC; oportunidades e inclusão social puxam a nota para baixo, segundo levantamento do XM News",
 "resumo": "Sombrio marcou 58,73 pontos no IPS Brasil 2026 e ficou em penúltimo na AMESC, à frente só de São João do Sul; veja as notas por dimensão e a comparação com a região",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem_credito": "Avenida Getúlio Vargas e o Calçadão, no Centro de Sombrio, com a Igreja Matriz ao fundo. Foto: Wikimedia Commons/divulgação",
 "img_alt": "Vista aérea da Avenida Getúlio Vargas, no Centro de Sombrio, com comércio, carros e a torre da Igreja Matriz ao fundo",
 "fonte_nome": "Levantamento do XM News sobre as notas do IPS Brasil 2026",
 "fontes": [
  {"titulo": "XM News — levantamento sobre as notas do IPS Brasil 2026 em Sombrio e na AMESC", "slug_curto": "IPS2026-01"},
  {"titulo": "IPS Brasil — Índice de Progresso Social, edição 2026", "slug_curto": "IPS2026-02"},
 ],
 "corpo": corpo,
})

# ---------- 908: Torres salvamentos ----------
slug = "torres-14-salvamentos-operacao-verao-guaritas-guarita-cal"
corpo = [
 "Torres registrou 14 salvamentos de banhistas nos primeiros dias da 10ª Operação Verão do Corpo de Bombeiros Militar do Rio Grande do Sul (CBMRS). O balanço, divulgado nesta segunda-feira (28) pela Folha do Litoral Norte, com informações do Da Praia News e do CBMRS, soma 75 salvamentos em todo o estado entre a abertura da operação, em 19 de dezembro, e o domingo (27).",
 "Dos 75 resgates, 53 ocorreram no Litoral Norte, 4 no Litoral Sul e 18 em águas internas. Só no domingo (27) foram 19 salvamentos no estado. No Litoral Norte, Torres e Capão da Canoa lideraram, com 14 cada, seguidas por Imbé, com 10, e Tramandaí, com 9, segundo o balanço do CBMRS. No mesmo período, os guarda-vidas fizeram 53.218 ações de prevenção e atenderam 8.567 lesões por águas-vivas em todo o estado.",
 "Em Torres, o cuidado precisa ser redobrado em dois trechos: segundo o CBMRS, as guaritas com maior histórico de salvamentos são a Guarita 11, na Praia da Guarita, onde há corrente de retorno permanente favorecida pelas falésias e paredões rochosos, e a Guarita 10, na Praia da Cal, onde as formações rochosas próximas da faixa de areia também formam correntes. São justamente as praias mais procuradas por quem sai de Sombrio, Balneário Gaivota e da AMESC para passar o dia em Torres.",
 "Serviço — onde: praias de Torres, com atenção especial à Praia da Guarita (Guarita 11) e à Praia da Cal (Guarita 10). Quando: Operação Verão em andamento, com guaritas permanentes funcionando todos os dias, das 8h30 às 18h30, podendo estender até as 20h nos dias de maior movimento. Como se proteger: tomar banho só em frente às guaritas com guarda-vidas, respeitar as bandeiras de sinalização e as orientações da guarnição, e não entrar no mar perto das pedras. Em emergência, ligue 193, do Corpo de Bombeiros.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Folha do Litoral Norte e do Da Praia News, a partir do balanço do Corpo de Bombeiros Militar do Rio Grande do Sul. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_SERVICO, "foto": "/tmp/ed1400/torres.jpg", "foco_y": 0.45,
 "ancora": "<p>Torres registrou 14 salvamentos",
 "cards": ("🏖️ Operação Verão em Torres — o balanço", [
   ("14 salvamentos", "Torres e Capão da Canoa lideram o Litoral Norte até domingo (27)"),
   ("75 no estado", "53 no Litoral Norte, 4 no Sul e 18 em águas internas, desde 19/12"),
   ("Guarita 11 — Guarita", "Corrente de retorno permanente junto às falésias"),
   ("Guarita 10 — Praia da Cal", "Formações rochosas formam correntes perto da areia"),
   ("🚨 Emergência 193", "Banho só em frente às guaritas, das 8h30 às 18h30"),
 ]),
 "audio_extra": {"(CBMRS)": "(C B M R S)", "CBMRS": "C B M R S",
  "53.218": "cinquenta e três mil, duzentas e dezoito", "8.567": "oito mil, quinhentas e sessenta e sete",
  "193": "um nove três"},
 "titulo": "Torres registra 14 salvamentos na Operação Verão; veja as guaritas que exigem mais cuidado",
 "subtitulo": "Balanço do CBMRS soma 75 resgates no RS entre 19 e 27 de dezembro; em Torres, Praia da Guarita e Praia da Cal concentram o maior histórico de salvamentos",
 "resumo": "Torres teve 14 salvamentos na Operação Verão até domingo (27), segundo o CBMRS; Guarita 11, na Praia da Guarita, e Guarita 10, na Praia da Cal, exigem atenção redobrada",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Serviço", "categoria_key": "servico",
 "imagem_credito": "Praia da Guarita, em Torres, cheia de banhistas junto às falésias. Foto: ANNTE/divulgação",
 "img_alt": "Praia da Guarita, em Torres, com falésias de pedra, guarda-sóis coloridos e banhistas no mar em dia de sol",
 "fonte_nome": "Folha do Litoral Norte e Da Praia News, com balanço do CBMRS",
 "fontes": [
  {"titulo": "Folha do Litoral Norte/Da Praia News — 75 salvamentos na 10ª Operação Verão do CBMRS até 27/12", "slug_curto": "VERAO2026-01"},
  {"titulo": "CBMRS — abertura da 10ª Operação Verão, guaritas e orientações de banho", "slug_curto": "VERAO2026-02"},
 ],
 "corpo": corpo,
})

novos = []
for i, a in enumerate(ARTIGOS):
    slug = a.pop("slug"); voz = a.pop("voz"); foto = a.pop("foto"); foco = a.pop("foco_y")
    ancora = a.pop("ancora"); card = a.pop("cards"); extra = a.pop("audio_extra")
    assert slug not in slugs, slug
    capa_1200x800(foto, slug, foco)
    art = {
     "slug": slug, "data": "2026-12-28", "hora": "14:00",
     "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
     "imagem_tipo": "foto", "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + (len(ARTIGOS) - i),
     "label": f"{a['categoria']} · {a['cidade']} · 28/12, 14:00", "data_cat": "", "data_city": "",
     **autor, "audio": slug + ".mp3", **a,
    }
    texto_audio = art["titulo"] + ". " + " ".join(art["corpo"])
    for k, v in extra.items():
        texto_audio = texto_audio.replace(k, v)
    audio(art["audio"], texto_audio, voz)
    novos.append((art, ancora, card))

for art, _, _ in reversed(novos):
    dados.insert(1, art)
print("topo:", [(d["ordem"], d["slug"]) for d in dados[:6]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
# página da atualização do tempo (mesma URL, cards atualizados)
pagina = gp.render_artigo(art_t, dados)
ancora = "<p>Sombrio e Balneário Gaivota terão"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🌡️ Calor e virada — Sombrio e Balneário Gaivota", [
   ("⚠️ INMET amarelo quarta (30)", "Tempestade de perigo potencial até as 23h59; Sombrio e Gaivota na lista"),
   ("⛈️ Temporais até quarta (30)", "Defesa Civil SC, aviso nº 230/2026: risco moderado nas áreas em amarelo e baixo nas verdes"),
   ("Quarta (30): até 39°C", "Epagri/Ciram prevê máximas de 32 a 39 graus; Piter Scheuer indica até 40 no sul"),
   ("Terça (29)", "Muitas nuvens, chuva a qualquer momento e temporais à tarde e à noite"),
   ("Virada (31)", "Predomínio de tempo seco, sem descartar pancadas isoladas"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG_T}.webp",
                        f"https://portal.livresom.com/images/{SLUG_T}-og.jpg")
travas(pagina, SLUG_T)
assert "TEMPO2026-35" in pagina and "às 14h00" in pagina
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-28T14:00:00-03:00"', pagina, count=1)
(BASE / "noticias" / f"{SLUG_T}.html").write_text(pagina, encoding="utf-8")
print("pagina tempo", len(pagina))

for art, ancora, card in novos:
    slug = art["slug"]
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, slug
    pagina = pagina.replace(ancora, cards(*card) + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                            f"https://portal.livresom.com/images/{slug}-og.jpg")
    travas(pagina, slug)
    (BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
    print("pagina", slug, len(pagina))
    u = f"https://portal.livresom.com/noticias/{slug}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-28T14:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]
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
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in [art_t] + [a for a, _, _ in novos]:
    slug = art["slug"]; mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
