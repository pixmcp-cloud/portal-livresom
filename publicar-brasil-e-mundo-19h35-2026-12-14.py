#!/usr/bin/env python3
"""Edição 19:35 Brasil e Mundo (7 matérias). Fora do feed AMESC."""
import html as H, json, re, subprocess
from pathlib import Path
from urllib.parse import quote
from PIL import Image

BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-14T19:35:00-03:00"; HORA = "19:35"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello, exclusiva da sessão

ARTIGOS = [
 dict(slug="russia-anuncia-tres-treguas-ucrania-natal-ano-novo", cat="mundo", cat_label="Mundo",
  titulo="Rússia anuncia três tréguas de 48 horas na Ucrânia para o Natal e o Ano Novo",
  subtitulo="Moscou diz que vai suspender artilharia, mísseis, aviões e drones de 24 a 26 de dezembro, de 31 de dezembro a 2 de janeiro e de 6 a 8 de janeiro; troca de 3.404 prisioneiros também está prevista",
  raw="media-generation-bm-russia-tregua-ucrania-0-e3b94b83-7349-4254-bb51-5fdf2dd80cba.webp",
  img="brasil-mundo-russia-tregua-ucrania-20261214-1935.webp",
  alt="Soldado de costas em trincheira nevada no leste europeu ao entardecer de inverno, sob neve caindo",
  corpo=[
   "A Rússia anunciou nesta segunda-feira (14) três tréguas de 48 horas na guerra contra a Ucrânia, cobrindo o Natal ocidental, o Ano Novo e o Natal ortodoxo. Segundo o Ministério da Defesa russo, a ordem partiu do presidente Vladimir Putin e vale para toda a linha de frente.",
   "Os períodos anunciados são de 24 a 26 de dezembro, de 31 de dezembro a 2 de janeiro e de 6 a 8 de janeiro, sempre a partir das 0h01 no horário de Moscou. Durante as pausas, Moscou afirma que serão completamente suspensos tiros de artilharia, lançamentos de mísseis, ataques aéreos, armas de precisão de longo alcance e drones em todo o território ucraniano.",
   "O anúncio veio depois das conversas do presidente dos Estados Unidos, Donald Trump, com Putin e com o presidente ucraniano, Volodymyr Zelensky, na sexta-feira (11). Também está prevista uma grande troca de prisioneiros, com 1.702 pessoas de cada lado, totalizando 3.404 combatentes de volta para casa.",
   "Moscou avisou que responderá se as forças ucranianas violarem as tréguas. As pausas de fim de ano aliviam por alguns dias a população que vive sob bombardeio, mas não significam um cessar-fogo permanente nem o fim da guerra, que se aproxima de cinco anos."],
  fonte_nome="Reuters e Associated Press (AP)",
  fonte_url="https://www.reuters.com/world/europe/russia-says-it-will-observe-ukraine-ceasefire-western-christmas-december-24-25-2026-12-14/"),
 dict(slug="focus-inflacao-520-2026-quarta-alta-seguida", cat="economia", cat_label="Economia",
  titulo="Mercado eleva inflação de 2026 para 5,20% pela quarta semana seguida, aponta Focus",
  subtitulo="Projeção do IPCA segue acima do teto da meta, de 4,5%; expectativa para o PIB de 2027 caiu para 0,70% e a Selic, hoje em 13,75%, só deve chegar a 13% no fim do ano que vem",
  raw="media-generation-bm-focus-inflacao-0-eba20fc4-082c-4e51-b00b-c458f5fbe9ef.webp",
  img="brasil-mundo-focus-inflacao-20261214-1935.webp",
  alt="Carrinho de supermercado com alimentos básicos e calculadora diante de prateleiras desfocadas",
  corpo=[
   "O mercado financeiro elevou pela quarta semana consecutiva a projeção para a inflação de 2026. O Boletim Focus divulgado pelo Banco Central nesta segunda-feira (14) mostra a estimativa do IPCA subindo de 5,18% para 5,20%, bem acima do teto da meta oficial, de 4,5% ao ano.",
   "Para 2027, a projeção de inflação ficou mantida em 5,32%, também acima do teto. Já a expectativa de crescimento da economia piorou: o PIB de 2027 recuou de 0,71% para 0,70%, na nona revisão seguida para baixo, enquanto a estimativa para 2026 permaneceu em 1,70%.",
   "É o primeiro Focus depois de o Comitê de Política Monetária manter a taxa Selic em 13,75% ao ano. Na mediana das projeções, os juros só chegam a 13% ao ano no fim de 2027, o que mantém caro o crédito para famílias, comércio e indústria. A previsão para o dólar no fim de 2026 seguiu em R$ 5,60.",
   "Inflação projetada acima da meta significa preço de comida, aluguel e serviços pressionando o orçamento por mais tempo — e juro alto por mais tempo para tentar segurar essa alta."],
  fonte_nome="UOL Economia, com dados do Banco Central",
  fonte_url="https://economia.uol.com.br/noticias/redacao/2026/12/14/relatorio-focus-14-de-dezembro-2026.ghtm"),
 dict(slug="dolar-fecha-alta-577-bolsa-cai-menor-nivel-janeiro", cat="economia", cat_label="Economia",
  titulo="Dólar fecha em alta, a R$ 5,77, e Bolsa cai quase 1% ao menor nível desde janeiro",
  subtitulo="Ibovespa recuou 0,98%, aos 163.550 pontos, puxado pela queda de 4,33% da Vale com o minério de ferro na China; dúvidas sobre as contas públicas pressionaram o real",
  raw="media-generation-bm-dolar-bolsa-0-f83d5a3e-78c9-455c-8c56-fb770cfab379.webp",
  img="brasil-mundo-dolar-bolsa-20261214-1935.webp",
  alt="Pregão de bolsa de valores com operadores de terno e telões vermelhos desfocados ao fundo",
  corpo=[
   "O dólar comercial fechou em alta de 0,41% nesta segunda-feira (14), cotado a R$ 5,774, acompanhando o fortalecimento da moeda americana no exterior. No Brasil, as dúvidas sobre as contas públicas e a piora das expectativas de inflação também pressionaram o real.",
   "O Ibovespa, principal índice da Bolsa brasileira, caiu 0,98% e fechou aos 163.550 pontos, o menor patamar desde 13 de janeiro. O recuo foi puxado pelas ações da Vale, que despencaram 4,33%, a R$ 55,48, acompanhando a queda do preço do minério de ferro na China, e também pelos grandes bancos.",
   "Entre as maiores quedas do pregão, a Hapvida recuou 8,91%. Lá fora, as bolsas americanas também perderam força ao longo do dia e fecharam em baixa, em meio à pressão sobre ações ligadas à inteligência artificial.",
   "Dólar mais alto encarece combustível, fertilizante, eletrônicos e tudo que o Brasil importa — custo que, com o tempo, aparece na prateleira do supermercado e no preço do frete."],
  fonte_nome="UOL Economia",
  fonte_url="https://economia.uol.com.br/cotacoes/noticias/redacao/2026/12/14/dolarbolsaibovespafechamento14dezembro2026.ghtm"),
 dict(slug="caixa-nao-vai-comprar-brb-durigan-descarta-federalizacao", cat="economia", cat_label="Economia",
  titulo="Caixa não vai comprar o BRB: Durigan descarta federalização e DF terá de buscar outra saída",
  subtitulo="Ministro da Fazenda disse que a estatal concluiu os estudos e que não faz sentido transferir o problema do banco de Brasília para a Caixa; crise nasceu das operações com o Banco Master",
  raw="media-generation-bm-brb-caixa-0-ec4c4d1d-9776-4168-a4d0-7c0d0b46ac27.webp",
  img="brasil-mundo-brb-caixa-20261214-1935.webp",
  alt="Fachada de prédio bancário moderno de vidro em Brasília ao entardecer, com pessoas na calçada",
  corpo=[
   "A Caixa Econômica Federal não vai comprar o Banco de Brasília (BRB). O ministro da Fazenda, Dario Durigan, descartou nesta segunda-feira (14) a federalização do banco distrital, que atravessa uma crise financeira ligada às operações feitas com o Banco Master.",
   "Segundo Durigan, a Caixa já concluiu os estudos sobre a operação e o caminho não é a aquisição. Para o ministro, não faz sentido transferir para a Caixa um problema que é do BRB e do governo do Distrito Federal. Ele se reuniu nesta segunda com a governadora do Distrito Federal, Celina Leão, para discutir outras saídas.",
   "A compra pela Caixa era a alternativa preferida do governo distrital. Na quarta-feira (9), a Câmara Legislativa do Distrito Federal aprovou projeto que autoriza transferir o controle do BRB para outra instituição pública ou para a iniciativa privada, com a federalização como caminho preferencial e a privatização como alternativa.",
   "Com a porta da Caixa fechada, o Distrito Federal terá de apresentar outro plano para recuperar o banco, sem empurrar a conta para o contribuinte do país inteiro."],
  fonte_nome="Reuters",
  fonte_url="https://www.reuters.com/pt/economia/AOPJQAIIZFIYFJGY3ZTRAKMFHI-2026-12-14/"),
 dict(slug="congresso-vota-ldo-2027-34-vetos-terca-feira", cat="brasil", cat_label="Brasil",
  titulo="Congresso vota nesta terça a LDO de 2027 e analisa 34 vetos presidenciais",
  subtitulo="Sessão conjunta às 10h define as regras do Orçamento do ano que vem, com meta de superávit de R$ 73,22 bilhões; votação do Orçamento está prevista para quinta-feira (17)",
  raw="media-generation-bm-congresso-orcamento-0-ea2b8488-4561-4513-a4ba-d09109056d82.webp",
  img="brasil-mundo-congresso-orcamento-20261214-1935.webp",
  alt="Plenário do Congresso Nacional em sessão, com parlamentares e mesa diretora ao fundo",
  corpo=[
   "O Congresso Nacional entra na reta final do ano legislativo com a votação, nesta terça-feira (15), às 10h, do projeto da Lei de Diretrizes Orçamentárias (LDO) de 2027. Na mesma sessão conjunta, deputados e senadores analisam 34 vetos presidenciais, além de projetos de abertura de créditos orçamentários.",
   "O relatório final da LDO foi aprovado na quarta-feira (9) pela Comissão Mista de Orçamento. O texto fixa as regras para a elaboração do Orçamento de 2027, com meta de superávit de R$ 73,22 bilhões, o equivalente a 0,5% do PIB, e limite de tolerância de R$ 36,61 bilhões.",
   "Pelo texto, ficarão fora da conta do resultado primário de 2027 a parcela de precatórios e requisições de pequeno valor, os gastos com projetos estratégicos de defesa nacional e as despesas temporárias de saúde e educação custeadas pelo Fundo Social.",
   "Entre os vetos em análise estão dispositivos da Lei Geral do Esporte, do Estatuto Digital da Criança e do Adolescente e do marco legal do transporte público coletivo. A votação do Orçamento de 2027 pelo plenário do Congresso está prevista para quinta-feira (17), antes do recesso parlamentar."],
  fonte_nome="Agência Senado",
  fonte_url="https://portaldocomercio.org.br/diario-legislativo/ldo-de-2027-e-vetos-presidenciais-estao-na-pauta-do-congresso-na-terca/"),
 dict(slug="petroleo-sobe-tensao-oriente-medio-ataques-ira-houthis", cat="mundo", cat_label="Mundo",
  titulo="Petróleo sobe com novos ataques no Oriente Médio e volta a pressionar combustíveis",
  subtitulo="Brent avançou 0,7%, a US$ 85,39 o barril, após Irã atacar centro de drones em base no Kuwait e houthis reivindicarem cinco operações contra alvos na Arábia Saudita",
  raw="media-generation-bm-petroleo-oriente-medio-0-44cc2b11-ae91-4b25-9d59-073fd345d9c3.webp",
  img="brasil-mundo-petroleo-oriente-medio-20261214-1935.webp",
  alt="Plataforma de petróleo e navio petroleiro no mar ao pôr do sol, com céu laranja",
  corpo=[
   "Os preços do petróleo subiram nesta segunda-feira (14), se recuperando das mínimas de quatro meses, depois que novos ataques no Oriente Médio voltaram a preocupar os investidores. O barril do tipo Brent avançou 0,7%, a US$ 85,39, e o WTI, referência nos Estados Unidos, subiu 0,8%, a US$ 77,82.",
   "A Guarda Revolucionária do Irã atacou um centro de comunicações usado para guiar drones americanos na base aérea de Ali Al Salem, no Kuwait, segundo a agência estatal iraniana IRNA. No sábado (12), os houthis do Iêmen disseram ter realizado cinco operações contra alvos sauditas, entre eles o porto de Jeddah e uma estação de bombeamento do oleoduto que cruza o reino.",
   "O movimento acontece mesmo com sinais políticos que poderiam aliviar a tensão: a Câmara dos Estados Unidos aprovou, por margem apertada, resolução para suspender a participação americana e israelense na guerra contra o Irã sem autorização do Congresso. A Agência Internacional de Energia também projeta excedente menor de petróleo em 2027 do que se imaginava.",
   "Petróleo mais caro no mundo significa pressão sobre diesel, gasolina e frete no Brasil — custo que chega rápido ao preço dos alimentos e do transporte."],
  fonte_nome="Reuters",
  fonte_url="https://www.reuters.com/es/economia/IA64UXBCTZMEVJNRHGOCH5RPEA-2026-12-14/"),
 dict(slug="operacao-global-desmantela-ransomware-akira-12-mil-empresas", cat="mundo", cat_label="Mundo",
  titulo="Operação global desmantela rede do ransomware Akira, que mirou 12 mil empresas",
  subtitulo="Polícias de vários países apreenderam cerca de 300 servidores e 3 milhões de euros em dinheiro e criptomoedas; grupo é acusado de extorquir até 355 milhões de euros desde 2023",
  raw="media-generation-bm-ransomware-akira-0-df379fb5-220e-46a6-90e0-da6de2fd8248.webp",
  img="brasil-mundo-ransomware-akira-20261214-1935.webp",
  alt="Sala escura de operações cibernéticas com fileiras de servidores e monitores desfocados em luz azul",
  corpo=[
   "Polícias de todo o mundo desmantelaram a rede do ransomware Akira, grupo de hackers acusado de extorquir até 355 milhões de euros de empresas, informaram nesta segunda-feira (14) a Europol e a Agência Nacional contra o Crime do Reino Unido.",
   "A operação envolveu autoridades do Reino Unido, dos Estados Unidos, do Japão, de Singapura, da Suíça e de outros países. Um suspeito foi preso na Romênia, cerca de 300 servidores usados pelo grupo foram apreendidos ou desativados e 3 milhões de euros em dinheiro e criptomoedas foram recolhidos.",
   "Segundo a Europol, as autoridades identificaram 12 mil empresas e instituições alvo do Akira desde março de 2023. O grupo sequestrava os dados das vítimas e cobrava resgate para liberá-los, ameaçando divulgar as informações roubadas.",
   "O golpe mostra o tamanho do crime digital que atinge também empresas brasileiras: um ataque desse tipo pode parar hospital, prefeitura, indústria e comércio por dias, com prejuízo para quem depende do serviço."],
  fonte_nome="Reuters, com Europol e NCA",
  fonte_url="https://www.reuters.com/pt/tecnologia/NKQEL7GYUBMQRAAMPCOYNAAKTE-2026-12-14/"),
]

def esc(s): return H.escape(s, quote=True)

def imagem(a):
    src = BASE / "capas-raw-1935" / a["raw"]; dst = BASE / "images" / a["img"]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    for q in (82,76,70,64,58):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000: break
    print("capa", dst.name, dst.stat().st_size, flush=True)

def audio(a):
    dst = BASE / "audios" / f"{a['slug']}.mp3"
    if dst.exists(): print("audio existe", dst.name); return
    bruto = dst.with_name(".bruto-" + dst.name)
    texto = a["titulo"] + ". " + " ".join(a["corpo"]) + " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom."
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice",VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(dst)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", dst.name, dst.stat().st_size, flush=True)

# Template clonado da matéria da estreia (identidade homologada, menu PC/tablet 1 linha, nav v8)
tpl = (BASE/"brasil-e-mundo/stf-escala-5x2-tres-votos-transicao-quarta-feira.html").read_text(encoding="utf-8")
head_extra = tpl.split('<meta name="portal:audio"')[1].split("</head>")[0]
head_extra = head_extra.split("\n",1)[1]  # depois da meta de áudio
masthead = re.search(r"<header class=\"masthead\">.*?</header>", tpl, re.S).group(0)
footer = re.search(r"<footer class=\"footer\">.*?</footer>", tpl, re.S).group(0)
scripts = tpl.split("</footer>")[1].replace("</body>","").replace("</html>","").strip()

def pagina(a, outros):
    url = f"https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html"
    img_url = f"https://portal.livresom.com/images/{a['img']}"
    corpo = "\n".join(f"        <p>{esc(p)}</p>" for p in a["corpo"])
    rel = "\n".join(f'''        <article class="bm-card" data-cat="{o['cat']}">
          <span class="bm-selo">🌎 {esc(o['cat_label'])} · 14/12, {HORA}</span>
          <h3><a href="/brasil-e-mundo/{o['slug']}.html">{esc(o['titulo'])}</a></h3>
        </article>''' for o in outros[:3])
    ld = {"@context":"https://schema.org","@type":"NewsArticle",
      "mainEntityOfPage":{"@type":"WebPage","@id":url},"headline":a["titulo"],
      "description":a["subtitulo"],"image":[img_url],"datePublished":DATA_ISO,"dateModified":DATA_ISO,
      "author":{"@type":"Person","name":"Maikon Cristian",
        "@id":"https://portal.livresom.com/autor-maikon-cristian.html#person",
        "url":"https://portal.livresom.com/autor-maikon-cristian.html"},
      "publisher":{"@type":"NewsMediaOrganization","@id":"https://portal.livresom.com/#organization",
        "name":"Portal LivreSom","url":"https://portal.livresom.com",
        "logo":{"@type":"ImageObject","url":"https://portal.livresom.com/images/logo-portal.png"},
        "sameAs":["https://www.instagram.com/portal.livresom/"]},
      "articleSection":a["cat_label"],"inLanguage":"pt-BR"}
    share = "https://wa.me/?text=" + quote(a["titulo"] + " — Portal LivreSom " + url)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(a['titulo'])} — Portal LivreSom</title>
<meta name="description" content="{esc(a['subtitulo'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Portal LivreSom">
<meta property="og:title" content="{esc(a['titulo'])}">
<meta property="og:description" content="{esc(a['subtitulo'])}">
<meta property="og:image" content="{img_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="800">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{DATA_ISO}">
<meta property="article:section" content="{esc(a['cat_label'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(a['titulo'])}">
<meta name="twitter:description" content="{esc(a['subtitulo'])}">
<meta name="twitter:image" content="{img_url}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<meta name="portal:audio" content="/audios/{a['slug']}.mp3">
{head_extra}</head>
<body id="inicio">
{masthead}
<main class="layout artigo-layout">
  <article class="artigo">
    <nav class="breadcrumb" aria-label="Você está aqui">
      <a href="/index.html">Início</a> / <a href="/brasil-e-mundo.html">Brasil e Mundo</a> / {esc(a['cat_label'])}
    </nav>
    <div class="bm-hero">
      <div class="bm-kicker">🌎 BRASIL E MUNDO · {esc(a['cat_label'].upper())}</div>
      <h2>Só o que é <span>ultra importante</span></h2>
      <p>Área especial do Portal LivreSom, fora do feed da AMESC.</p>
    </div>
    <span class="section-label">{esc(a['cat_label'])} · 14/12, {HORA}</span>
    <h1>{esc(a['titulo'])}</h1>
    <p class="artigo-subtitulo">{esc(a['subtitulo'])}</p>
    <p class="byline">Por <a href="/autor-maikon-cristian.html">Maikon Cristian</a> — Portal LivreSom</p>
    <p class="artigo-data">14 de dezembro de 2026, às {HORA}</p>
    <figure class="artigo-cover">
      <img src="/images/{a['img']}" alt="{esc(a['alt'])}">
      <figcaption>Imagem ilustrativa</figcaption>
    </figure>
    <div class="artigo-corpo">
{corpo}
        <p>Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.</p>
    </div>
    <p class="source fonte-box">Fonte: <a href="{a['fonte_url']}" target="_blank" rel="noopener">{esc(a['fonte_nome'])}</a></p>
    <div class="share-row">
      <a class="whatsapp-share" href="{share}" target="_blank" rel="noopener">Compartilhar no WhatsApp</a>
      <a class="voltar-portal" href="/brasil-e-mundo.html">← Brasil e Mundo</a>
    </div>
  </article>
  <section class="relacionadas">
    <h2 class="section-title"><span>Mais de Brasil e Mundo</span></h2>
{rel}
  </section>
</main>
{footer}
{scripts}
</body>
</html>
"""

def main():
    for a in ARTIGOS: imagem(a)
    for a in ARTIGOS: audio(a)
    for a in ARTIGOS:
        outros = [o for o in ARTIGOS if o is not a]
        (BASE/"brasil-e-mundo"/f"{a['slug']}.html").write_text(pagina(a,outros), encoding="utf-8")
    # brasil-mundo.json: novas na frente
    dados = json.loads((BASE/"brasil-mundo.json").read_text(encoding="utf-8"))
    slugs = {d["slug"] for d in dados}
    novas = [{"slug":a["slug"],"categoria":a["cat"],"titulo":a["titulo"],"subtitulo":a["subtitulo"],
              "imagem":f"/images/{a['img']}","url":f"/brasil-e-mundo/{a['slug']}.html",
              "audio":f"/audios/{a['slug']}.mp3","data":DATA_ISO,
              "fonte":a["fonte_nome"],"fonte_url":a["fonte_url"]}
             for a in ARTIGOS if a["slug"] not in slugs]
    dados = novas + dados
    (BASE/"brasil-mundo.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("brasil-mundo.json", len(dados))
    # Cards no topo da lista da área (preserva capa oficial/abas/responsivo)
    area = (BASE/"brasil-e-mundo.html").read_text(encoding="utf-8")
    cards = "\n".join(f'''      <article class="bm-card" data-cat="{a['cat']}">
        <a href="/brasil-e-mundo/{a['slug']}.html"><img src="/images/{a['img']}" alt="{esc(a['alt'])}" loading="lazy"></a>
        <p class="img-caption">Imagem ilustrativa</p>
        <span class="bm-selo">🌎 {esc(a['cat_label'])} · 14/12, {HORA}</span>
        <h3><a href="/brasil-e-mundo/{a['slug']}.html">{esc(a['titulo'])}</a></h3>
        <p>{esc(a['subtitulo'])}</p>
        <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
      </article>''' for a in ARTIGOS if a["slug"] not in area)
    marca = '<section class="bm-lista" aria-label="Notícias de Brasil e Mundo">'
    assert marca in area
    if cards: area = area.replace(marca, marca+"\n"+cards, 1)
    area = area.replace('<p class="bm-vazio" hidden>Nenhuma notícia ultra importante de economia nesta edição. A área só publica quando o fato merece.</p>',
                        '<p class="bm-vazio" hidden>Nenhuma notícia nesta categoria nesta edição.</p>')
    (BASE/"brasil-e-mundo.html").write_text(area, encoding="utf-8")
    # Sitemap
    sm = (BASE/"sitemap.xml").read_text(encoding="utf-8"); add=""
    for a in ARTIGOS:
        u = f"https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html"
        if u not in sm:
            add += (f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-14</lastmod>\n"
                    f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
    if add:
        assert "</urlset>" in sm
        (BASE/"sitemap.xml").write_text(sm.replace("</urlset>",add+"</urlset>",1),encoding="utf-8")
    print("OK 7 matérias 19:35")

if __name__ == "__main__": main()
