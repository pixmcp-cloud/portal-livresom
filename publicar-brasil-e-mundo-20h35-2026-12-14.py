#!/usr/bin/env python3
"""Edição 20:35 Brasil e Mundo (7 matérias). Fora do feed AMESC."""
import html as H, json, re, subprocess
from pathlib import Path
from urllib.parse import quote
from PIL import Image

BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-14T20:35:00-03:00"; HORA = "20:35"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello, exclusiva da sessão

ARTIGOS = [
 dict(slug="morre-cacique-raoni-94-anos-luto-oficial-tres-dias", cat="brasil", cat_label="Brasil",
  titulo="Morre o cacique Raoni, aos 94 anos; Lula decreta luto oficial de três dias",
  subtitulo="Liderança histórica do povo Kayapó e referência mundial na defesa da Amazônia morreu em Peixoto de Azevedo, no Mato Grosso, após meses em cuidados paliativos",
  raw="media-generation-bm2035-raoni-amazonia-0-e86b0c0b-f3ef-4487-b620-13296e7cebb3.webp",
  img="brasil-mundo-raoni-amazonia-20261214-2035.webp",
  alt="Líder indígena idoso de costas, com cocar de penas, diante de rio e floresta amazônica ao pôr do sol",
  corpo=[
   "O cacique Raoni Metuktire, uma das maiores lideranças indígenas do Brasil, morreu nesta segunda-feira (14), aos 94 anos, em Peixoto de Azevedo, no norte do Mato Grosso. A morte foi confirmada pelo Ministério dos Povos Indígenas, que manifestou profundo pesar pelo falecimento.",
   "Raoni estava em cuidados paliativos desde setembro, após o diagnóstico de um câncer no aparelho digestório. No sábado, ele voltou a ser internado no Hospital Regional de Peixoto de Azevedo com taquicardia, queda de pressão, falta de ar e inchaço generalizado.",
   "Líder do povo Kayapó, Raoni ganhou projeção internacional na defesa dos direitos dos povos indígenas, da demarcação de terras e da preservação da Amazônia. Sua voz atravessou fronteiras e sensibilizou líderes e públicos em vários países ao longo de décadas.",
   "O presidente Luiz Inácio Lula da Silva decretou luto oficial de três dias em todo o país. Em mensagem de pesar, Lula chamou Raoni de gigante e referência na defesa do meio ambiente e dos povos que vivem em harmonia com a natureza, e afirmou que seu espírito corajoso e inabalável segue vivo."],
  fonte_nome="UOL Notícias e Ministério dos Povos Indígenas",
  fonte_url="https://noticias.uol.com.br/politica/ultimas-noticias/2026/12/14/lula-lamenta-morte-cacique-raoni.ghtm"),
 dict(slug="brasil-reconhece-responsabilidade-chacina-candelaria-33-anos", cat="brasil", cat_label="Brasil",
  titulo="Brasil reconhece responsabilidade pela Chacina da Candelária e pede desculpas 33 anos depois",
  subtitulo="Acordo assinado no Rio prevê indenizações a sobreviventes e familiares, atendimento à saúde, memorial às vítimas e medidas para proteger crianças e adolescentes em situação de rua",
  raw="media-generation-bm2035-candelaria-memoria-0-050b020b-2a1a-44ce-a39d-25e4d97ab37b.webp",
  img="brasil-mundo-candelaria-memoria-20261214-2035.webp",
  alt="Velas e flores brancas em memorial diante de igreja histórica iluminada no centro do Rio à noite",
  corpo=[
   "O Estado brasileiro reconheceu oficialmente, nesta segunda-feira (14), a responsabilidade internacional pela Chacina da Candelária e pediu desculpas às vítimas, aos sobreviventes e aos familiares. A solenidade foi realizada no Rio de Janeiro, mais de 33 anos depois do crime que matou oito crianças, adolescentes e jovens.",
   "Na cerimônia, foi assinado o acordo de cumprimento das recomendações da Comissão Interamericana de Direitos Humanos, que em relatório de 2023 reconheceu a responsabilidade do Brasil pelas violações relacionadas à chacina e aos atentados posteriores contra sobreviventes.",
   "O acordo prevê indenizações, atendimento à saúde, preservação da memória das vítimas e medidas de prevenção de novas violações, especialmente voltadas à proteção de crianças e adolescentes em situação de rua. Também estão previstos um censo dessa população e a criação de um memorial.",
   "A chacina aconteceu na madrugada de 23 de julho de 1993, quando homens armados abriram fogo contra crianças e adolescentes que dormiam perto da Igreja da Candelária, no centro do Rio. O caso chegou à Comissão Interamericana em 1998 e só agora teve o reconhecimento formal do Estado brasileiro."],
  fonte_nome="Advocacia-Geral da União (AGU) e UOL Notícias",
  fonte_url="https://www.gov.br/agu/pt-br/comunicacao/noticias/agu-participa-de-acordo-historico-de-reparacao-as-vitimas-da-chacina-da-candelaria"),
 dict(slug="onu-civis-mortos-ucrania-alta-76-por-cento-seis-meses", cat="mundo", cat_label="Mundo",
  titulo="ONU: mortes de civis na Ucrânia sobem 76% em seis meses e atingem o maior nível desde 2022",
  subtitulo="Entre junho e novembro, foram verificados 2.087 civis mortos e 12.390 feridos em território controlado por Kiev; alto comissário pede fim dos ataques à infraestrutura civil",
  raw="media-generation-bm2035-onu-ucrania-0-69b364fc-5ed0-4de2-a664-985370ec30ff.webp",
  img="brasil-mundo-onu-ucrania-20261214-2035.webp",
  alt="Prédio residencial destruído e escombros cobertos de neve no inverno, com socorristas ao longe",
  corpo=[
   "O número de civis mortos e feridos na Ucrânia deu um salto no segundo semestre deste ano. Entre 1º de junho e 30 de novembro, a Organização das Nações Unidas verificou 2.087 civis mortos e 12.390 feridos em território controlado pelo governo ucraniano, uma alta de 76% em relação ao mesmo período do ano passado.",
   "Os dados foram apresentados nesta segunda-feira (14), em Genebra, pelo alto comissário da ONU para os Direitos Humanos, Volker Türk, que pediu o fim dos ataques contra a infraestrutura civil essencial, como energia e aquecimento, em pleno inverno europeu.",
   "Segundo o relatório, em cada um dos seis meses analisados o número de vítimas civis superou o do mesmo mês de todos os anos anteriores da guerra, incluindo 2022, o primeiro ano da invasão em larga escala. Nos territórios ocupados pela Rússia, a ONU verificou ao menos 108 civis mortos e 274 feridos, mas alerta que o total real deve ser bem maior, pela falta de acesso às áreas.",
   "Os números mostram uma guerra cada vez mais dura para quem não está no front: famílias em cidades longe da linha de batalha enfrentam bombardeios, apagões e noites de frio sem aquecimento."],
  fonte_nome="ONU Direitos Humanos",
  fonte_url="https://www.unognewsroom.org/story/en/3362/un-human-rights-high-commissioner-volker-turk-update-on-human-rights-in-ukraine-14-december-2026"),
 dict(slug="ataques-ia-nasa-80-orgaos-eua-falha-microsoft", cat="mundo", cat_label="Mundo",
  titulo="Ataques com inteligência artificial atingem a Nasa e cerca de 80 órgãos dos Estados Unidos",
  subtitulo="Invasores exploraram falha em software da Microsoft e, segundo os registros, roubaram credenciais e arquivos de e-mail da agência espacial; empresas de segurança estimam mais de 300 vítimas potenciais",
  raw="media-generation-bm2035-nasa-ataque-ia-0-63cf426b-9acc-436b-b9f0-66b036c400e6.webp",
  img="brasil-mundo-nasa-ataque-ia-20261214-2035.webp",
  alt="Sala de controle espacial escura em luz azul, com operadores de costas diante de grandes telões",
  corpo=[
   "Uma nova onda de ataques digitais auxiliados por inteligência artificial atingiu a Nasa, o Departamento de Energia e o Escritório de Patentes dos Estados Unidos, além de quase 80 outros órgãos federais, estaduais e locais. Os invasores exploraram uma vulnerabilidade recém-divulgada no software Internet Information Services, da Microsoft, usado para hospedar sites e serviços online.",
   "As invasões foram detectadas nos últimos dias por empresas de segurança digital, depois que a dupla de hackers responsável expôs por descuido os próprios registros na internet. Entre os alvos aparecem também o Serviço Nacional de Parques, o Laboratório Nacional de Oak Ridge, instalação de pesquisa nuclear e supercomputação, e o Complexo de Segurança Nacional de Nevada.",
   "No caso da Nasa, os registros dos invasores indicam o roubo de credenciais de acesso e de arquivos de caixas de e-mail. O Escritório de Patentes confirmou uma intrusão deliberada, mas afirmou que o impacto foi muito limitado. A gravidade completa das invasões ainda não foi determinada.",
   "Especialistas alertam que a inteligência artificial permite aos atacantes agir até 100 vezes mais rápido do que antes. As empresas que rastrearam a campanha estimam que o total de vítimas potenciais possa passar de 300, um alerta para governos e empresas do mundo inteiro, inclusive no Brasil."],
  fonte_nome="Reuters",
  fonte_url="https://www.reuters.com/pt/tecnologia/GY4RU4HHDJLUZMGA6VD6X6KWSQ-2026-12-14/"),
 dict(slug="papa-leao-xiv-primeiros-sete-cardeais-fevereiro", cat="mundo", cat_label="Mundo",
  titulo="Papa Leão XIV anuncia os primeiros sete cardeais de seu pontificado, sem nenhum latino-americano",
  subtitulo="Nomeados de Itália, França, Angola, Inglaterra, Croácia, Estados Unidos e Etiópia serão criados cardeais em 22 de fevereiro, no consistório convocado pelo pontífice",
  raw="media-generation-bm2035-papa-cardeais-0-d229a82f-03f7-4e85-8600-5c401761b18c.webp",
  img="brasil-mundo-papa-cardeais-20261214-2035.webp",
  alt="Cardeais de vestes vermelhas de costas caminhando na Praça de São Pedro, no Vaticano, ao entardecer",
  corpo=[
   "O papa Leão XIV anunciou os primeiros sete cardeais de seu pontificado. Os nomes foram divulgados no domingo (13), após a oração do Ângelus, na Praça de São Pedro, e a criação oficial acontece em 22 de fevereiro do ano que vem, no primeiro dia do consistório já convocado pelo pontífice.",
   "A lista reúne Filippo Iannone, prefeito do Dicastério para os Bispos; Laurent Ulrich, arcebispo de Paris; José Manuel Imbamba, arcebispo de Saurimo, em Angola; Richard Moth, arcebispo de Westminster, na Inglaterra; Dražen Kutleša, arcebispo de Zagreb, na Croácia; Ronald Hicks, arcebispo de Nova York; e Tesfaye Tadesse Gebresilasie, arcebispo de Adis Abeba, na Etiópia.",
   "Não há nenhum latino-americano entre os escolhidos, em uma seleção que combina cargos de confiança na Cúria Romana com arcebispos de grandes dioceses da Europa, da África e dos Estados Unidos.",
   "Os cardeais formam o colégio que aconselha o papa e, entre os menores de 80 anos, elege o próximo pontífice. A primeira leva de Leão XIV começa a desenhar o perfil que ele quer para o futuro da Igreja Católica."],
  fonte_nome="CNBB e UOL Notícias",
  fonte_url="https://www.cnbb.org.br/leao-xiv-anuncia-a-criacao-de-sete-novos-cardeais-em-22-de-fevereiro/"),
 dict(slug="cade-processo-meta-ias-rivais-whatsapp", cat="economia", cat_label="Economia",
  titulo="Cade abre processo contra a Meta por barrar inteligências artificiais rivais no WhatsApp",
  subtitulo="Órgão antitruste vê indícios de abuso de posição dominante para favorecer o Meta AI; empresas do grupo terão de apresentar defesa e podem ser multadas em caso de condenação",
  raw="media-generation-bm2035-cade-meta-whatsapp-0-04cf2a17-dc54-41b2-b498-2be9ddf20d8a.webp",
  img="brasil-mundo-cade-meta-whatsapp-20261214-2035.webp",
  alt="Mão segurando smartphone com aplicativo de mensagens, com arquitetura de Brasília desfocada ao fundo",
  corpo=[
   "O Conselho Administrativo de Defesa Econômica, o Cade, abriu processo administrativo contra a Meta para apurar se as restrições a assistentes de inteligência artificial de terceiros no WhatsApp prejudicam a concorrência no Brasil. A decisão, assinada na sexta-feira (11), foi publicada nesta segunda-feira (14) no Diário Oficial da União.",
   "Segundo a Superintendência-Geral do Cade, há indícios de que a Meta usou a posição dominante do WhatsApp no mercado de aplicativos de mensagens para favorecer o próprio assistente, o Meta AI, ao restringir o acesso de concorrentes como Luzia e Zapia, que denunciaram o caso.",
   "O órgão já havia determinado, em medida preventiva, a suspensão das restrições e o restabelecimento das condições anteriores de acesso à plataforma. A Meta também foi autuada por descumprir essa medida ao criar uma política de cobrança específica para provedores de inteligência artificial.",
   "As empresas do grupo serão notificadas para apresentar defesa e indicar provas. Ao fim da investigação, o Cade pode recomendar a condenação ou o arquivamento do caso. Em caso de condenação, a Meta está sujeita às sanções da lei de defesa da concorrência, que incluem multa. O desfecho afeta milhões de brasileiros que usam assistentes no aplicativo de mensagens mais popular do país."],
  fonte_nome="Cade (gov.br) e Tecnoblog",
  fonte_url="https://www.gov.br/cade/pt-br/assuntos/noticias/cade-instaura-processo-administrativo-contra-a-meta-por-restricoes-a-oferta-de-servicos-de-inteligencia-artificial-no-whatsapp"),
 dict(slug="empresas-550-bilhoes-dividas-vencem-2027-2028-fitch", cat="economia", cat_label="Economia",
  titulo="Empresas brasileiras têm R$ 550 bilhões em dívidas vencendo até 2028, com juros ainda altos",
  subtitulo="Levantamento da Fitch com 300 companhias estima R$ 210 bilhões só em 2027; mercado de crédito segue aberto, mas muito mais seletivo, e rebaixamentos superam elevações de nota",
  raw="media-generation-bm2035-empresas-dividas-0-386f6bfa-5ba8-4765-8a52-baf4844347ab.webp",
  img="brasil-mundo-empresas-dividas-20261214-2035.webp",
  alt="Mesa de escritório com calculadora e documentos financeiros diante de torres corporativas sob céu nublado",
  corpo=[
   "As empresas brasileiras vão enfrentar uma montanha de vencimentos nos próximos dois anos. Segundo levantamento da Fitch Ratings com um grupo de 300 companhias, são R$ 550 bilhões em dívidas a renegociar ou refinanciar em 2027 e 2028, em um cenário de juros elevados e crédito mais restrito.",
   "Só em 2027, os compromissos somam cerca de R$ 210 bilhões, entre dívidas bancárias, debêntures e títulos emitidos no exterior. Em 2028, vencem outros R$ 340 bilhões. No mercado de capitais, pelo menos R$ 253 bilhões em debêntures terão vencimentos ou amortizações no período.",
   "A taxa Selic, mantida em 13,75% ao ano, deve seguir em dois dígitos, o que encarece a rolagem das dívidas. Segundo a Fitch, o mercado continua aberto, mas muito mais criterioso: neste ano, para cada empresa que teve a nota de crédito elevada, outras duas e meia foram rebaixadas.",
   "Quando o crédito aperta para as grandes empresas, o efeito desce a cadeia: fornecedores recebem mais tarde, investimentos são adiados e empregos ficam sob pressão. É o custo do juro alto aparecendo no caixa de quem produz e emprega no país."],
  fonte_nome="Folha de S.Paulo, com dados da Fitch Ratings",
  fonte_url="https://www.contabeis.com.br/noticias/81791/empresas-enfrentam-r-550-bi-em-dividas-ate-2028/"),
]

def esc(s): return H.escape(s, quote=True)

def imagem(a):
    src = BASE / "capas-raw-2035" / a["raw"]; dst = BASE / "images" / a["img"]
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
tpl = (BASE/"brasil-e-mundo/russia-anuncia-tres-treguas-ucrania-natal-ano-novo.html").read_text(encoding="utf-8")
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
    <div class="bm-hero bm-banner" style="padding:18px 20px;margin:14px 0">
      <h2 style="font-size:clamp(22px,5vw,34px);margin:0">BRASIL E MUNDO — <span>Só o que é relevante.</span></h2>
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
    cards = "\n".join(f'''      <article class="bm-card" data-cat="{a['cat']}" data-dia="2026-12-14" data-slug="{a['slug']}">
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
    print("OK 7 matérias 20:35")

if __name__ == "__main__": main()
