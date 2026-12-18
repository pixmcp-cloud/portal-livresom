#!/usr/bin/env python3
"""Edição horária das 16h de 18/12/2026 — Portal LivreSom (feed AMESC).
Novas: Superlua de quarta 23 (item 408), provas do seletivo de Araranguá
(402), revitalização do centro de Turvo (403) e regras de troca do
Procon/SC (407). Atualização na mesma URL: Serra do Faxinal (406)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

CURIOSIDADES = "avocado_v2:vd3_qvd_04433"   # Calming Shawl
GERAL = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong
TRANSITO = "avocado_v2:melody"              # Dynamic Sparkler

RAW = {
 "superlua": "media-generation-foto-jornal-stica-foto-realist-0-ebb03515-5f9f-4c44-a0e0-543760d0991a.webp",
 "provas": "media-generation-foto-jornal-stica-foto-realist-0-852b61b2-086c-42f1-a06e-b0fc155a3558.webp",
 "turvo": "media-generation-foto-jornal-stica-foto-realist-0-447626ac-70ed-4ce9-9cfe-2737d3025f5d.webp",
 "procon": "media-generation-foto-jornal-stica-foto-realist-0-f0a5167f-d326-4724-af88-131613dff59c.webp",
}

def capa(raw_key, slug):
    src = BASE / "capas-raw-1600-20261218" / RAW[raw_key]
    dst = BASE / "images" / (slug + ".webp")
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200 / 800
    if w / h > alvo:
        nw = int(h * alvo); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / alvo); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000:
            break
    print("capa", dst.name, dst.stat().st_size, flush=True)
    return dst.name

def audio(nome_mp3, titulo, corpo, voz):
    mp3 = BASE / "audios" / nome_mp3
    if mp3.exists():
        print("audio existe", mp3.name); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (titulo + ". " + " ".join(corpo) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    texto = texto.replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome_mp3, x.stdout[:200], flush=True)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size, flush=True)

NOVAS = [
 {
  "raw": "superlua", "voz": CURIOSIDADES, "ordem": 279,
  "slug": "superlua-natalina-quarta-23-dezembro-sombrio-balneario-gaivota",
  "titulo": "Superlua antes do Natal: Lua cheia de quarta (23), às 22h28, será a maior de 2026 e dá para ver de Sombrio e da Gaivota",
  "subtitulo": "Última Superlua do ano, a Lua Fria, pode parecer até 14% maior e 30% mais brilhante; observação é gratuita, a olho nu, a partir do anoitecer olhando para o horizonte leste",
  "resumo": "A última Superlua de 2026 atinge a fase cheia na quarta-feira (23), às 22h28, e poderá ser vista de Sombrio, Balneário Gaivota e toda a região, segundo o Observatório Nacional",
  "cidade": "Sombrio", "cidade_key": "sombrio",
  "cidades_keys": ["sombrio", "gaivota"],
  "categoria": "Curiosidades", "categoria_key": "curiosidades",
  "img_alt": "Lua cheia enorme nascendo sobre o mar à noite, com reflexo dourado na água e faixa de areia escura em primeiro plano",
  "fonte_nome": "Observatório Nacional (ON/MCTI), pelo gov.br",
  "label": "Curiosidades · Sombrio e Balneário Gaivota · 18/12, 16:00",
  "corpo": [
   "⏳ Validade desta informação: noite de quarta-feira, 23/12/2026, com pico da Lua cheia às 22h28 (horário de Brasília), segundo o Observatório Nacional. Na véspera de Natal, quinta-feira (24), o disco segue praticamente completo.",
   "Quem estiver em Sombrio, Balneário Gaivota ou em qualquer ponto da região na noite de quarta-feira (23) vai poder ver, de graça e a olho nu, a última Superlua de 2026. É a chamada Lua Fria, que atinge a fase cheia às 22h28, no horário de Brasília, segundo o Observatório Nacional.",
   "A Lua estará no ponto mais próximo da Terra poucas horas depois, às 5h29 de quinta-feira (24), no chamado perigeu. Com isso, o disco lunar pode parecer até 14% maior e 30% mais brilhante do que uma Lua cheia no ponto mais distante da órbita — e será a maior Superlua do ano.",
   "A astrônoma Josina Nascimento, do Observatório Nacional, aconselha procurar a Lua logo após o pôr do sol, quando o tamanho dela fica visualmente mais perceptível perto do horizonte. Para quem está no litoral, o melhor ponto é um local aberto, sem prédios ou morros na frente, olhando para o horizonte leste, sobre o mar.",
   "Não é preciso telescópio nem binóculo: a observação é a olho nu e gratuita. O que pode atrapalhar é o céu nublado — para aproveitar, vale acompanhar a previsão do tempo de quarta-feira e escolher um ponto da orla ou um lugar um pouco mais elevado, longe das luzes mais fortes.",
  ],
 },
 {
  "raw": "provas", "voz": GERAL, "ordem": 278,
  "slug": "ararangua-provas-processo-seletivo-domingo-20-ufsc-horarios",
  "titulo": "Araranguá: provas do processo seletivo são domingo (20) na UFSC; veja horários e o que levar",
  "subtitulo": "Portões fecham às 8h40 no turno da manhã e às 14h10 no turno da tarde; candidato precisa levar documento original, caneta preta de ponta grossa e o Cartão de Confirmação de Inscrição",
  "resumo": "As provas do processo seletivo de Araranguá serão neste domingo (20), na UFSC Campus Araranguá, com apresentação às 8h de manhã e às 13h30 à tarde, alerta a Prefeitura",
  "cidade": "Araranguá", "cidade_key": "ararangua",
  "categoria": "Educação", "categoria_key": "educacao",
  "img_alt": "Candidatos com mochilas chegando pela manhã ao portão de um campus universitário para fazer prova",
  "fonte_nome": "Prefeitura de Araranguá",
  "label": "Educação · Araranguá · 18/12, 16:00",
  "corpo": [
   "⏳ Validade deste aviso: provas neste domingo, 20/12/2026, na UFSC Campus Araranguá, conforme a Prefeitura de Araranguá. Depois do fechamento dos portões, não há entrada.",
   "Quem está inscrito no processo seletivo de Araranguá faz prova neste domingo (20), na UFSC Campus Araranguá, na Rua Governador Jorge Lacerda, nº 3201, no bairro Urussanguinha. O alerta com os horários foi divulgado nesta sexta-feira (18) pela Prefeitura.",
   "No turno da manhã, a apresentação é às 8h, os portões fecham às 8h40 e a prova começa às 9h. No turno da tarde, a apresentação é às 13h30, os portões fecham às 14h10 e a prova começa às 14h30. Depois do fechamento dos portões, ninguém mais entra, então a orientação é chegar com antecedência.",
   "Para fazer a prova, o candidato deve levar documento de identidade original, caneta esferográfica de ponta grossa com tinta preta em material transparente e o Cartão de Confirmação de Inscrição. Quem já está inscrito não paga nada novo para participar.",
   "O Portal LivreSom atualizará esta matéria assim que a Prefeitura divulgar o resultado do processo seletivo.",
  ],
 },
 {
  "raw": "turvo", "voz": GERAL, "ordem": 277,
  "slug": "turvo-revitalizacao-centro-rede-subterranea-praca-frei-paulo-15-milhoes",
  "titulo": "Turvo: revitalização do centro avança com rede subterrânea e vigas da Praça Frei Paulo; investimento passa de R$ 15 milhões",
  "subtitulo": "No Minuto da Obra desta sexta (18), a Prefeitura mostra limpeza na Rua Rui Barbosa, passagem de cabeamento da rede subterrânea e avanço dos canteiros e bancos da praça",
  "resumo": "A revitalização do centro de Turvo mudou de fase, com rede subterrânea, vigas da Praça Frei Paulo e mais de R$ 15 milhões investidos, segundo a Prefeitura",
  "cidade": "Turvo", "cidade_key": "turvo",
  "categoria": "Cidade", "categoria_key": "cidade",
  "img_alt": "Trabalhadores de capacete em obra de revitalização de praça central, com vala para cabos subterrâneos e canteiros de concreto",
  "fonte_nome": "Prefeitura de Turvo",
  "label": "Cidade · Turvo · 18/12, 16:00",
  "corpo": [
   "A revitalização do centro de Turvo mudou de fase. No Minuto da Obra divulgado nesta sexta-feira (18), a Prefeitura mostra o avanço dos trabalhos na Praça Frei Paulo e nas ruas Rui Barbosa e Nereu Ramos.",
   "Nesta semana, as equipes fizeram limpeza e melhorias na Rua Rui Barbosa e deram continuidade à instalação da rede subterrânea, com a empresa Tezza passando parte do cabeamento que vai tirar os fios dos postes do centro. Na Praça Frei Paulo, avançam as vigas dos canteiros e dos bancos novos.",
   "Segundo a Prefeitura, o investimento passa de R$ 15 milhões, somando a praça, as ruas Rui Barbosa e Nereu Ramos e a construção da Rua Coberta. É a obra que redesenha o centro da cidade, onde ficam o comércio e os serviços mais procurados pelo morador.",
   "O Portal LivreSom atualizará esta matéria assim que a Prefeitura confirmar o prazo de entrega de cada etapa e como fica a circulação de carros e pedestres no centro durante a obra.",
  ],
 },
 {
  "raw": "procon", "voz": GERAL, "ordem": 276,
  "slug": "procon-sc-troca-presente-natal-loja-fisica-nao-obrigada",
  "titulo": "Presente de Natal sem defeito: loja física não é obrigada a trocar, alerta o Procon/SC",
  "subtitulo": "Troca depende da política de cada loja; orientação é pedir cupom de troca, guardar a nota fiscal e conhecer os prazos — na internet, arrependimento vale em até 7 dias",
  "resumo": "O Procon/SC esclarece que loja física não é obrigada a trocar produto sem defeito e orienta o consumidor a verificar prazos e pedir cupom de troca nas compras de Natal",
  "cidade": "Sombrio", "cidade_key": "sombrio",
  "cidades_keys": ["sombrio", "gaivota", "ararangua", "turvo"],
  "categoria": "Cidade", "categoria_key": "cidade",
  "img_alt": "Cliente segurando caixa de presente de Natal e nota fiscal no balcão de uma loja, conversando com a atendente",
  "fonte_nome": "PROCON/SC, pela Agência de Notícias do Governo de Santa Catarina",
  "label": "Cidade · Sombrio, Gaivota e região · 18/12, 16:00",
  "corpo": [
   "⏳ Validade desta orientação: compras de Natal de 2026, conforme o PROCON/SC. Os prazos de reclamação por defeito correm a partir da entrega do produto.",
   "Quem comprar presente de Natal no comércio de Sombrio, Balneário Gaivota e de toda a região precisa saber: em loja física, a troca de produto sem defeito não é obrigação prevista no Código de Defesa do Consumidor. O esclarecimento é do PROCON/SC, divulgado nesta sexta-feira (18).",
   "A troca por tamanho, cor ou preferência depende da política de cada estabelecimento e das condições combinadas na hora da compra. Por isso, antes de pagar, o consumidor deve perguntar se a loja troca, qual é o prazo e quais documentos são exigidos. Se a loja oferecer a troca, ela é obrigada a cumprir o que foi combinado, destaca a diretora do PROCON/SC, delegada Michele Alves.",
   "Vai presentear alguém? A orientação é pedir o cupom de troca, que identifica a compra sem revelar o valor pago, entregar o cupom junto com o presente e guardar a nota fiscal. Também vale confirmar se a pessoa presenteada pode trocar sozinha, sem a presença de quem comprou.",
   "Nas compras pela internet ou por telefone, a regra muda: o consumidor tem até 7 dias corridos, contados do recebimento, para desistir da compra, com devolução integral do valor pago, incluindo o frete. Já produto com defeito tem prazo de reclamação de 30 dias para itens não duráveis e de 90 dias para duráveis, e o fornecedor tem até 30 dias para resolver o problema.",
   "Se a loja não cumprir o combinado, o consumidor pode procurar o PROCON/SC pelo Disque 151 ou pelo Zap Denúncia, no número (48) 3665-9057.",
  ],
 },
]

ATUALIZACOES = [
 {
  "slug": "serra-do-faxinal-morro-dos-cabritos-siga-e-pare-18-dezembro-4-janeiro",
  "ordem": 275, "voz": TRANSITO,
  "audio_novo": "serra-do-faxinal-morro-dos-cabritos-siga-e-pare-18-dezembro-4-janeiro-v2.mp3",
  "bloco": "Atualização — 18/12/2026 hr16:00: a Secretaria Municipal de Turismo de Praia Grande detalhou os horários da travessia do Morro dos Cabritos, na SC-290 entre Praia Grande (SC) e Cambará do Sul (RS): de hoje (18) até 4 de janeiro de 2027, o sistema siga e pare funciona em dois turnos, das 8h às 12h e das 13h às 16h, com pausa das 12h às 13h. Quem vai subir ou descer a Serra do Faxinal deve planejar a travessia fora da pausa do meio-dia e respeitar a sinalização no local.",
  "fonte_extra": " e Secretaria Municipal de Turismo de Praia Grande",
 },
]

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slugs_existentes = {d["slug"] for d in dados}

artigos = []
for n in NOVAS:
    assert n["slug"] not in slugs_existentes, n["slug"]
    img = capa(n["raw"], n["slug"])
    art = {
        "slug": n["slug"], "titulo": n["titulo"], "subtitulo": n["subtitulo"],
        "resumo": n["resumo"], "cidade": n["cidade"], "cidade_key": n["cidade_key"],
        "cidades_keys": n.get("cidades_keys", [n["cidade_key"]]),
        "categoria": n["categoria"], "categoria_key": n["categoria_key"],
        "data": "2026-12-18", "hora": "16:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "img_alt": n["img_alt"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
        "destaque": False, "secao": "grid", "ordem": n["ordem"],
        "label": n["label"], "data_cat": "", "data_city": "",
        "corpo": n["corpo"],
    }
    audio(n["slug"] + ".mp3", art["titulo"], art["corpo"], n["voz"])
    artigos.append(art)

atualizados = []
for u in ATUALIZACOES:
    art = next(d for d in dados if d["slug"] == u["slug"])
    assert not any(u["bloco"][:40] in p for p in art["corpo"]), u["slug"]
    art["corpo"] = [art["corpo"][0], u["bloco"]] + art["corpo"][1:]
    art["ordem"] = u["ordem"]
    art["audio"] = u["audio_novo"]
    if u["fonte_extra"] and u["fonte_extra"].strip(" e") not in art["fonte_nome"]:
        art["fonte_nome"] = art["fonte_nome"] + u["fonte_extra"]
    corpo_audio = [p for p in art["corpo"] if not p.startswith("Por Maikon")
                   and not p.startswith("Por Máikon")]
    audio(u["audio_novo"], art["titulo"], corpo_audio, u["voz"])
    atualizados.append(art)

ids = {a["slug"] for a in artigos} | {a["slug"] for a in atualizados}
resto = [d for d in dados[1:] if d["slug"] not in ids]
dados = [dados[0]] + artigos + atualizados + resto
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:7]])

for art in artigos + atualizados:
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1, art["slug"]
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art in artigos:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    assert u not in sm and u not in sn
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n"
               "    <lastmod>2026-12-18</lastmod>\n"
               "    <changefreq>daily</changefreq>\n"
               "    <priority>0.8</priority>\n  </url>\n")
    sm = sm.replace("</urlset>", entrada + "</urlset>", 1)
    entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n"
                 "    <news:news>\n      <news:publication>\n"
                 "        <news:name>Portal LivreSom</news:name>\n"
                 "        <news:language>pt</news:language>\n      </news:publication>\n"
                 "      <news:publication_date>2026-12-18T16:00:00-03:00</news:publication_date>\n"
                 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
                 f"      <news:keywords>{H.escape(art['cidade'])}, {H.escape(art['categoria'])}</news:keywords>\n"
                 "    </news:news>\n  </url>\n")
    marca = "  <url>\n    <loc>https://portal.livresom.com/noticias/criciuma-cantata-natal-domingo-praca-nereu-ramos-gratuito.html</loc>"
    assert marca in sn
    sn = sn.replace(marca, entrada_n + marca, 1)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
print("OK edição 16h")
