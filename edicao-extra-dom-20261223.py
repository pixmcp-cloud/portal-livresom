#!/usr/bin/env python3
"""Edição extra 23/12/2026 — três pautas do Diário Oficial dos Municípios de SC
publicadas em 22/12, conferidas nos documentos oficiais e sem duplicidade na main:
Sombrio 57 vagas efetivas (LC 105/2026), orçamento de Sombrio 2027 (Lei 2837/2026)
e ata de manutenção predial de Balneário Gaivota (Ata 33/2026/PMBG)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong — demais/Serviço/Cidade
POLITICA = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"  # Irked Stewpot
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = agora.strftime("%H:%M")
assert agora.strftime("%Y-%m-%d") == "2026-12-23"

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
     "data": "2026-12-23", "hora": HORA,
     "imagem": slug + "-20261223.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": credito, "imagem_tipo": "ilustrativa", "img_alt": alt,
     "fonte_nome": fonte, "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem,
     "label": f"{cat} · {cidade} · 23/12, {HORA}", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": corpo,
    }

FONTE = "Diário Oficial dos Municípios de Santa Catarina (22/12/2026)"

# ---------- 1. SOMBRIO 57 VAGAS ----------
slug1 = "sombrio-lei-cria-57-vagas-efetivas-concurso-sem-edital"
assert slug1 not in slugs
capa_foto(".tmp-pautas-dom-20261223/capas/media-generation-foto-jornal-stica-realista-hor-0-b7dcaa7e-7570-4e8d-abbe-32c5d8b1c355.webp", slug1)
corpo1 = [
 "Sombrio criou 57 vagas efetivas no quadro de pessoal da Prefeitura. A Lei Complementar 105/2026, publicada no Diário Oficial dos Municípios de Santa Catarina na terça-feira (22) e já em vigor, abre 55 vagas em cargos que já existem e cria outras 2 para médico-veterinário de 20 horas semanais.",
 "Os maiores quantitativos são para a rua e para as obras: 15 vagas de motorista e 15 de operador de equipamentos. Na área social e da saúde mental, são 4 vagas de assistente social, de 30 horas, e 3 de psicólogo. Também entram 3 vagas de arquiteto, 2 de advogado de 10 horas, 2 de engenheiro civil, 2 de engenheiro agrimensor, 2 de fisioterapeuta de 20 horas e 2 de recepcionista.",
 "Completam a lista 1 vaga de agente de controle interno, 1 de bibliotecário, 1 de contador, 1 de agente de trânsito e 1 de coveiro. Com as novas vagas, por exemplo, o quadro passa a prever 44 motoristas, 35 operadores de equipamentos, 10 assistentes sociais e 10 psicólogos.",
 "A mesma lei fixa o vencimento do cargo de contador em R$ 6.307,18, com aplicação aos atuais ocupantes a partir da vigência, sem pagamento de diferenças de período anterior. O cargo de coveiro também sai da lista de cargos que seriam extintos quando vagassem, ou seja, a função continua no quadro municipal.",
 "Atenção para quem procura emprego público: a lei cria as vagas, mas ainda não é o edital do concurso. O preenchimento será gradual, por concurso público de provas ou de provas e títulos, conforme a necessidade do serviço, a disponibilidade orçamentária e financeira e os limites de despesa com pessoal da Lei de Responsabilidade Fiscal. Não é o mesmo que os processos seletivos temporários já divulgados pelo município.",
 "Serviço — onde: Prefeitura de Sombrio, quadro de pessoal municipal. Quando: lei em vigor desde a publicação, em 22 de dezembro de 2026; edital do concurso ainda não foi confirmado. Como o candidato participa: aguardando a publicação do edital, que trará cargos, requisitos, inscrições e datas das provas. O Portal LivreSom atualiza esta matéria assim que o edital sair.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
a1 = base_art(slug1,
 "Sombrio cria 57 vagas efetivas por lei, com 15 motoristas e 15 operadores; concurso ainda não tem edital",
 "Lei Complementar 105/2026 já está em vigor e abre vagas também para assistente social, arquiteto e psicólogo; preenchimento será gradual, por concurso público",
 "Sombrio criou 57 vagas efetivas, entre elas 15 de motorista e 15 de operador de equipamentos; a lei já vigora, mas o edital do concurso ainda não foi publicado",
 "Sombrio", "sombrio", ["sombrio"], "Serviço", "servico", ordem_max + 3,
 "Candidatos aguardando em frente a prédio de prefeitura, com ônibus e escavadeira ao fundo. Imagem ilustrativa",
 "Fila de candidatos com pastas de documentos em frente a prefeitura de cidade pequena, ônibus municipal e escavadeira ao fundo",
 FONTE, corpo1)
audio(a1["audio"], a1["titulo"] + ". " + " ".join(corpo1))
novos.append((a1, cards("💼 As 57 vagas de Sombrio", [
 ("🚌 15 motoristas", "E mais 15 operadores de equipamentos: os maiores quantitativos da lei"),
 ("🤝 Social e saúde mental", "4 assistentes sociais, 3 psicólogos e 2 fisioterapeutas de 20 horas"),
 ("🏗️ Nível superior", "3 arquitetos, 2 advogados, 2 engenheiros civis e 2 agrimensores"),
 ("🐾 Médico-veterinário", "2 vagas novas de 20 horas semanais no quadro municipal"),
 ("⚠️ Sem edital ainda", "A lei cria as vagas; o concurso será gradual e o edital ainda não saiu"),
]), "<p>Sombrio criou 57 vagas",
 f"https://portal.livresom.com/images/{slug1}-20261223.webp",
 f"https://portal.livresom.com/images/{slug1}-20261223-og.jpg"))

# ---------- 2. SOMBRIO ORÇAMENTO 2027 ----------
slug2 = "sombrio-orcamento-2027-196-milhoes-saude-41-milhoes"
assert slug2 not in slugs
capa_foto(".tmp-pautas-dom-20261223/capas/media-generation-foto-jornal-stica-realista-hor-0-fe20cf8a-3f2b-4207-9990-cb2140748442.webp", slug2)
corpo2 = [
 "Sombrio terá um orçamento de R$ 196.070.282,00 em 2027. É o que fixa a Lei 2837/2026, a Lei Orçamentária Anual do município, publicada no Diário Oficial dos Municípios de Santa Catarina na terça-feira (22) e válida a partir de 1º de janeiro de 2027.",
 "Do total previsto, R$ 149.707.602,00 ficam com a Prefeitura, R$ 41.262.680,00 com o Fundo Municipal de Saúde e R$ 5.100.000,00 com a Câmara de Vereadores. A saúde, portanto, concentra cerca de um quinto de todo o orçamento municipal do ano que vem.",
 "Por tipo de despesa, o plano reserva R$ 164.553.062,00 para despesas correntes, das quais R$ 98.292.377,00 são para pessoal e encargos sociais, ou seja, a folha e seus encargos. Para investimentos, a previsão é de R$ 26.417.220,00, além de R$ 5.000.000,00 para amortização da dívida, R$ 4.000.000,00 de juros e encargos e R$ 100.000,00 de reserva de contingência.",
 "Do lado da receita, a maior parte vem de transferências correntes, estimadas em R$ 138.803.413,00, seguidas pela receita tributária própria, de R$ 31.998.927,00. A lei também prevê R$ 19.575.000,00 de receitas de capital, sendo R$ 10.000.000,00 de operações de crédito e R$ 9.575.000,00 de transferências de capital.",
 "Os valores são a previsão aprovada para 2027, não o gasto já realizado. Ao longo do ano, a execução depende da arrecadação e pode ter remanejamentos e créditos suplementares, que a própria lei autoriza dentro de limites. É esse orçamento que vai bancar, no ano que vem, serviços como saúde, educação, obras e o funcionamento da Prefeitura e da Câmara.",
 "Serviço — onde: município de Sombrio, Prefeitura, Fundo Municipal de Saúde e Câmara. Quando: orçamento válido para todo o exercício de 2027, a partir de 1º de janeiro. Como o morador acompanha: pela execução ao longo do ano, nos relatórios e no Portal da Transparência do município. O Portal LivreSom volta ao tema nos fechamentos de 2027, comparando o previsto com o realizado.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
a2 = base_art(slug2,
 "Sombrio fixa orçamento de R$ 196 milhões para 2027, com R$ 41,3 milhões para a saúde",
 "Lei Orçamentária Anual publicada no Diário Oficial prevê R$ 149,7 milhões para a Prefeitura, R$ 5,1 milhões para a Câmara e R$ 26,4 milhões em investimentos",
 "Orçamento de Sombrio para 2027 é de R$ 196.070.282,00: Prefeitura com R$ 149,7 milhões, Fundo de Saúde com R$ 41,3 milhões e Câmara com R$ 5,1 milhões",
 "Sombrio", "sombrio", ["sombrio"], "Política", "politica", ordem_max + 2,
 "Mesa de reunião com calculadora, planilhas e cofrinho, com prédio municipal ao fundo. Imagem ilustrativa",
 "Mesa de prefeitura com calculadora, planilhas orçamentárias, cofrinho e prédio municipal visto pela janela",
 FONTE, corpo2)
audio(a2["audio"], a2["titulo"] + ". " + " ".join(corpo2), voz=POLITICA)
novos.append((a2, cards("💰 Orçamento de Sombrio em 2027", [
 ("🧾 R$ 196,07 milhões", "Total previsto na Lei 2837/2026, válida a partir de 1º de janeiro de 2027"),
 ("🏛️ Prefeitura: R$ 149,71 mi", "Maior fatia do orçamento municipal do ano que vem"),
 ("🏥 Saúde: R$ 41,26 mi", "Fundo Municipal de Saúde, cerca de um quinto do total"),
 ("🗳️ Câmara: R$ 5,10 mi", "Orçamento do Legislativo municipal para 2027"),
 ("🏗️ Investimentos: R$ 26,42 mi", "Pessoal e encargos somam R$ 98,29 milhões previstos"),
]), "<p>Sombrio terá um orçamento",
 f"https://portal.livresom.com/images/{slug2}-20261223.webp",
 f"https://portal.livresom.com/images/{slug2}-20261223-og.jpg"))

# ---------- 3. GAIVOTA ATA MANUTENÇÃO ----------
slug3 = "balneario-gaivota-ata-1-35-milhao-manutencao-predios-publicos"
assert slug3 not in slugs
capa_foto(".tmp-pautas-dom-20261223/capas/media-generation-foto-jornal-stica-realista-hor-0-4baafca0-68e1-42a0-a5bf-f820db2f1967.webp", slug3)
corpo3 = [
 "Balneário Gaivota registrou uma ata de preços de R$ 1.347.400,00 para a manutenção dos prédios públicos do município. O extrato da Ata de Registro de Preços nº 33/2026/PMBG, do processo licitatório 088/2026, foi publicado no Diário Oficial dos Municípios de Santa Catarina na terça-feira (22), com a empresa BS7 Empreendimentos Ltda. como detentora da ata.",
 "O registro é por percentual de desconto por lote e serve para futura e eventual contratação, sob demanda, de serviços comuns de engenharia de manutenção predial. Entram no pacote o fornecimento de materiais, peças e equipamentos e a mão de obra, para imóveis ligados às secretarias municipais de Administração e Finanças, Saúde e Educação.",
 "Na prática, a ata deixa o preço registrado para a Prefeitura chamar a empresa quando um prédio dessas áreas precisar de manutenção, sem abrir uma licitação nova a cada serviço. A vigência é de um ano, contada do primeiro dia útil seguinte à divulgação no Diário Oficial.",
 "O valor de R$ 1.347.400,00 é o total registrado na ata, não um gasto já feito. Quanto será efetivamente contratado e pago depende das ordens de serviço que a Prefeitura emitir durante a vigência. O Portal LivreSom acompanha as contratações e os pagamentos dessa ata e atualiza esta matéria quando houver ordem de serviço confirmada.",
 "Serviço — onde: prédios municipais de Balneário Gaivota ligados à Administração e Finanças, à Saúde e à Educação. Quando: ata válida por um ano a partir do primeiro dia útil após a divulgação, em 22 de dezembro de 2026. Como o morador acompanha: pelas ordens de serviço e pagamentos que forem publicados durante a vigência.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
a3 = base_art(slug3,
 "Balneário Gaivota registra ata de R$ 1,35 milhão para manutenção de prédios públicos",
 "Ata de Registro de Preços 33/2026, com a BS7 Empreendimentos, vale por um ano para serviços sob demanda nas áreas de administração, saúde e educação",
 "Ata de R$ 1.347.400,00 deixa registrada a manutenção predial sob demanda em Balneário Gaivota, com materiais e mão de obra, por um ano",
 "Balneário Gaivota", "gaivota", ["gaivota"], "Cidade", "cidade", ordem_max + 1,
 "Equipe de manutenção em andaime na fachada de prédio público em cidade litorânea. Imagem ilustrativa",
 "Trabalhadores com capacetes e coletes em andaime na fachada de prédio público, com o mar ao fundo",
 FONTE, corpo3)
audio(a3["audio"], a3["titulo"] + ". " + " ".join(corpo3))
novos.append((a3, cards("🔧 Manutenção predial na Gaivota", [
 ("🧾 R$ 1.347.400,00", "Valor total registrado na Ata 33/2026/PMBG, processo 088/2026"),
 ("🏢 BS7 Empreendimentos", "Empresa detentora da ata, por percentual de desconto por lote"),
 ("🏥 Saúde e educação", "Prédios da Administração e Finanças, da Saúde e da Educação"),
 ("🧰 Materiais e mão de obra", "Serviços de manutenção predial sob demanda, com peças e equipamentos"),
 ("📅 Vale por um ano", "Do primeiro dia útil após a divulgação no Diário Oficial, em 22/12"),
]), "<p>Balneário Gaivota registrou",
 f"https://portal.livresom.com/images/{slug3}-20261223.webp",
 f"https://portal.livresom.com/images/{slug3}-20261223-og.jpg"))

for art, *_ in reversed(novos):
    dados.insert(2, art)
print("topo:", [d["slug"] for d in dados[:8]], "hora", HORA)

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
     "      </news:publication>\n" f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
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
