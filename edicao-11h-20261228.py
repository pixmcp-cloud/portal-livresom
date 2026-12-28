#!/usr/bin/env python3
"""Edição 11h segunda 28/12/2026 — itens 891-894 da coleta das 10:21,
legendas oficiais conferidas na íntegra no Instagram:
891 conta de água Sombrio/Gaivota, 892 praianos Gaivota,
893 Vila Nova Timbé do Sul, 894 Operação Pé na Areia Torres.
895 (Areias Claras, só veículo local), 897 (PCSC sem data) e demais
pendências seguem em apuração, sem publicar."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageFilter
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"
VOZ_ESPORTE = "avocado_v2:vdc_13210_pt_br"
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
    # recorta para 3:2 em torno do foco vertical, depois 1200x800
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
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

ARTIGOS = []

# ---------- 891: conta de água Sombrio + Gaivota ----------
slug = "sombrio-balneario-gaivota-conta-agua-esgoto-impostos-marco-2027"
corpo = [
 "Quem paga conta de água e esgoto em Sombrio e em Balneário Gaivota não precisa fazer nada agora: a mudança de impostos prevista pela Reforma Tributária foi adiada e só passa a valer em 1º de março de 2027. O aviso foi divulgado nesta segunda-feira (28) pela Sombrio Saneamento e pela Gaivota Saneamento, concessionárias dos dois municípios.",
 "Segundo as concessionárias, uma decisão do Supremo Tribunal Federal (STF), válida para todo o país, adiou o início da nova cobrança. Em Sombrio, a nova data foi fixada pela Deliberação ARIS nº 081/2026; em Balneário Gaivota, pela Deliberação ARIS nº 080/2026.",
 "Na prática, em janeiro e fevereiro de 2027 continua valendo a tabela tarifária atual, sem mudança na forma de cobrança. A partir de 1º de março, o PIS/Pasep e a Cofins saem da tarifa e a CBS, novo imposto da Reforma Tributária, passa a aparecer separada na conta de água e esgoto.",
 "Para o morador, o recado das empresas é simples: não é preciso procurar a concessionária nem fazer qualquer cadastro por causa da mudança. A alteração é na composição dos impostos exibida na fatura, e a primeira conta com a CBS separada deve ser a de março de 2027.",
 "Serviço — onde: contas de água e esgoto de Sombrio e de Balneário Gaivota. Quando: tabela atual em janeiro e fevereiro de 2027; nova cobrança a partir de 1º de março de 2027. Como o morador deve agir: nenhuma providência. Dúvidas em Sombrio: 0800 048 0820 (24 horas) ou (48) 99183-1580. Dúvidas em Balneário Gaivota: 0800 942 5572 ou (48) 99173-5908.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Sombrio Saneamento e da Gaivota Saneamento. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_SERVICO, "foto": "/tmp/ed1100/agua.jpg", "foco_y": 0.45,
 "ancora": "<p>Quem paga conta de água",
 "cards": ("💧 Conta de água e esgoto — o que muda", [
   ("1º de março de 2027", "Nova data da mudança de impostos na conta, em Sombrio e Balneário Gaivota"),
   ("Jan e fev/2027", "Segue valendo a tabela tarifária atual, sem mudança"),
   ("CBS separada", "PIS/Pasep e Cofins saem da tarifa e a CBS aparece separada na fatura"),
   ("✅ Nada a fazer", "O consumidor não precisa procurar a concessionária nem se cadastrar"),
 ]),
 "audio_extra": {"0800 048 0820": "zero oitocentos, zero quarenta e oito, zero oitocentos e vinte",
                 "(48) 99183-1580": "quatro oito, nove nove um oito três, um cinco oito zero",
                 "0800 942 5572": "zero oitocentos, nove quarenta e dois, cinco cinco sete dois",
                 "(48) 99173-5908": "quatro oito, nove nove um sete três, cinco nove zero oito"},
 "titulo": "Conta de água em Sombrio e Balneário Gaivota: mudança de impostos da Reforma Tributária só em 1º de março de 2027",
 "subtitulo": "Em janeiro e fevereiro segue a tabela atual; a partir de março, PIS/Pasep e Cofins saem da tarifa e a CBS aparece separada na fatura, sem o consumidor precisar fazer nada",
 "resumo": "Mudança de impostos na conta de água e esgoto de Sombrio e Balneário Gaivota foi adiada para 1º de março de 2027; em janeiro e fevereiro vale a tabela atual",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "imagem_credito": "Estação de tratamento da Sombrio Saneamento, em Sombrio. Foto: Sombrio Saneamento/divulgação",
 "img_alt": "Vista aérea da estação de tratamento de água da Sombrio Saneamento, com reservatório circular e prédios brancos entre árvores",
 "fonte_nome": "Sombrio Saneamento e Gaivota Saneamento",
 "fontes": [
  {"titulo": "Sombrio Saneamento — mudança de impostos na conta de água adiada para 1º de março de 2027 (Deliberação ARIS nº 081/2026)", "slug_curto": "SANEAMENTO2026-01"},
  {"titulo": "Gaivota Saneamento — mudança de impostos na conta de água adiada para 1º de março de 2027 (Deliberação ARIS nº 080/2026)", "slug_curto": "SANEAMENTO2026-02"},
 ],
 "corpo": corpo,
})

# ---------- 892: praianos Gaivota ----------
slug = "balneario-gaivota-praiano-futsal-futebol-areia-janeiro-2027"
corpo = [
 "O Verão 2027 de Balneário Gaivota já tem data para a bola rolar: o Praiano de Futsal começa em 4 de janeiro, com abertura oficial às 19h, e o Praiano de Futebol de Areia, na categoria Livre, estreia em 9 de janeiro. O calendário foi confirmado pela Secretaria Municipal de Esportes (SME) e divulgado pela Prefeitura nesta segunda-feira (28). A abertura do futsal foi antecipada em relação à programação do verão divulgada anteriormente, que previa o início em 6 de janeiro.",
 "No futsal, a Série Ouro tem chave única com B.Gaiva F.C., Made in Japa F.C., Pit Stop, Firo FC, Magnatas Futebol Clube e Amigos da Mika. A Série Prata reúne 15 equipes em quatro grupos, e o feminino tem seis equipes em dois grupos. As competições de futsal de base também têm previsão de início em janeiro, segundo a SME.",
 "A primeira rodada do futsal, em 4 de janeiro, abre às 19h30 com Amigo do Miko contra Pst. Ltda.; às 20h30, B. Gaiva F.C. enfrenta o Made in Japão Futebol Clube; e às 21h30, Magnus Futebol Clube encara o Firo FC, conforme a tabela divulgada pela Prefeitura.",
 "No Futebol de Areia, são 13 equipes em três grupos. A estreia, no sábado, 9 de janeiro, tem Cipó City FC contra Associação Atlética Master Gaivota às 15h, Made in Japão Futebol Clube contra Família Saideira às 16h e Santa Fé F.C. contra Turma do Ki Suco/Gaivota E.C. às 17h. No domingo, 10 de janeiro, jogam Resenha/Canto contra Juventus às 15h, Dasantigas contra Guarani EC às 16h e Dínamo Futebol Clube contra Baixadinha FC às 17h.",
 "Serviço — onde: Balneário Gaivota, nos locais indicados nas tabelas oficiais da Secretaria Municipal de Esportes (a programação do verão previa a Quadra Coberta Turimar para o futsal e a Passarela da 3ª Avenida para o futebol de areia). Quando: futsal a partir de 4 de janeiro de 2027, abertura às 19h; futebol de areia a partir de 9 de janeiro, às 15h. Como acompanhar: tabelas completas, horários, locais e resultados no portal da SME, em balneariogaivota.digital.esp.br.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota e da Secretaria Municipal de Esportes. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_ESPORTE, "foto": "/tmp/ed1100/futsal.jpg", "foco_y": 0.62,
 "ancora": "<p>O Verão 2027 de Balneário Gaivota",
 "cards": ("🏆 Praianos de Balneário Gaivota — Verão 2027", [
   ("⚽ 4 de janeiro, 19h", "Abertura oficial do Praiano de Futsal, com três jogos na primeira rodada"),
   ("🏖️ 9 de janeiro, 15h", "Estreia do Praiano de Futebol de Areia, categoria Livre"),
   ("Série Ouro", "B.Gaiva, Made in Japa, Pit Stop, Firo FC, Magnatas e Amigos da Mika"),
   ("📲 Tabelas oficiais", "Horários, locais e resultados no portal da Secretaria de Esportes"),
 ]),
 "audio_extra": {},
 "titulo": "Balneário Gaivota: Praiano de Futsal começa em 4 de janeiro e o de Futebol de Areia em 9 de janeiro",
 "subtitulo": "Secretaria de Esportes confirmou o calendário do Verão 2027, com abertura do futsal às 19h e três jogos na primeira rodada de cada competição",
 "resumo": "Praiano de Futsal de Balneário Gaivota abre em 4 de janeiro e o de Futebol de Areia em 9 de janeiro; veja os primeiros jogos e onde acompanhar as tabelas",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "imagem_credito": "Jogo do Praiano de Futsal de Balneário Gaivota em edição anterior. Foto: Banlek/divulgação",
 "img_alt": "Jogador de futsal de uniforme azul claro tentando uma bicicleta em quadra coberta, com o goleiro ao fundo",
 "fonte_nome": "Prefeitura de Balneário Gaivota e Secretaria Municipal de Esportes",
 "fontes": [
  {"titulo": "Prefeitura de Balneário Gaivota — Praiano de Futsal começa em 4 de janeiro e o de Futebol de Areia em 9 de janeiro", "slug_curto": "PRAIANO2027-01"},
  {"titulo": "Secretaria Municipal de Esportes de Balneário Gaivota — tabelas do Praiano de Futsal e do Futebol de Areia 2027", "slug_curto": "PRAIANO2027-02"},
 ],
 "corpo": corpo,
})

# ---------- 893: Timbé do Sul ----------
slug = "timbe-do-sul-pavimentacao-vila-nova-asfalto-fevereiro-2027"
corpo = [
 "A pavimentação asfáltica da comunidade de Vila Nova, em Timbé do Sul, avançou para a fase de terraplanagem, e a previsão da Prefeitura é começar a colocação do asfalto no início de fevereiro de 2027. A atualização da obra foi divulgada nesta segunda-feira (28).",
 "Executada pela empresa Líder Pavimentação, a obra integra o Programa Estrada Boa Rural e contempla 4,7 quilômetros de pavimentação, ligando a Vila Nova em direção à Vila Marchesini. É um trecho usado no dia a dia por moradores e para o escoamento da produção agrícola das comunidades rurais.",
 "Segundo a Prefeitura, o investimento deve melhorar a trafegabilidade e a segurança de quem passa pela estrada, além de facilitar o transporte da produção. “Nosso município é um canteiro de obras e estamos muito felizes de poder proporcionar isso à nossa população”, afirmou o prefeito Vilmar Maffiolette.",
 "Serviço — onde: estrada da Vila Nova em direção à Vila Marchesini, em Timbé do Sul, num trecho de 4,7 quilômetros. Quando: terraplanagem em andamento agora; início do asfalto previsto para o começo de fevereiro de 2027. Como afeta o morador: a estrada segue em obras, com máquinas e movimentação no trecho até a conclusão da pavimentação.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Timbé do Sul. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_SERVICO, "foto": "/tmp/ed1100/timbe.webp", "foco_y": 0.5,
 "ancora": "<p>A pavimentação asfáltica da comunidade",
 "cards": ("🛣️ Vila Nova, Timbé do Sul — a obra", [
   ("4,7 quilômetros", "Trecho da Vila Nova em direção à Vila Marchesini"),
   ("Fevereiro de 2027", "Previsão de início da colocação do asfalto"),
   ("Terraplanagem agora", "Fase atual dos trabalhos na estrada"),
   ("Estrada Boa Rural", "Programa da obra, executada pela Líder Pavimentação"),
 ]),
 "audio_extra": {},
 "titulo": "Timbé do Sul: pavimentação da Vila Nova avança e asfalto está previsto para fevereiro de 2027",
 "subtitulo": "Obra de 4,7 quilômetros em direção à Vila Marchesini está na terraplanagem, pelo Programa Estrada Boa Rural, segundo a Prefeitura",
 "resumo": "Pavimentação da Vila Nova, em Timbé do Sul, está na terraplanagem e o asfalto deve começar no início de fevereiro de 2027, num trecho de 4,7 km",
 "cidade": "Timbé do Sul", "cidade_key": "timbe-do-sul", "cidades_keys": ["timbe-do-sul"],
 "categoria": "Cidades", "categoria_key": "cidades",
 "imagem_credito": "Estrada da Vila Nova, em Timbé do Sul, em fase anterior da obra de pavimentação. Foto: SC Extremo Sul/divulgação",
 "img_alt": "Estrada rural de terra em obras na Vila Nova, em Timbé do Sul, com postes e campos dos dois lados",
 "fonte_nome": "Prefeitura de Timbé do Sul",
 "fontes": [
  {"titulo": "Prefeitura de Timbé do Sul — pavimentação da Vila Nova avança, asfalto previsto para fevereiro", "slug_curto": "TIMBE2026-01"},
 ],
 "corpo": corpo,
})

# ---------- 894: Torres ----------
slug = "torres-operacao-pe-na-areia-carrinhos-comercio-ilegal-orla"
corpo = [
 "A Operação Pé na Areia, da Prefeitura de Torres, apreendeu mais de 10 carrinhos de comércio ilegal na orla nos dias 25 e 26 de dezembro. O balanço da ação, realizada pela Diretoria de Fiscalização à beira-mar, foi divulgado nesta segunda-feira (28).",
 "A força-tarefa reuniu a Guarda Municipal de Patrimônio, a Vigilância Sanitária, a Secretaria de Obras e a Diretoria de Comunicação, com apoio da Brigada Militar. As equipes usaram drone para identificar com rapidez o comércio irregular na faixa de areia e coibir também a venda de produtos proibidos por lei.",
 "Segundo a Prefeitura, produtos vendidos sem procedência podem trazer riscos à saúde e à segurança de moradores e visitantes. A orientação para quem compra na praia é procurar vendedores com alvará e com o Selo Vendedor Legal, que identificam o comércio regularizado na orla.",
 "Serviço — onde: orla de Torres, na faixa de areia e no calçadão. Quando: operação realizada em 25 e 26 de dezembro, com balanço divulgado nesta segunda-feira (28). Como o visitante se protege: comprar apenas de vendedores com alvará e Selo Vendedor Legal; quem vende na orla deve manter a regularização junto à Prefeitura.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom.",
]
ARTIGOS.append({
 "slug": slug, "voz": VOZ_SERVICO, "foto": "/tmp/ed1100/torres3.webp", "foco_y": 0.45,
 "ancora": "<p>A Operação Pé na Areia",
 "cards": ("🏖️ Operação Pé na Areia — Torres", [
   ("Mais de 10 carrinhos", "Comércio ilegal apreendido na orla em dois dias"),
   ("25 e 26 de dezembro", "Dias da ação integrada à beira-mar"),
   ("Drone na fiscalização", "Identificação rápida do comércio irregular na areia"),
   ("✅ Selo Vendedor Legal", "Compre só de vendedor com alvará e selo na orla"),
 ]),
 "audio_extra": {},
 "titulo": "Torres: Operação Pé na Areia apreende mais de 10 carrinhos de comércio ilegal na orla",
 "subtitulo": "Ação integrada da Prefeitura com a Brigada Militar usou drone nos dias 25 e 26 de dezembro e orienta comprar só de vendedor com alvará e Selo Vendedor Legal",
 "resumo": "Operação Pé na Areia apreendeu mais de 10 carrinhos de comércio ilegal na orla de Torres em 25 e 26 de dezembro, com apoio da Brigada Militar e uso de drone",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Cidades", "categoria_key": "cidades",
 "imagem_credito": "Fiscalização do comércio na orla de Torres em operação anterior. Foto: Prefeitura de Torres/divulgação",
 "img_alt": "Agentes da Brigada Militar e da fiscalização abordando carrinho de comércio na orla de Torres, com banhistas ao redor",
 "fonte_nome": "Prefeitura de Torres",
 "fontes": [
  {"titulo": "Prefeitura de Torres — Operação Pé na Areia apreende mais de 10 carrinhos de comércio ilegal na orla", "slug_curto": "TORRES2026-06"},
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
     "slug": slug,
     "data": "2026-12-28", "hora": "11:00",
     "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
     "imagem_tipo": "foto", "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + (len(ARTIGOS) - i),
     "label": f"{a['categoria']} · {a['cidade']} · 28/12, 11:00", "data_cat": "", "data_city": "",
     **autor, "audio": slug + ".mp3",
     **a,
    }
    texto_audio = art["titulo"] + ". " + " ".join(art["corpo"])
    for k, v in extra.items():
        texto_audio = texto_audio.replace(k, v)
    audio(art["audio"], texto_audio, voz)
    novos.append((art, ancora, card))

for art, _, _ in reversed(novos):
    dados.insert(1, art)
print("topo:", [d["slug"] for d in dados[:7]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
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
     "      </news:publication>\n      <news:publication_date>2026-12-28T11:00:00-03:00</news:publication_date>\n"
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

idx_html = (BASE / "index.html").read_text(encoding="utf-8")
novo = re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/2026\.", "Conteúdo atualizado em 28/12/2026.", idx_html, count=1)
assert novo != idx_html or "Conteúdo atualizado em 28/12/2026." in idx_html
(BASE / "index.html").write_text(novo, encoding="utf-8")
print("rodape index 28/12/2026")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art, _, _ in novos:
    slug = art["slug"]; mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
