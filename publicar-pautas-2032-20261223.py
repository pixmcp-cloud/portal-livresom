#!/usr/bin/env python3
"""Publica 23/12/2026 20h32: Sombrio recuperação de créditos tributários + Gaivota espaço da assistência social.
Fontes: DOM/SC atos 9167454 e 9171835, PNCP contrato 66/2025 de Sombrio, DOM/SC edição 4710/2024 (Gaivota)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ATT = Path.home() / "workspace/muse-mail/attachments"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais editorias)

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
              "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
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

S1 = "sombrio-contrato-recuperacao-creditos-tributarios-prorrogado-dezembro-2027-compensacao-janeiro"
S2 = "balneario-gaivota-locacao-espaco-assistencia-social-praia-itapua-prorrogada-33-6-mil"
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"].startswith("telemensagem-alpha")
assert not any(d["slug"] in (S1, S2) for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

capa(S1, ATT / "Sombrio_compensacao_tributaria_ilustrativa.jpg")
capa(S2, ATT / "Gaivota_espaco_assistencia_social_ilustrativa.jpg")
f1a = fonte_curta("CREDITOSSOMBRIO2026", "Diário Oficial dos Municípios de SC — segundo termo aditivo ao contrato 66/2025 de Sombrio",
                  "https://diariomunicipal.sc.gov.br/?id=9167454&r=site%2FautopublicacaoAssinado", S1)
f1b = fonte_curta("CREDITOSSOMBRIO2026", "PNCP — registro do contrato 66/2025 da Prefeitura de Sombrio",
                  "https://pncp.gov.br/app/contratos/82963216000117/2025/54", S1)
f1c = fonte_curta("CREDITOSSOMBRIO2026", "PNCP — contrato integral 66/2025 da Prefeitura de Sombrio",
                  "https://pncp.gov.br/pncp-api/v1/orgaos/82963216000117/contratos/2025/54/arquivos/1", S1)
f2a = fonte_curta("ASSISTENCIASOCIALGAIVOTA2026", "Diário Oficial dos Municípios de SC — terceiro termo aditivo ao contrato 090/2024 de Balneário Gaivota",
                  "https://diariomunicipal.sc.gov.br/?id=9171835&r=site%2FautopublicacaoAssinado", S2)
f2b = fonte_curta("ASSISTENCIASOCIALGAIVOTA2026", "Diário Oficial dos Municípios de SC — contrato original do espaço da assistência social (edição 4710/2024)",
                  "https://s3cache.dom.sc.gov.br/edicoes/2024/12/1733944066_edicao_4710_assinada.pdf#page=184", S2)
print("fontes", f1a, f1b, f1c, f2a, f2b)

corpo1 = [
 "A Prefeitura de Sombrio prorrogou até 31 de dezembro de 2027 o contrato de recuperação de créditos tributários do município. O segundo termo aditivo ao contrato número 66 de 2025 foi assinado em 22 de dezembro e publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina.",
 "A prorrogação é exclusivamente para operacionalizar a compensação final do saldo remanescente, prevista para janeiro de 2027, e para o fechamento fiscal do trabalho: medição, ateste, liquidação financeira, acompanhamento de lançamentos e eventuais retificações e diligências. O aditivo deixa expresso que não amplia o contrato para novas prospecções de créditos e não cria custos adicionais nem ônus fixo para o município.",
 "O contrato original, do processo número 89 de 2025, foi assinado em 5 de setembro de 2025 com a Nunes Golgo Sociedade de Advogados. O objeto é identificar e quantificar créditos realizáveis do município ainda não registrados contabilmente, incluindo valores de Imposto de Renda Retido na Fonte e recolhimentos indevidos de PASEP pela não exclusão de redutores legais.",
 "Pelo contrato, o diagnóstico é feito sem contraprestação, e a remuneração é de 20% do proveito econômico efetivamente obtido pelo município, em dinheiro ou em compensação tributária. O registro do contrato no Portal Nacional de Contratações Públicas exibe R$ 2 milhões como valor global.",
 "Um primeiro termo aditivo já havia estendido a vigência do contrato até 31 de dezembro de 2026. Com o novo aditivo, o prazo vai até o fim de 2027, para a etapa final de compensação e fechamento.",
 "Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e do Portal Nacional de Contratações Públicas. Narração: repórter do Portal LivreSom."]
corpo1_audio = [
 "A Prefeitura de Sombrio prorrogou até 31 de dezembro de 2027 o contrato de recuperação de créditos tributários do município. O segundo termo aditivo ao contrato número 66 de 2025 foi assinado em 22 de dezembro e publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina.",
 "A prorrogação é exclusivamente para operacionalizar a compensação final do saldo remanescente, prevista para janeiro de 2027, e para o fechamento fiscal do trabalho: medição, ateste, liquidação financeira, acompanhamento de lançamentos e eventuais retificações e diligências. O aditivo deixa expresso que não amplia o contrato para novas prospecções de créditos e não cria custos adicionais nem ônus fixo para o município.",
 "O contrato original, do processo número 89 de 2025, foi assinado em 5 de setembro de 2025 com a Nunes Golgo Sociedade de Advogados. O objeto é identificar e quantificar créditos realizáveis do município ainda não registrados contabilmente, incluindo valores de Imposto de Renda Retido na Fonte e recolhimentos indevidos de PASEP pela não exclusão de redutores legais.",
 "Pelo contrato, o diagnóstico é feito sem contraprestação, e a remuneração é de 20 por cento do proveito econômico efetivamente obtido pelo município, em dinheiro ou em compensação tributária. O registro do contrato no Portal Nacional de Contratações Públicas exibe 2 milhões de reais como valor global.",
 "Um primeiro termo aditivo já havia estendido a vigência do contrato até 31 de dezembro de 2026. Com o novo aditivo, o prazo vai até o fim de 2027, para a etapa final de compensação e fechamento.",
 corpo1[-1]]
art1 = {
 "slug": S1, "data": "2026-12-23", "hora": "20:36",
 "titulo": "Sombrio: Prefeitura prorroga contrato de recuperação de créditos tributários até dezembro de 2027, com compensação final prevista para janeiro",
 "subtitulo": "Segundo termo aditivo ao contrato 66/2025, publicado nesta quarta-feira (23), mantém o prazo só para a compensação final do saldo remanescente e o fechamento fiscal, sem novas prospecções nem custos adicionais",
 "resumo": "Contrato de recuperação de créditos tributários de Sombrio foi prorrogado até 31 de dezembro de 2027 para a compensação final prevista para janeiro e o fechamento fiscal",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Economia", "categoria_key": "economia",
 "imagem": S1 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa. Portal LivreSom", "imagem_tipo": "foto",
 "img_alt": "Mãos conferindo documentos fiscais e planilhas sobre uma mesa de escritório, com calculadora e notebook. Imagem ilustrativa",
 "fonte_nome": "Diário Oficial dos Municípios de SC e PNCP (contrato 66/2025)",
 "fontes": [{"titulo": "Diário Oficial dos Municípios de SC — segundo termo aditivo ao contrato 66/2025 de Sombrio", "slug_curto": f1a},
            {"titulo": "PNCP — registro do contrato 66/2025 da Prefeitura de Sombrio", "slug_curto": f1b},
            {"titulo": "PNCP — contrato integral 66/2025 da Prefeitura de Sombrio", "slug_curto": f1c}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Economia · Sombrio · 23/12, 20:36",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S1 + ".mp3", "corpo": corpo1, "ordem": ordem_max + 2}
cards1 = cards("🧾 Recuperação de créditos em Sombrio — o que muda", [
 ("🗓️ Novo prazo: 31/12/2027", "Segundo termo aditivo ao contrato 66/2025, assinado em 22/12 e publicado em 23/12"),
 ("🎯 Compensação final em janeiro", "Saldo remanescente com compensação prevista para janeiro de 2027"),
 ("🔒 Só fechamento fiscal", "Medição, ateste, liquidação, lançamentos, retificações e diligências"),
 ("🚫 Sem novas prospecções", "Aditivo não amplia o objeto nem cria custos adicionais ou ônus fixo"),
 ("💼 Remuneração de 20%", "Sobre o proveito econômico efetivamente obtido, em dinheiro ou compensação; diagnóstico sem contraprestação"),
 ("📄 Créditos apurados", "Valores realizáveis não registrados, incluindo IRRF e recolhimentos indevidos de PASEP")])

corpo2 = [
 "A Prefeitura de Balneário Gaivota prorrogou por mais 12 meses a locação do espaço da assistência social na Praia Itapuã. O terceiro termo aditivo ao contrato administrativo número 090 de 2024 foi assinado em 30 de novembro e publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina.",
 "O novo período vai de 1º de dezembro de 2026 a 30 de novembro de 2027, por R$ 2.800 mensais, totalizando R$ 33.600 no ano. É o mesmo valor total do contrato original.",
 "O imóvel é uma sala comercial de 280 metros quadrados na Praia Itapuã, destinada aos serviços da Assistência Social do município, com salas para o Clube de Mães e para o programa Mãos que Acolhem, por demanda da Secretaria Municipal de Assistência Social.",
 "Com a prorrogação, fica mantido o espaço contratado para os programas comunitários atendidos no local durante todo o ano de 2027.",
 "Redação Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
corpo2_audio = [
 "A Prefeitura de Balneário Gaivota prorrogou por mais 12 meses a locação do espaço da assistência social na Praia Itapuã. O terceiro termo aditivo ao contrato administrativo número 90 de 2024 foi assinado em 30 de novembro e publicado nesta quarta-feira, 23 de dezembro, no Diário Oficial dos Municípios de Santa Catarina.",
 "O novo período vai de 1º de dezembro de 2026 a 30 de novembro de 2027, por 2 mil e 800 reais mensais, totalizando 33 mil e 600 reais no ano. É o mesmo valor total do contrato original.",
 "O imóvel é uma sala comercial de 280 metros quadrados na Praia Itapuã, destinada aos serviços da Assistência Social do município, com salas para o Clube de Mães e para o programa Mãos que Acolhem, por demanda da Secretaria Municipal de Assistência Social.",
 corpo2[3], corpo2[4]]
art2 = {
 "slug": S2, "data": "2026-12-23", "hora": "20:34",
 "titulo": "Balneário Gaivota: locação do espaço da assistência social na Praia Itapuã é prorrogada por 12 meses, por R$ 33,6 mil",
 "subtitulo": "Terceiro termo aditivo ao contrato 090/2024 mantém a sala de 280 m² do Clube de Mães e do Mãos que Acolhem de 1º de dezembro de 2026 a 30 de novembro de 2027, por R$ 2.800 mensais",
 "resumo": "Espaço da assistência social na Praia Itapuã, em Balneário Gaivota, teve a locação prorrogada por 12 meses, por R$ 33.600 no ano",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem": S2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa. Portal LivreSom", "imagem_tipo": "foto",
 "img_alt": "Mulheres em atividade artesanal de costura ao redor de uma mesa comunitária. Imagem ilustrativa",
 "fonte_nome": "Diário Oficial dos Municípios de SC (contrato 090/2024/PMBG)",
 "fontes": [{"titulo": "Diário Oficial dos Municípios de SC — terceiro termo aditivo ao contrato 090/2024 de Balneário Gaivota", "slug_curto": f2a},
            {"titulo": "Diário Oficial dos Municípios de SC — contrato original do espaço da assistência social (edição 4710/2024)", "slug_curto": f2b}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "Cidade · Balneário Gaivota · 23/12, 20:34",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "",
 "audio": S2 + ".mp3", "corpo": corpo2, "ordem": ordem_max + 1}
cards2 = cards("🏠 Espaço da assistência social na Praia Itapuã", [
 ("🗓️ 01/12/2026 a 30/11/2027", "Locação prorrogada por mais 12 meses"),
 ("💰 R$ 2.800 por mês", "Total de R$ 33.600 no ano, mesmo valor do contrato original"),
 ("📐 Sala de 280 m²", "Espaço comercial na Praia Itapuã para os serviços da Assistência Social"),
 ("🧶 Clube de Mães", "Sala destinada às atividades do grupo no local"),
 ("🤲 Mãos que Acolhem", "Programa atendido no mesmo espaço, por demanda da Secretaria"),
 ("📄 Contrato 090/2024", "Terceiro termo aditivo assinado em 30/11 e publicado em 23/12")])

ARTS = [(art1, cards1, "<p>A Prefeitura de Sombrio prorrogou", corpo1_audio),
        (art2, cards2, "<p>A Prefeitura de Balneário Gaivota prorrogou", corpo2_audio)]
for art, _, _, fala in ARTS:
    audio(art["audio"], art["titulo"] + ". " + " ".join(fala))
dados[1:1] = [art1, art2]  # Sombrio (20:36) antes da Gaivota (20:34), Alpha fixada em 1º
for art, t_cards, ancora, _ in ARTS:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}-20261223.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-20261223-og.jpg")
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
