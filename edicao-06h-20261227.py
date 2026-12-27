#!/usr/bin/env python3
"""Edição 06h domingo 27/12/2026 — Bom Dia AMESC (itens 839 tempo
Defesa Civil 361/2026, 842 BR-101 retorno) + atualização na mesma URL
de energia (itens 837 canais Celesc conferidos + 840 restaurantes da
Av. Santa Catarina). Sem balanço Celesc novo pós-21h57 de sábado."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=VOZ_SERVICO):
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
    if destino.exists():
        print("capa existe", destino.name); return
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_bom_dia():
    slug = "bom-dia-amesc-2026-12-27"
    webp = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
    if webp.exists() and og.exists():
        print("capa bom dia existe"); return
    kit = Image.open(BASE / "instagram/capas-referencia/kit-premium/bom-dia-amesc.jpg").convert("RGB")
    arte = kit.crop((0, 140, 756, 700)).resize((1200, 675), Image.LANCZOS)
    im = Image.new("RGB", (1200, 800), (6, 18, 40)); im.paste(arte, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 675, 1200, 679], fill=(255, 190, 40))
    FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    def center(txt, y, f, fill):
        bb = d.textbbox((0, 0), txt, font=f); d.text(((1200 - (bb[2] - bb[0])) / 2, y), txt, font=f, fill=fill)
    center("DOMINGO  •  27/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Domingo instável, temporal à tarde e retorno na BR-101", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    salvar_webp(im, webp)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa bom dia", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}

# ---------- BOM DIA AMESC ----------
capa_bom_dia()
slug = "bom-dia-amesc-2026-12-27"; assert slug not in slugs
corpo = [
 "⏳ Validade deste serviço: domingo, 27/12/2026. A previsão da Defesa Civil de Santa Catarina nº 361/2026, das 5h de hoje, vale para hoje e os próximos dias; o retorno na BR-101 Sul tem pico previsto hoje das 10h às 16h. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para este domingo, 27 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: o domingo amanhece instável em Sombrio, Balneário Gaivota e em toda a AMESC, depois do vendaval e do calor extremo do sábado. Segundo a Defesa Civil de Santa Catarina, na previsão nº 361/2026 divulgada hoje às 5h, o sol aparece entre nuvens e há condições para novos temporais, especialmente à tarde, com a frente fria se afastando para o mar na altura de Santa Catarina. As máximas ficam entre 25 e 28 graus dos Planaltos ao Litoral, abaixo do pico de sábado. O risco é moderado a alto para alagamentos e enxurradas, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos. Na segunda-feira (28), voltam as pancadas típicas de verão entre a tarde e o início da noite, com máximas de 24 a 28 graus; na terça-feira (29), chuva a qualquer momento, com temporais isolados entre a tarde e a noite. Quem for à praia aproveita a manhã, acompanha o céu à tarde e mantém distância de árvore e de fiação caída. Em emergência, ligue 193, dos Bombeiros, ou 199, da Defesa Civil.",
 "ENERGIA: a noite de sábado foi de comércio fechando mais cedo na Avenida Santa Catarina, em Balneário Gaivota, por falta de energia, segundo relatos de moradores e de perfis locais da cidade. O último balanço do painel Informa Celesc, das 21h57 de sábado, mostrava 234 unidades consumidoras sem energia na Gaivota, 180 delas na Praia Sulmar, e 1.180 na Regional Criciúma. Quem segue sem luz deve registrar a ocorrência nos canais oficiais da Celesc: telefone gratuito 0800 048 0196, WhatsApp (48) 99860-0067, aplicativo ou SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. O passo a passo completo está atualizado na matéria de energia do Portal LivreSom.",
 "BR-101: hoje é o dia do retorno do feriado de Natal na BR-101 Sul. Segundo a Motiva Costeira, a maior movimentação entre Paulo Lopes e Passo de Torres é esperada neste domingo das 10h às 16h, no acesso a Sombrio, Balneário Gaivota e às praias da região; os melhores horários para trafegar são antes das 7h e depois das 19h. A Operação Natal da Polícia Rodoviária Federal segue até as 23h59 de hoje, e veículos de carga acima dos limites têm restrição nas rodovias federais de pista simples das 16h às 22h. Socorro na rodovia pelo 0800 255 5550 e emergência pelo 191, da Polícia Rodoviária Federal. Saia com tempo e redobre a atenção com os temporais previstos para a tarde.",
 "AGENDA E SERVIÇO — Sombrio e Balneário Gaivota: em Balneário Gaivota, na segunda-feira (28), as Estratégias de Saúde da Família, as ESFs, o Tratamento Fora de Domicílio, o TFD, e as farmácias funcionam em horário normal; na terça-feira (29), Dia do Município, é feriado, sem expediente administrativo, e o Serviço de Horário Estendido, o SHE, atende das 8h às 17h. Em Sombrio, seguem abertas as inscrições dos processos seletivos da Prefeitura, editais 01 e 02 de 2026, para cadastro reserva na Educação, na Saúde e na Administração, só pela internet, até as 18h de 6 de janeiro, com prova em 24 de janeiro. E em Balneário Arroio do Silva, a contagem é para terça-feira (29): solenidade dos 31 anos do município às 20h30 e show nacional do Ira! às 21h30, no Palco Central. Os detalhes estão nas matérias completas do Portal LivreSom.",
 "MANCHETES DA MADRUGADA: a madrugada não trouxe ocorrência grave nova confirmada nos 17 municípios da cobertura. O sábado deixou o vendaval com rajadas de 87 quilômetros por hora em Araranguá, destelhamentos e árvores caídas, e em Sombrio a estrutura da obra do Giassi desabou parcialmente com a ventania, sem pronunciamento oficial da empresa até o fechamento desta edição. As matérias completas e as atualizações estão no Portal LivreSom.",
 "HORÓSCOPO: as previsões deste domingo (27) para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status. Sem pregão no domingo: no último pregão, o de quarta-feira (23), o dólar fechou a 5 reais e 65 centavos, com a bolsa em alta de 0,63 por cento. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: domingo, 27 de dezembro de 2026, instável com temporal à tarde, máximas de 25 a 28 graus no Litoral e pico de retorno na BR-101 das 10h às 16h. Como o morador se protege: praia de manhã, distância de árvores e de fiação caída, registro da falta de energia nos canais oficiais da Celesc e acompanhamento das atualizações do Portal LivreSom ao longo do dia. Bom domingo a todas as famílias da AMESC.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, da Celesc, da Motiva Costeira, da Polícia Rodoviária Federal e das prefeituras de Balneário Gaivota e de Sombrio. Narração: repórter do Portal LivreSom.",
]
bd = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: domingo (27) instável, com temporal à tarde em Sombrio e Balneário Gaivota e pico de retorno na BR-101 — 27/12",
 "subtitulo": "Defesa Civil SC prevê máximas de 25°C a 28°C no Litoral e novos temporais à tarde; Gaivota teve comércio fechando mais cedo sem energia no sábado e BR-101 Sul tem pico de retorno das 10h às 16h",
 "resumo": "Domingo (27) em Sombrio e Balneário Gaivota: tempo instável com temporal à tarde, energia na Gaivota com canais de registro, retorno do feriado na BR-101, agenda da semana e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-27", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de domingo, 27 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, Celesc, Motiva Costeira, Polícia Rodoviária Federal e prefeituras de Balneário Gaivota e de Sombrio",
 "fontes": [
  {"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 361/2026, 27/12/2026 às 5h", "slug_curto": "TEMPO2026-27"},
  {"titulo": "Motiva Costeira — retorno do feriado de Natal na BR-101 Sul, pico no domingo (27) das 10h às 16h", "slug_curto": "BR1012026-02"},
  {"titulo": "Celesc — canais oficiais de atendimento e registro de falta de energia", "slug_curto": "CELESC2026-14"},
 ],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Sombrio · 27/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(bd["audio"], bd["titulo"] + ". " + " ".join(corpo))
dados.insert(1, bd)
print("topo:", [d["slug"] for d in dados[:4]])

# ---------- atualização energia na mesma URL (itens 837 + 840) ----------
slug_u = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
art = next(d for d in dados if d["slug"] == slug_u)
bloco = ("Atualização — 27/12/2026 hr06:00: a noite de sábado (26) foi de comércio fechando mais cedo na "
 "Avenida Santa Catarina, em Balneário Gaivota, por falta de energia. Segundo relatos de moradores e de "
 "perfis locais da cidade, restaurantes e bares da avenida ficaram sem luz em pleno sábado de temporada, "
 "e moradores de vários bairros relatavam mais de 12 horas sem energia desde os ventos fortes da manhã, "
 "cobrando previsão de retorno. O último balanço oficial segue o do painel Informa Celesc das 21h57 de "
 "sábado: 234 unidades consumidoras sem energia em Balneário Gaivota, 180 delas na Praia Sulmar e 53 na "
 "Praia da Lagoinha, com 1.180 unidades na Regional Criciúma. O Portal LivreSom atualizará esta matéria "
 "assim que a Celesc divulgar um novo balanço. Serviço — como registrar a falta de energia: telefone "
 "gratuito 0800 048 0196, com atendimento de emergência 24 horas; WhatsApp oficial (48) 99860-0067; "
 "aplicativo Celesc ou agência virtual; ou SMS para 48196 com as palavras SEM LUZ e o número da unidade "
 "consumidora, que fica na fatura. Guarde o número do protocolo: sem solução, o próximo passo é a "
 "Ouvidoria da Celesc, pelo 0800 048 3232, e depois a Agência Nacional de Energia Elétrica, a ANEEL, pelo "
 "telefone 167. Prejuízo com alimentos ou equipamentos: guarde fotos, notas e os horários da queda e do "
 "retorno da energia e procure o Procon pelo 151. Comentário em rede social não gera protocolo — o "
 "registro formal é o que coloca a sua unidade na fila de atendimento das equipes.")
validade = ("⏳ Validade deste serviço: domingo, 27/12/2026, com o último balanço oficial do painel Informa "
 "Celesc das 21h57 de sábado, 26/12/2026 (Gaivota com 234 unidades sem energia). Os canais de registro "
 "valem a qualquer hora. Confira a atualização mais recente antes de sair de casa.")
if not any(p.startswith("Atualização — 27/12/2026 hr06:00") for p in art["corpo"]):
    art["corpo"][0] = validade
    art["corpo"].insert(1, bloco)
art["titulo"] = "Balneário Gaivota: restaurantes da Av. Santa Catarina fecham mais cedo sem energia no sábado (26); veja como registrar a falta de luz"
art["subtitulo"] = "Relatos de moradores apontam mais de 12 horas sem energia em bairros da Gaivota; último balanço oficial da Celesc, das 21h57 de sábado, mostra 234 unidades sem luz na cidade, 180 na Praia Sulmar"
art["resumo"] = "Comércio da Av. Santa Catarina fechou mais cedo sem energia na noite de sábado (26) em Balneário Gaivota; veja os canais oficiais da Celesc para registrar a falta de luz e guardar o protocolo"
art["label"] = "Serviço · Balneário Gaivota · 26/12, 12:00 · atualizado 27/12, 06:00"
atuais = {f.get("slug_curto") for f in art.get("fontes") or []}
if "CELESC2026-14" not in atuais:
    art["fontes"] = [{"titulo": "Celesc — canais oficiais de atendimento e registro de falta de energia",
                      "slug_curto": "CELESC2026-14"}] + (art.get("fontes") or [])
audio_nome = slug_u + "-v12.mp3"
art["audio"] = audio_nome
audio(audio_nome, art["titulo"] + ". " + validade + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
pagina = gp.render_artigo(art, dados)
ancora = "<p>Atualização — 27/12/2026 hr06:00"
assert ancora in pagina, slug_u
pagina = pagina.replace(ancora, cards("💡 Falta de energia — como registrar na Celesc", [
 ("📞 0800 048 0196", "Emergência 24 horas, ligação gratuita; tenha o número da unidade consumidora"),
 ("💬 WhatsApp (48) 99860-0067", "Canal oficial da Celesc para registrar a falta de energia"),
 ("📱 SMS para 48196", "Envie SEM LUZ + número da unidade consumidora e guarde o protocolo"),
 ("⚖️ Sem solução?", "Ouvidoria da Celesc 0800 048 3232, depois ANEEL 167; prejuízo, Procon 151"),
]) + ancora, 1)
travas(pagina, slug_u)
(BASE / "noticias" / f"{slug_u}.html").write_text(pagina, encoding="utf-8")
print("pagina atualizada", slug_u, len(pagina))

# ---------- página Bom Dia + sitemaps + rodapé ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
pagina = gp.render_artigo(bd, dados)
ancora = "<p>TEMPO:"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("☀️ Bom dia, AMESC — domingo, 27/12/2026", [
 ("⛈️ Temporal à tarde", "Domingo instável, máximas de 25°C a 28°C no Litoral, segundo a Defesa Civil SC"),
 ("💡 Energia na Gaivota", "Comércio fechou mais cedo sem luz no sábado; registre no 0800 048 0196 da Celesc"),
 ("🛣️ Retorno na BR-101", "Pico neste domingo das 10h às 16h, segundo a Motiva Costeira"),
 ("🎂 Terça (29) na região", "Gaivota feriado do Dia do Município; Arroio do Silva 31 anos com show do Ira!"),
]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-27</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-27T06:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(bd['titulo'])}</news:title>\n"
 f"      <news:keywords>{bd['cidade']}, {bd['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
u_a = f"https://portal.livresom.com/noticias/{slug_u}.html"
sm = re.sub(r"(<loc>" + re.escape(u_a) + r"</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-27", sm)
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
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

idx_html = (BASE / "index.html").read_text(encoding="utf-8")
novo = re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/\d{4}\.", "Conteúdo atualizado em 27/12/2026.", idx_html, count=1)
assert novo != idx_html or "Conteúdo atualizado em 27/12/2026." in idx_html
(BASE / "index.html").write_text(novo, encoding="utf-8")
print("rodape index 27/12/2026")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art2 in (bd, art):
    mp3 = BASE / "audios" / art2["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[art2["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art2['audio']}"}
    print("home-audio", art2["slug"], ha[art2["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
