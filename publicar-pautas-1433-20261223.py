#!/usr/bin/env python3
"""Pautas e-mail Maikon 23/12/2026 14:33 — Sombrio Ata 28/2026 + Criciúma crédito MEI.
PNCP não abriu na leitura; itens específicos além do seixo rolado (confirmado em
extrato oficial DOM/SC da adesão da Gaivota) e data final de vigência omitidos."""
import html as H, importlib.util, json, re, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
TMP = BASE / ".tmp-pautas-1433-20261223"
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = agora.strftime("%H:%M")
print("hora editorial", HORA)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais categorias)

def audio(nome, texto):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert VOZ in x.stdout, "voz diferente da oficial: " + x.stdout[:200]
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
    assert "fonte.livresom.com/" in pagina, slug
    print("travas zeradas:", slug)

def capa(src_rel, slug):
    src = ImageOps.exif_transpose(Image.open(TMP / src_rel)).convert("RGB").resize((1200, 675))
    destino = BASE / "images" / f"{slug}-20261223.webp"
    if not destino.exists():
        for q in (80, 74, 68, 62, 56, 50, 44):
            src.save(destino, "WEBP", quality=q, method=6)
            if destino.stat().st_size <= 120000:
                break
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("capa", destino.name, destino.stat().st_size, "og", og.stat().st_size)

def fonte(assunto, titulo, url, slug):
    curto = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", assunto],
                           capture_output=True, text=True).stdout.strip()
    reg = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", curto,
                          titulo, url, slug], capture_output=True, text=True)
    print(reg.stdout, reg.stderr); assert reg.returncode == 0
    return {"titulo": titulo, "slug_curto": curto}

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
novos = []

def base_art(slug, titulo, subtitulo, resumo, cidade, cidade_key, cat, catkey, ordem,
             credito, alt, fonte_nome, fontes, corpo):
    return {
     "slug": slug, "titulo": titulo, "subtitulo": subtitulo, "resumo": resumo,
     "cidade": cidade, "cidade_key": cidade_key, "cidades_keys": [cidade_key],
     "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-23", "hora": HORA,
     "imagem": slug + "-20261223.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": credito, "imagem_tipo": "ilustrativa", "img_alt": alt,
     "fonte_nome": fonte_nome, "fontes": fontes, "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem,
     "label": f"{cat} · {cidade} · 23/12, {HORA}", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": corpo,
    }

# ---------- 1) SOMBRIO: ATA 28/2026 RENOVADA ----------
slug1 = "sombrio-ata-28-2026-renovada-12-meses-1-5-milhao-seixo-estradas-retroterra"
assert slug1 not in slugs
capa("media-generation-foto-jornal-stica-realista-for-0-3ec7d826-26f0-4778-a81b-6b7e627db64a.webp", slug1)
# documento oficial (anexo do e-mail) recortado no trecho do ato
doc_dest = BASE / "images" / f"{slug1}-documento-20261223.webp"
if not doc_dest.exists():
    doc = Image.open(Path.home() / "workspace/muse-mail/attachments/Sombrio_ata28_2026_documento.png").convert("RGB")
    w, h = doc.size
    doc = doc.crop((0, 0, w, int(h * 0.52))).resize((900, int(900 * h * 0.52 / w)))
    doc.save(doc_dest, "WEBP", quality=80, method=6)
print("documento", doc_dest.name, doc_dest.stat().st_size)
fontes1 = [
 fonte("ATA2026", "Diário Oficial dos Municípios de Santa Catarina — 1º Termo Aditivo à Ata de Registro de Preços nº 28/2026, Prefeitura de Sombrio (ato 9167422, 23/12/2026)",
       "https://diariomunicipal.sc.gov.br/arquivosbd/atos/2026/12/1797943664_20052d442caa_publicacaodaretroterra22.pdf", slug1),
 fonte("ATA2026", "Portal Nacional de Contratações Públicas (PNCP) — contratação da Prefeitura de Sombrio que originou a Ata nº 28/2026",
       "https://pncp.gov.br/app/editais/82963216000117/2026/126", slug1),
 fonte("ATA2026", "Diário Oficial dos Municípios de Santa Catarina — extrato do Contrato nº 54/2026/PMBG, adesão de Balneário Gaivota à Ata nº 028/2026 de Sombrio para seixo rolado (29/06/2026)",
       "https://diariomunicipal.sc.gov.br/arquivosbd/atos/2026/06/1782829083_extrato_de_cont._n_0542026_pref.pdf", slug1),
]
corpo1 = [
 "A Prefeitura de Sombrio prorrogou antecipadamente, por mais 12 meses, a Ata de Registro de Preços nº 28/2026, no valor de R$ 1.500.490,00. O 1º termo aditivo foi assinado na terça-feira, 22 de dezembro, pela prefeita Gislane Dias da Cunha e publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina. A detentora da ata é a Retroterra Transporte Rodoviário e Terraplanagem Ltda.",
 "Além da prorrogação da vigência, o aditivo renova os quantitativos originalmente registrados dos itens da cláusula terceira da ata. No item 5, o saldo remanescente de 1.599 metros cúbicos é substituído por 1.875 metros cúbicos, sem cumulação com eventuais saldos anteriores. O ato segue o Decreto Municipal nº 143/2026 e o Parecer Jurídico Complementar de 17 de dezembro de 2026.",
 "A ata nasceu do Pregão Eletrônico nº 060/2026 da Prefeitura de Sombrio e inclui o fornecimento de seixo rolado, material usado na base e na manutenção de estradas: em junho deste ano, a Prefeitura de Balneário Gaivota aderiu à mesma ata, como órgão não participante, para comprar seixo rolado destinado à recuperação e pavimentação da Avenida Brasília.",
 "Na prática, a renovação mantém os preços e os quantitativos registrados disponíveis para o município contratar conforme a demanda, pelo período prorrogado. Não é uma nova licitação nem comprova, por si só, gasto realizado, entrega de material ou contratação de uma obra específica: cada fornecimento depende de contratação própria, com o respectivo empenho.",
 "O Portal LivreSom acompanha as contratações feitas a partir da ata renovada e atualiza esta matéria quando houver novo ato oficial sobre fornecimentos ou obras atendidas pelo registro.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
a1 = base_art(slug1,
 "Sombrio renova por 12 meses ata de R$ 1,5 milhão para seixo e materiais de estradas",
 "1º termo aditivo à Ata de Registro de Preços nº 28/2026, com a Retroterra, foi assinado em 22 de dezembro e publicado nesta quarta (23) no Diário Oficial; quantitativos originais foram renovados",
 "Prefeitura de Sombrio prorrogou antecipadamente por 12 meses a Ata de Registro de Preços nº 28/2026, de R$ 1.500.490,00, com a Retroterra, renovando os quantitativos dos itens registrados",
 "Sombrio", "sombrio", "Cidade", "cidade", ordem_max + 2,
 "Estrada de terra recebendo seixo rolado com motoniveladora e caminhão basculante. Imagem ilustrativa",
 "Estrada vicinal de terra com seixo rolado espalhado sobre a pista, motoniveladora amarela e caminhão basculante descarregando material",
 "Diário Oficial dos Municípios de Santa Catarina — 1º Termo Aditivo à Ata de Registro de Preços nº 28/2026, Prefeitura de Sombrio (ato 9167422, 23/12/2026)",
 fontes1, corpo1)
audio(a1["audio"],
 "Sombrio renova por doze meses ata de um milhão e meio de reais para seixo e materiais de estradas. "
 + " ".join(corpo1).replace("R$ 1.500.490,00", "um milhão, quinhentos mil, quatrocentos e noventa reais")
 .replace("1.599", "mil quinhentos e noventa e nove").replace("1.875", "mil oitocentos e setenta e cinco")
 .replace("nº", "número"))
novos.append((a1, cards("🛣️ Ata renovada em Sombrio — o que muda", [
 ("💰 R$ 1.500.490,00", "Valor do 1º termo aditivo à Ata de Registro de Preços nº 28/2026"),
 ("📅 Mais 12 meses", "Prorrogação antecipada da vigência, assinada em 22 de dezembro e publicada em 23 de dezembro no Diário Oficial"),
 ("🚛 Retroterra", "Retroterra Transporte Rodoviário e Terraplanagem Ltda. é a detentora da ata, originada no Pregão Eletrônico nº 060/2026"),
 ("🪨 Quantitativos renovados", "Itens da cláusula terceira com os quantitativos originais; no item 5, 1.875 m³ substituem o saldo de 1.599 m³, sem cumular saldos"),
 ("⚠️ Não é obra contratada", "Registro de preços é fornecimento conforme a demanda — não comprova gasto, entrega ou obra específica"),
]), "<p>A Prefeitura de Sombrio prorrogou"))

# ---------- 2) CRICIÚMA: 70 ENCAMINHAMENTOS DE CRÉDITO A MEIs ----------
slug2 = "criciuma-credito-mei-70-encaminhamentos-5-mil-4-janeiro-2027"
assert slug2 not in slugs
capa("media-generation-foto-jornal-stica-realista-for-0-85338ae2-38ad-4d29-8e3b-ba726368a9bd.webp", slug2)
fontes2 = [
 fonte("CREDITO2027", "Prefeitura de Criciúma — Criciúma + Crédito disponibilizará 70 vagas para MEIs em janeiro de 2027 (21/12/2026)",
       "https://criciuma.sc.gov.br/noticia/criciuma-credito-disponibilizara-70-vagas-para-meis-em-janeiro-de-2027/20186", slug2),
]
corpo2 = [
 "Microempreendedores individuais de Criciúma terão 70 novos encaminhamentos para financiamento de até R$ 5 mil pelo programa Criciúma + Crédito. O atendimento será no dia 4 de janeiro de 2027, das 8h às 17h, na Casa do Empreendedor, no segundo piso do Paço Municipal Marcos Rovaris, conforme a Prefeitura de Criciúma. Os encaminhamentos serão destinados aos primeiros interessados que comparecerem, por ordem de chegada.",
 "Para participar, o MEI precisa estar com a documentação regularizada. O cadastro e a análise de crédito são feitos pela Credisol, instituição financeira parceira do município no programa — ou seja, o encaminhamento não garante a aprovação do financiamento, que depende da análise.",
 "O crédito é de até R$ 5 mil, sem cobrança de juros, com pagamento em oito parcelas. Quem pagar as seis primeiras parcelas em dia recebe subsídio integral nas duas últimas: a sétima é custeada pela Prefeitura de Criciúma e a oitava pelo programa estadual Juro Zero. Não é empréstimo a fundo perdido: o valor contratado é pago pelo microempreendedor, com o incentivo à pontualidade nas duas parcelas finais.",
 "Segundo a Prefeitura, o recurso pode ser usado como capital de giro, na ampliação da estrutura do estabelecimento ou no pagamento de fornecedores. Somente em 2026, mais de 700 microempreendedores foram beneficiados pelo programa, que movimentou cerca de R$ 3,7 milhões na economia local, com inadimplência zerada, conforme o secretário municipal de Desenvolvimento Econômico, Indústria, Comércio e Serviços, Thiago Rocha Fabris. O prefeito Vagner Espindola afirmou que a continuidade do programa reforça o compromisso do município com os pequenos negócios.",
 "⏳ Validade desta informação: o atendimento dos 70 encaminhamentos acontece em 4 de janeiro de 2027, das 8h às 17h, na Casa do Empreendedor de Criciúma, por ordem de chegada. O Portal LivreSom atualiza esta matéria no dia do atendimento, com o resultado da procura.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Criciúma. Narração: repórter do Portal LivreSom.",
]
a2 = base_art(slug2,
 "Criciúma terá 70 encaminhamentos de crédito de até R$ 5 mil para MEIs em 4 de janeiro",
 "Atendimento do programa Criciúma + Crédito será na Casa do Empreendedor, das 8h às 17h, por ordem de chegada; análise de crédito é da Credisol e o encaminhamento não garante aprovação",
 "Programa Criciúma + Crédito disponibiliza 70 encaminhamentos para MEIs em 4 de janeiro de 2027, com crédito de até R$ 5 mil sem juros, em oito parcelas, na Casa do Empreendedor",
 "Criciúma", "criciuma", "Economia", "economia", ordem_max + 1,
 "Atendimento a microempreendedores em balcão de serviço público, com pessoas aguardando com documentos. Imagem ilustrativa",
 "Atendente conversando com microempreendedor em balcão de atendimento, com outras pessoas aguardando sentadas com documentos nas mãos",
 "Prefeitura de Criciúma (21/12/2026)",
 fontes2, corpo2)
audio(a2["audio"],
 "Criciúma terá setenta encaminhamentos de crédito de até cinco mil reais para microempreendedores individuais em quatro de janeiro. "
 + " ".join(corpo2).replace("R$ 5 mil", "cinco mil reais").replace("R$ 3,7 milhões", "três milhões e setecentos mil reais")
 .replace("MEI", "microempreendedor individual").replace("MEIs", "microempreendedores individuais")
 .replace("⏳ ", ""))
novos.append((a2, cards("💳 Crédito para MEIs em Criciúma — como funciona", [
 ("📅 4 de janeiro de 2027", "Atendimento das 8h às 17h, na Casa do Empreendedor, 2º piso do Paço Municipal Marcos Rovaris"),
 ("🎟️ 70 encaminhamentos", "Para os primeiros interessados que comparecerem, por ordem de chegada"),
 ("💰 Até R$ 5 mil, sem juros", "Pagamento em oito parcelas; vale para capital de giro, ampliação da estrutura e pagamento de fornecedores"),
 ("✅ 6 parcelas em dia", "Quem paga as seis primeiras em dia tem a sétima subsidiada pela Prefeitura e a oitava pelo programa estadual Juro Zero"),
 ("📄 Quem pode", "MEI com a documentação regularizada; cadastro e análise de crédito pela Credisol — encaminhamento não garante aprovação"),
]), "<p>Microempreendedores individuais de Criciúma"))

for art, *_ in reversed(novos):
    dados.insert(1, art)
print("topo:", [d["slug"] for d in dados[:6]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, t_cards, ancora in novos:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, art["slug"]
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    if art["slug"] == slug1:
        galeria = (f'<figure style="margin:18px 0"><img src="/images/{slug1}-documento-20261223.webp" '
         'alt="Reprodução do 1º Termo Aditivo à Ata de Registro de Preços nº 28/2026 da Prefeitura de Sombrio" '
         'style="width:100%;height:auto;border-radius:14px" loading="lazy">'
         '<figcaption style="font-size:.9rem;opacity:.8;margin-top:6px">Reprodução do termo aditivo publicado no '
         'Diário Oficial dos Municípios de Santa Catarina. Crédito: Prefeitura de Sombrio / DOM-SC</figcaption></figure>')
        ancora2 = "<p>Na prática, a renovação"
        assert ancora2 in pagina
        pagina = pagina.replace(ancora2, galeria + ancora2, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
    travas(pagina, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>",
            f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n"
            "    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n"
     f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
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
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
print("HORA_FINAL", HORA)
