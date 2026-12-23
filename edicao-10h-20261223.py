#!/usr/bin/env python3
"""Edição 10h quarta 23/12/2026 — itens 695-698 da coleta 09:21 verificados nas fontes oficiais.
695 Gaivota bocha praiana (Gaiva TV) | 696 CIAP-Sul CAPS regional (Prefeitura de Turvo)
697 Arroio do Silva Leva e Traz (Prefeitura) | 698 Morro Grande Exatoria (Prefeitura).
699 Sicredi segurado (anúncio comercial sem cargos/prazo)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong — demais/Serviço
ESPORTE = "avocado_v2:vdc_13210_pt_br"         # Bantering Waterfall
SAUDE = "avocado_v2:qvd_03311"                 # Peculiar Root
TRANSITO = "avocado_v2:melody"                 # Dynamic Sparkler
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=None):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz or PADRAO],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert (voz or PADRAO) in x.stdout, "voz diferente da oficial"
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
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def salvar_webp(im, destino, teto=120000):
    if destino.exists():
        print("capa existe", destino.name); return
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_foto(src_rel, slug):
    src = ImageOps.exif_transpose(Image.open(BASE / src_rel)).convert("RGB").resize((1200, 675))
    salvar_webp(src, BASE / "images" / f"{slug}-20261223.webp")
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("og", og.name, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert dados[1]["slug"] == "sombrio-balneario-gaivota-alerta-laranja-inmet-tempestade-hoje-23-dezembro"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
novos = []

def base_art(slug, titulo, subtitulo, resumo, cidade, key, keys, cat, catkey, ordem,
             credito, alt, fonte, corpo):
    return {
     "slug": slug, "titulo": titulo, "subtitulo": subtitulo, "resumo": resumo,
     "cidade": cidade, "cidade_key": key, "cidades_keys": keys,
     "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-23", "hora": "10:00",
     "imagem": slug + "-20261223.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": credito, "imagem_tipo": "ilustrativa", "img_alt": alt,
     "fonte_nome": fonte, "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem,
     "label": f"{cat} · {cidade} · 23/12, 10:00", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": corpo,
    }

# ---------- 695 GAIVOTA BOCHA ----------
slug1 = "balneario-gaivota-campeonato-praiano-bocha-32-equipes-tercas"
assert slug1 not in slugs
capa_foto("instagram/capas-1000-20261223/media-generation-foto-jornal-stica-realista-hor-0-8aa8e0fa-0f83-497b-b32d-489803bee5e5.webp", slug1)
corpo1 = [
 "O Campeonato Praiano de Bocha de Balneário Gaivota reúne 32 equipes, com jogos todas as terças-feiras, dentro do calendário oficial de esportes de verão da Secretaria Municipal de Esportes. A competição movimenta as canchas da cidade durante a temporada e já teve rodada disputada no Bar do Dunga.",
 "Na rodada citada, a equipe da Secretaria de Esportes venceu a Inovar Márcio por 2 a 0 e empatou em 1 a 1 com a Daniel Construções, segundo a Gaiva TV, que acompanha o campeonato. É outra disputa, diferente do Campeonato de Bocha do Bar do Nelson, no Rio Novo, encerrado na sexta-feira (18) com o título da Elevadores Castelo, de Criciúma.",
 "Serviço — onde: canchas de Balneário Gaivota, com rodada no Bar do Dunga. Quando: jogos todas as terças-feiras, no calendário de verão da Secretaria de Esportes. Como o morador acompanha: prestigiando as rodadas nas canchas participantes. O Portal LivreSom atualiza esta matéria com a tabela, a classificação e a data da final assim que a Secretaria de Esportes divulgar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Gaiva TV. Narração: repórter do Portal LivreSom.",
]
a1 = base_art(slug1,
 "Balneário Gaivota: Campeonato Praiano de Bocha reúne 32 equipes com jogos às terças-feiras",
 "Disputa do calendário oficial de esportes de verão da Secretaria de Esportes teve rodada no Bar do Dunga, com vitória e empate da equipe da Secretaria",
 "Campeonato Praiano de Bocha de Balneário Gaivota reúne 32 equipes, com jogos às terças-feiras; no Bar do Dunga, a Secretaria venceu a Inovar Márcio por 2 a 0 e empatou com a Daniel Construções",
 "Balneário Gaivota", "gaivota", ["gaivota"], "Esporte", "esporte", ordem_max + 4,
 "Cancha de bocha coberta com jogadores e torcida em noite de campeonato. Imagem ilustrativa",
 "Cancha de bocha de areia coberta à noite, jogador lançando a bola e torcida sentada nos bancos laterais",
 "Gaiva TV (23/12/2026)", corpo1)
audio(a1["audio"], a1["titulo"] + ". " + " ".join(corpo1), voz=ESPORTE)
novos.append((a1, cards("🎱 Bocha praiana em Balneário Gaivota", [
 ("👥 32 equipes", "Campeonato Praiano de Bocha do calendário oficial de esportes de verão"),
 ("📅 Jogos às terças", "Rodadas todas as terças-feiras nas canchas da cidade"),
 ("🏟️ Bar do Dunga", "Secretaria de Esportes 2 x 0 Inovar Márcio e 1 x 1 Daniel Construções"),
 ("🏆 Final a divulgar", "Tabela, classificação e data da decisão serão atualizadas nesta matéria"),
]), "<p>O Campeonato Praiano de Bocha",
 f"https://portal.livresom.com/images/{slug1}-20261223.webp",
 f"https://portal.livresom.com/images/{slug1}-20261223-og.jpg"))

# ---------- 696 CIAP-SUL ----------
slug2 = "turvo-ermo-timbe-jacinto-diretoria-ciap-sul-caps-regional-ermo"
assert slug2 not in slugs
capa_foto("instagram/capas-1000-20261223/media-generation-foto-jornal-stica-realista-hor-0-18f138d9-bc6e-4d70-9820-984f67b2902a.webp", slug2)
corpo2 = [
 "Os municípios de Turvo, Ermo, Timbé do Sul e Jacinto Machado elegeram a primeira diretoria executiva do Consórcio Intermunicipal de Atenção Psicossocial, o CIAP-Sul. A assembleia geral foi realizada na terça-feira (22), na Prefeitura de Turvo, com os prefeitos dos quatro municípios.",
 "A diretoria ficou assim: presidente Vilmar Mafioletti, de Timbé do Sul; vice-presidente Paulo Della Vecchia, de Ermo; secretário Heriberto Afonso Schmidt, de Turvo; e conselheiro Sander Just, de Jacinto Machado, segundo a Prefeitura de Turvo.",
 "O consórcio foi instituído para construir e manter um Centro de Atenção Psicossocial, o CAPS, regional do SUS, custeado pelos quatro municípios. A sede será em Ermo, na BR-285, no Morro do Soares, atendendo aos quatro municípios. O CAPS acompanha, com equipe multiprofissional, pessoas em sofrimento psíquico grave, inclusive pelo uso de álcool e outras drogas.",
 "Serviço — onde: sede do CAPS regional em Ermo, na BR-285, Morro do Soares, para moradores de Turvo, Ermo, Timbé do Sul e Jacinto Machado. Quando: diretoria eleita em 22 de dezembro de 2026; a construção e o início do atendimento serão anunciados pelos municípios. Como o morador acessa: o atendimento do CAPS é pelo SUS, com encaminhamento da rede municipal de saúde. O Portal LivreSom atualiza esta matéria quando houver prazo da obra e do início do atendimento.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom.",
]
a2 = base_art(slug2,
 "Turvo, Ermo, Timbé do Sul e Jacinto Machado elegem diretoria do consórcio do CAPS regional com sede em Ermo",
 "Assembleia de terça-feira (22), em Turvo, escolheu a primeira diretoria do CIAP-Sul; CAPS regional do SUS será na BR-285, no Morro do Soares, em Ermo",
 "Quatro municípios elegeram a primeira diretoria do CIAP-Sul, consórcio que vai construir e manter o CAPS regional do SUS com sede em Ermo, na BR-285",
 "Ermo", "ermo", ["turvo", "ermo", "timbe-do-sul", "jacinto-machado"], "Saúde", "saude", ordem_max + 3,
 "Prefeitos em reunião oficial em sala de prefeitura. Imagem ilustrativa",
 "Quatro prefeitos reunidos em mesa de reunião de prefeitura, com documentos e bandeiras ao fundo",
 "Prefeitura de Turvo (23/12/2026)", corpo2)
audio(a2["audio"], a2["titulo"] + ". " + " ".join(corpo2), voz=SAUDE)
novos.append((a2, cards("🧠 CAPS regional do CIAP-Sul", [
 ("🗳️ Diretoria eleita", "Presidente Vilmar Mafioletti (Timbé do Sul); vice Paulo Della Vecchia (Ermo)"),
 ("📋 Secretaria e conselho", "Secretário Heriberto Afonso Schmidt (Turvo); conselheiro Sander Just (Jacinto Machado)"),
 ("📍 Sede em Ermo", "BR-285, Morro do Soares, atendendo aos quatro municípios"),
 ("🏥 Serviço do SUS", "CAPS com equipe multiprofissional, custeado pelos quatro municípios"),
]), "<p>Os municípios de Turvo",
 f"https://portal.livresom.com/images/{slug2}-20261223.webp",
 f"https://portal.livresom.com/images/{slug2}-20261223-og.jpg"))

# ---------- 697 LEva E TRAZ ----------
slug3 = "balneario-arroio-silva-leva-e-traz-sem-atendimento-natal-ano-novo"
assert slug3 not in slugs
capa_foto("instagram/capas-1000-20261223/media-generation-foto-jornal-stica-realista-hor-0-110218cb-ccf2-456e-9b19-f3ed69f56d58.webp", slug3)
corpo3 = [
 "⏳ Validade deste serviço: o aviso vale para os feriados de sexta-feira, 25/12/2026, e sexta-feira, 01/01/2027 (Prefeitura de Balneário Arroio do Silva). Depois disso, confira a atualização mais recente.",
 "A Prefeitura de Balneário Arroio do Silva avisou que o serviço de transporte Leva e Traz não terá atendimento nos feriados de 25 de dezembro, Natal, e 1º de janeiro, Ano Novo. Nos demais dias do período, o serviço funciona normalmente, seguindo a programação habitual.",
 "Pela programação divulgada, o Leva e Traz funciona nos dias 24, 26, 27, 28, 29, 30 e 31 de dezembro e também no dia 2 de janeiro. Só param os dois feriados: 25 de dezembro e 1º de janeiro.",
 "Serviço — onde: Balneário Arroio do Silva, na programação habitual do Leva e Traz. Quando: sem atendimento em 25 de dezembro de 2026 e 1º de janeiro de 2027; funcionamento normal nos dias 24, 26, 27, 28, 29, 30 e 31 de dezembro e 2 de janeiro. Como o morador acessa: nos pontos e horários habituais do serviço, nos dias em que ele funciona.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.",
]
a3 = base_art(slug3,
 "Balneário Arroio do Silva: Leva e Traz não funciona no Natal (25) e no Ano Novo (1º); veja os dias",
 "Prefeitura divulgou a programação do transporte no fim de ano: funciona de 24 a 31 de dezembro e em 2 de janeiro, e para só nos dois feriados",
 "Leva e Traz de Balneário Arroio do Silva não terá atendimento em 25 de dezembro e 1º de janeiro; nos demais dias do período funciona na programação habitual",
 "Balneário Arroio do Silva", "arroio-do-silva", ["arroio-do-silva"], "Trânsito", "transito", ordem_max + 2,
 "Micro-ônibus urbano em ponto de embarque em avenida de balneário. Imagem ilustrativa",
 "Micro-ônibus branco parado em ponto de ônibus arborizado, com passageiros embarcando",
 "Prefeitura de Balneário Arroio do Silva (23/12/2026)", corpo3)
audio(a3["audio"], a3["titulo"] + ". " + " ".join(corpo3), voz=TRANSITO)
novos.append((a3, cards("🚌 Leva e Traz no fim de ano", [
 ("🎄 25/12 não funciona", "Feriado de Natal, sem atendimento do Leva e Traz"),
 ("🎆 01/01 não funciona", "Feriado de Ano Novo, sem atendimento do Leva e Traz"),
 ("✅ Demais dias funciona", "24, 26, 27, 28, 29, 30 e 31/12 e 02/01 na programação habitual"),
 ("📍 Balneário Arroio do Silva", "Serviço municipal de transporte, nos pontos e horários habituais"),
]), "<p>⏳ Validade deste serviço",
 f"https://portal.livresom.com/images/{slug3}-20261223.webp",
 f"https://portal.livresom.com/images/{slug3}-20261223-og.jpg"))

# ---------- 698 MORRO GRANDE EXATORIA ----------
slug4 = "morro-grande-produtor-rural-redefinir-senha-exatoria-2026"
assert slug4 not in slugs
capa_foto("instagram/capas-1000-20261223/media-generation-foto-jornal-stica-realista-hor-0-a52d3f5f-02da-40fb-bd7b-86598d2acd0f.webp", slug4)
corpo4 = [
 "⏳ Validade deste serviço: a convocação é para regularizar a senha ainda em 2026 (Prefeitura de Morro Grande). Depois disso, confira a atualização mais recente.",
 "A Prefeitura de Morro Grande, pelo Setor de Exatoria, convocou todos os produtores rurais do município a comparecer ao setor para redefinir a senha de acesso dentro do novo padrão obrigatório. O atendimento é presencial, na Prefeitura de Morro Grande, na Rua Irmãos Bif, 50, no Centro.",
 "Segundo a prefeitura, é importante regularizar a senha ainda neste ano de 2026, especialmente para quem vai vender a safra já em janeiro, evitando bloqueios ou atrasos na emissão de notas fiscais. Para o atendimento, o produtor precisa levar um celular com acesso a um e-mail válido no aparelho.",
 "Serviço — onde: Setor de Exatoria, na Prefeitura de Morro Grande, Rua Irmãos Bif, 50, Centro. Quando: ainda em 2026, o quanto antes, principalmente para quem vende a safra em janeiro. Como o produtor acessa: presencialmente, levando celular com acesso a e-mail válido. O Portal LivreSom atualiza esta matéria se a prefeitura divulgar horários especiais de fim de ano para o setor.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Morro Grande. Narração: repórter do Portal LivreSom.",
]
a4 = base_art(slug4,
 "Morro Grande: produtor rural precisa redefinir senha na Exatoria ainda em 2026 para não travar nota fiscal da safra",
 "Prefeitura convocou todos os produtores rurais ao Setor de Exatoria, com celular e e-mail válido, para regularizar a senha no novo padrão obrigatório",
 "Produtores rurais de Morro Grande devem ir à Exatoria ainda em 2026 redefinir a senha de acesso, levando celular com e-mail válido, para não travar a nota fiscal da safra de janeiro",
 "Morro Grande", "morro-grande", ["morro-grande"], "Serviço", "servico", ordem_max + 1,
 "Produtor rural com celular sendo atendido em repartição municipal. Imagem ilustrativa",
 "Produtor rural de boné com celular na mão em balcão de atendimento de prefeitura",
 "Prefeitura de Morro Grande (23/12/2026)", corpo4)
audio(a4["audio"], a4["titulo"] + ". " + " ".join(corpo4))
novos.append((a4, cards("🚜 Produtor rural de Morro Grande", [
 ("🔑 Redefinir a senha", "Novo padrão obrigatório de acesso, no Setor de Exatoria"),
 ("📅 Ainda em 2026", "Principalmente para quem vende a safra já em janeiro"),
 ("📱 Leve o celular", "Com acesso a um e-mail válido no aparelho"),
 ("📍 Prefeitura de Morro Grande", "Rua Irmãos Bif, 50, Centro — atendimento presencial"),
]), "<p>⏳ Validade deste serviço",
 f"https://portal.livresom.com/images/{slug4}-20261223.webp",
 f"https://portal.livresom.com/images/{slug4}-20261223-og.jpg"))

for art, *_ in reversed(novos):
    dados.insert(2, art)
print("topo:", [d["slug"] for d in dados[:8]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, t_cards, ancora, img_url, og_url in novos:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, art["slug"]
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(img_url, og_url)
    travas(pagina, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-23T10:00:00-03:00</news:publication_date>\n"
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
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", removidos)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:8]])
