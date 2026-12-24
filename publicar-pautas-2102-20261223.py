#!/usr/bin/env python3
"""Publica 23/12/2026 (pautas do Maikon por e-mail 21h02): São João do Sul reconhece crise
da bananicultura por 180 dias (Decreto 155/2026, DOM/SC 9175007; Epagri/Cepa boletim 162)
+ Santa Rosa do Sul contrata ampliação do Café Colonial por R$ 266.107,99 (contrato 536/2026,
DOM/SC 9174941)."""
import html as H, importlib.util, json, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ATT = Path.home() / "workspace/muse-mail/attachments"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais editorias)
from datetime import timezone
AGORA = datetime.now(timezone(timedelta(hours=-3)))
H1 = AGORA.strftime("%H:%M"); H2 = (AGORA - timedelta(minutes=2)).strftime("%H:%M")
print("horas", H1, H2)

def audio(mp3nome, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:160]); assert x.returncode == 0 and bruto.exists(), x.stderr[:300]
    assert VOZ in x.stdout
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#064e3b,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,78,59,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens: c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(p):
    for m in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div",
              "&lt;h2", "/leitor-noticias.", "/portal-player-editorial.",
              "inteligência artificial", "gerada por IA", "gerado por IA"):
        assert m not in p, m
    assert "/portal-leitor-compacto.css?v=4" in p and p.count('name="portal:audio"') == 1

def capa(slug, origem):
    src = ImageOps.exif_transpose(Image.open(origem)).convert("RGB")
    w, h = src.size; alvo = int(w * 9 / 16)
    topo = max(0, min(h - alvo, int((h - alvo) * 0.4))) if h > alvo else 0
    im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675))
    dest = BASE / "images" / f"{slug}-20261223.webp"
    if not dest.exists():
        for q in (80, 74, 68, 62, 56, 50, 44, 38):
            im.save(dest, "WEBP", quality=q, method=6)
            if dest.stat().st_size <= 140000: break
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists(): im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
    print("capa", slug, dest.stat().st_size, "og", og.stat().st_size)

def fonte_curta(assunto, titulo, url, slug):
    reg = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
    for k, v in reg.get("links", {}).items():
        if v.get("materia") == slug and v.get("url") == url: return k
    sc = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", assunto],
                        capture_output=True, text=True).stdout.strip()
    r = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", sc, titulo, url, slug],
                       capture_output=True, text=True)
    print(r.stdout, r.stderr); assert r.returncode == 0
    return sc

S1 = "sao-joao-do-sul-decreto-reconhece-crise-bananicultura-180-dias-sem-suspender-dividas"
S2 = "santa-rosa-do-sul-contrato-ampliacao-cafe-colonial-parque-eventos-266-mil"
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"].startswith("telemensagem-alpha")
assert not any(d["slug"] in (S1, S2) for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

capa(S1, ATT / "Sao_Joao_bananicultura_ilustrativa.jpg")
capa(S2, ATT / "Santa_Rosa_ampliacao_cafe_colonial_ilustrativa.jpg")
f1a = fonte_curta("BANANICULTURASAOJOAO2026", "Diário Oficial dos Municípios de SC — Decreto nº 155/2026 de São João do Sul",
                  "https://diariomunicipal.sc.gov.br/?id=9175007&r=site%2FautopublicacaoAssinado", S1)
f1b = fonte_curta("BANANICULTURASAOJOAO2026", "Epagri/Cepa — Boletim Agropecuário nº 162, de 17 de novembro de 2026",
                  "https://publicacoes.epagri.sc.gov.br/ba/article/view/2688/2451", S1)
f2a = fonte_curta("CAFECOLONIALSANTAROSA2026", "Diário Oficial dos Municípios de SC — extrato do contrato nº 536/2026 de Santa Rosa do Sul",
                  "https://diariomunicipal.sc.gov.br/?id=9174941&r=site%2FautopublicacaoAssinado", S2)
print("fontes", f1a, f1b, f2a)

corpo1 = [
 "A Prefeitura de São João do Sul reconheceu oficialmente a crise econômica da bananicultura no município. O Decreto número 155 de 2026, publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina, reconhece a anormalidade econômica do setor por 180 dias, com possibilidade de prorrogação por ato fundamentado.",
 "O reconhecimento é exclusivamente administrativo. Na prática, ele não é uma declaração de emergência ou calamidade da Defesa Civil e não suspende dívidas: não cria moratória, benefício fiscal ou financeiro, suspensão de vencimentos, obrigação para credores, dispensa de licitação nem gasto automático do município.",
 "O que o decreto faz é organizar a resposta do poder público. A Secretaria Municipal de Agricultura e Pesca deve acompanhar preços, custos e comercialização da banana e articular a Epagri, entidades de produtores, cooperativas, sindicatos e compradores. A pasta também pode reunir subsídios para pedidos individuais de alongamento de crédito rural, renegociação de CPRs e acesso a programas já existentes — sempre com comprovação individual do produtor e pelos critérios de cada instituição financeira.",
 "O decreto cita o aumento da oferta, a alta dos custos e a dificuldade de escoamento da produção. O cenário aparece nos números da Epagri: segundo o Boletim Agropecuário número 162, de 17 de novembro, a média estadual das cotações da banana em outubro ficou 30,4% abaixo da de outubro de 2025, com queda de 47,4% na caturra e de 10% na prata.",
 "No Litoral Sul, os preços médios pagos ao produtor foram de R$ 1,78 o quilo da caturra em outubro e R$ 1,49 até 7 de novembro; a prata pagou R$ 2,10 em outubro e R$ 1,91 até 7 de novembro. São os valores mais recentes do boletim, referentes a outubro e ao início de novembro.",
 "O Portal LivreSom já havia mostrado, em 11 de dezembro, a queda do preço da banana e os decretos de emergência de cidades do Extremo Sul. Agora, São João do Sul formaliza o reconhecimento da crise no município, com o acompanhamento da Secretaria de Agricultura e Pesca pelos próximos 180 dias.",
 "Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e da Epagri/Cepa. Narração: repórter do Portal LivreSom."]
corpo1_audio = [
 "A Prefeitura de São João do Sul reconheceu oficialmente a crise econômica da bananicultura no município. O Decreto número 155 de 2026, publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina, reconhece a anormalidade econômica do setor por 180 dias, com possibilidade de prorrogação por ato fundamentado.",
 "O reconhecimento é exclusivamente administrativo. Na prática, ele não é uma declaração de emergência ou calamidade da Defesa Civil e não suspende dívidas: não cria moratória, benefício fiscal ou financeiro, suspensão de vencimentos, obrigação para credores, dispensa de licitação nem gasto automático do município.",
 "O que o decreto faz é organizar a resposta do poder público. A Secretaria Municipal de Agricultura e Pesca deve acompanhar preços, custos e comercialização da banana e articular a Epagri, entidades de produtores, cooperativas, sindicatos e compradores. A pasta também pode reunir subsídios para pedidos individuais de alongamento de crédito rural, renegociação de C P Rs e acesso a programas já existentes, sempre com comprovação individual do produtor e pelos critérios de cada instituição financeira.",
 "O decreto cita o aumento da oferta, a alta dos custos e a dificuldade de escoamento da produção. O cenário aparece nos números da Epagri: segundo o Boletim Agropecuário número 162, de 17 de novembro, a média estadual das cotações da banana em outubro ficou 30,4 por cento abaixo da de outubro de 2025, com queda de 47,4 por cento na caturra e de 10 por cento na prata.",
 "No Litoral Sul, os preços médios pagos ao produtor foram de 1 real e 78 centavos o quilo da caturra em outubro e 1 real e 49 centavos até 7 de novembro; a prata pagou 2 reais e 10 centavos em outubro e 1 real e 91 centavos até 7 de novembro. São os valores mais recentes do boletim, referentes a outubro e ao início de novembro.",
 corpo1[5], corpo1[6]]
art1 = {
 "slug": S1, "data": "2026-12-23", "hora": H1,
 "titulo": "São João do Sul: decreto reconhece crise da bananicultura por 180 dias, sem suspender dívidas dos produtores",
 "subtitulo": "Decreto 155/2026, publicado nesta quarta-feira (23), reconhece a anormalidade econômica do setor e manda a Secretaria de Agricultura e Pesca acompanhar preços e articular produtores, cooperativas e compradores",
 "resumo": "São João do Sul reconheceu a crise econômica da bananicultura por 180 dias; o decreto organiza o acompanhamento do setor, mas não suspende dívidas nem cria benefício automático",
 "cidade": "São João do Sul", "cidade_key": "sao-joao-do-sul", "cidades_keys": ["sao-joao-do-sul"],
 "categoria": "Economia", "categoria_key": "economia",
 "imagem": S1 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "foto",
 "img_alt": "Cacho de bananas verdes em bananal, com fileiras de bananeiras ao fundo. Imagem ilustrativa",
 "fonte_nome": "Diário Oficial dos Municípios de SC (Decreto 155/2026) e Epagri/Cepa",
 "fontes": [{"titulo": "Diário Oficial dos Municípios de SC — Decreto nº 155/2026 de São João do Sul", "slug_curto": f1a},
            {"titulo": "Epagri/Cepa — Boletim Agropecuário nº 162, de 17 de novembro de 2026", "slug_curto": f1b}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": f"Economia · São João do Sul · 23/12, {H1}",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S1 + ".mp3", "corpo": corpo1, "ordem": ordem_max + 2}
cards1 = cards("🍌 Crise da banana em São João do Sul — o que o decreto faz", [
 ("🗓️ 180 dias de reconhecimento", "Decreto 155/2026, publicado em 23/12; pode ser prorrogado por ato fundamentado"),
 ("📋 Reconhecimento administrativo", "Não é emergência nem calamidade da Defesa Civil"),
 ("🚫 Dívidas não são suspensas", "Sem moratória, benefício fiscal ou financeiro, nem obrigação para credores"),
 ("🌱 Secretaria acompanha o setor", "Preços, custos e comercialização, com Epagri, produtores, cooperativas, sindicatos e compradores"),
 ("🏦 Crédito caso a caso", "Subsídios para alongamento de crédito rural e renegociação de CPRs, com comprovação individual"),
 ("📉 Caturra −47,4% em outubro", "Média estadual 30,4% abaixo de outubro de 2025, segundo a Epagri/Cepa"),
 ("💰 Litoral Sul até 7/11", "Preço ao produtor: caturra R$ 1,49/kg e prata R$ 1,91/kg (boletim de 17/11)")])

corpo2 = [
 "A Prefeitura de Santa Rosa do Sul contratou a obra de ampliação do Café Colonial do Parque Municipal de Eventos. O extrato do contrato número 536 de 2026 foi assinado e publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina.",
 "O contrato, resultado da concorrência eletrônica número 211 de 2026, tem valor de R$ 266.107,99 e foi firmado com a empresa João de Barro Material para Construção LTDA. O objeto é a ampliação do Café Colonial, conforme os projetos, o memorial, a planilha e o edital da licitação.",
 "A vigência do contrato vai de 23 de dezembro de 2026 a 23 de junho de 2027. Esse é o prazo de validade do contrato; o início efetivo da obra depende da ordem de serviço da Prefeitura.",
 "É um contrato novo, de ampliação, diferente da contratação anterior, de 2025, para a construção do Café Colonial. O espaço fica no Parque Municipal de Eventos, área usada para eventos e atividades comunitárias do município, e a ampliação reforça a estrutura do local para receber o público.",
 "Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
corpo2_audio = [
 corpo2[0],
 "O contrato, resultado da concorrência eletrônica número 211 de 2026, tem valor de 266 mil, 107 reais e 99 centavos e foi firmado com a empresa João de Barro Material para Construção Limitada. O objeto é a ampliação do Café Colonial, conforme os projetos, o memorial, a planilha e o edital da licitação.",
 corpo2[2], corpo2[3], corpo2[4]]
art2 = {
 "slug": S2, "data": "2026-12-23", "hora": H2,
 "titulo": "Santa Rosa do Sul: contrato de R$ 266 mil vai ampliar o Café Colonial do Parque Municipal de Eventos",
 "subtitulo": "Contrato 536/2026, assinado e publicado nesta quarta-feira (23), é com a João de Barro Material para Construção LTDA e tem vigência até 23 de junho de 2027",
 "resumo": "Santa Rosa do Sul contratou por R$ 266.107,99 a ampliação do Café Colonial no Parque Municipal de Eventos; início da obra depende da ordem de serviço",
 "cidade": "Santa Rosa do Sul", "cidade_key": "santa-rosa-do-sul", "cidades_keys": ["santa-rosa-do-sul"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem": S2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "foto",
 "img_alt": "Projeto arquitetônico sobre mesa de madeira, com estrutura de obra e materiais de construção ao fundo. Imagem ilustrativa",
 "fonte_nome": "Diário Oficial dos Municípios de SC (contrato 536/2026)",
 "fontes": [{"titulo": "Diário Oficial dos Municípios de SC — extrato do contrato nº 536/2026 de Santa Rosa do Sul", "slug_curto": f2a}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": f"Cidade · Santa Rosa do Sul · 23/12, {H2}",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S2 + ".mp3", "corpo": corpo2, "ordem": ordem_max + 1}
cards2 = cards("☕ Ampliação do Café Colonial — os dados do contrato", [
 ("💰 R$ 266.107,99", "Valor do contrato 536/2026, da concorrência eletrônica 211/2026"),
 ("🏗️ Obra de ampliação", "Ampliação do Café Colonial, conforme projetos, memorial, planilha e edital"),
 ("📍 Parque Municipal de Eventos", "Espaço de eventos e atividades comunitárias de Santa Rosa do Sul"),
 ("🏢 João de Barro", "João de Barro Material para Construção LTDA é a empresa contratada"),
 ("🗓️ Vigência até 23/06/2027", "Contrato válido de 23/12/2026 a 23/06/2027"),
 ("▶️ Início depende de ordem de serviço", "A vigência é o prazo do contrato; a obra começa após a ordem de serviço da Prefeitura")])

ARTS = [(art1, cards1, "<p>A Prefeitura de São João do Sul reconheceu", corpo1_audio),
        (art2, cards2, "<p>A Prefeitura de Santa Rosa do Sul contratou", corpo2_audio)]
for art, _, _, fala in ARTS:
    audio(art["audio"], art["titulo"] + ". " + " ".join(fala))
dados[1:1] = [art1, art2]
for art, t_cards, ancora, _ in ARTS:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
    if art is art1:
        leia = ('<p><strong>Leia também:</strong> <a href="/noticias/crise-banana-preco-50-centavos-emergencia-extremo-sul.html">'
                'Crise da banana: preço cai a R$ 0,50 o quilo e cidades do Extremo Sul decretam emergência</a></p>\n        ')
        alvo = "<p>Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e da Epagri/Cepa."
        assert alvo in pagina
        pagina = pagina.replace(alvo, leia + alvo, 1)
    travas(pagina)
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, _, _, _ in ARTS:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>", 1)
    if u not in sn:
        entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
         "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
         "      </news:publication>\n"
         f"      <news:publication_date>2026-12-23T{art['hora']}:00-03:00</news:publication_date>\n"
         f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
         f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
        idx = sn.find("  <url>"); assert idx > 0
        sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
