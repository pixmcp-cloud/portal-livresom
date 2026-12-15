#!/usr/bin/env python3
"""Edição 21:35 Brasil e Mundo (7 matérias). Fora do feed AMESC."""
import html as H, json, re, subprocess
from pathlib import Path
from urllib.parse import quote
from PIL import Image

BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-14T21:35:00-03:00"; HORA = "21:35"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello, exclusiva da sessão

ARTIGOS = [
 dict(slug="argentina-classifica-pcc-comando-vermelho-organizacoes-terroristas", cat="brasil", cat_label="Brasil",
  titulo="Argentina classifica PCC e Comando Vermelho como organizações terroristas",
  subtitulo="Governo de Javier Milei incluiu as duas facções brasileiras e outros seis grupos no registro argentino de entidades vinculadas ao terrorismo, seguindo decisão adotada pelos Estados Unidos",
  raw="media-generation-bm2135-argentina-pcc-cv-0-44ff2791-2728-40d6-b9e0-59556f011c14.webp",
  img="brasil-mundo-argentina-pcc-cv-20261214-2135.webp",
  alt="Ponte sobre rio largo cercado de mata na fronteira ao entardecer, com veículos ao longe",
  corpo=[
   "O governo da Argentina classificou nesta segunda-feira (14) o Primeiro Comando da Capital (PCC) e o Comando Vermelho como organizações terroristas. O comunicado, assinado pelo presidente Javier Milei e datado de sábado (12), inclui as duas facções brasileiras entre oito organizações inseridas no Registro Público de Pessoas e Entidades Vinculadas a Atos de Terrorismo e seu Financiamento, o RePET.",
   "Segundo a Casa Rosada, as facções mantêm vínculos operacionais com estruturas do crime organizado que atuam na Argentina e com outras organizações terroristas, especialmente na região da Tríplice Fronteira, entre Brasil, Argentina e Paraguai. O governo argentino descreve o PCC como a maior organização criminosa do Brasil e da América Latina, com mais de 40 mil integrantes, e atribui ao Comando Vermelho atuação no tráfico de drogas e de armas e na extorsão.",
   "Além das duas facções brasileiras, a lista reúne os cartéis mexicanos do Golfo e do Nordeste, a Segunda Marquetalia e o Clã do Golfo, da Colômbia, a Mara Salvatrucha (MS-13) e o capítulo Sudão da Irmandade Muçulmana. A decisão foi coordenada pela Chancelaria e pelos ministérios da Segurança e da Justiça, com a Secretaria de Inteligência de Estado.",
   "A medida segue o caminho dos Estados Unidos, que passaram a tratar PCC e Comando Vermelho como organizações terroristas estrangeiras em junho deste ano, apesar das gestões do Brasil para evitar a classificação. Com a inclusão no RePET, a Argentina pode aplicar sanções financeiras e operacionais contra as facções em seu território."],
  fonte_nome="Governo da Argentina e UOL Notícias",
  fonte_url="https://noticias.uol.com.br/politica/ultimas-noticias/2026/12/14/argentina-inclui-pcc-e-comando-vermelho-em-lista-de-terrorismo.ghtm"),
 dict(slug="putin-g20-miami-exige-eleicoes-ucrania-zelenski-fora", cat="mundo", cat_label="Mundo",
  titulo="No G20 em Miami, Putin exige novas eleições na Ucrânia; Zelenski ficou fora da cúpula",
  subtitulo="Presidente russo falou por videoconferência a convite de Trump, questionou a legitimidade do governo ucraniano e foi rebatido por líderes europeus presentes ao encontro",
  raw="media-generation-bm2135-putin-g20-0-e8b2c974-3d3e-4854-8c70-68112b1fdf84.webp",
  img="brasil-mundo-putin-g20-20261214-2135.webp",
  alt="Líderes de terno de costas em sala de cúpula internacional olhando para grande telão de videoconferência",
  corpo=[
   "O presidente da Rússia, Vladimir Putin, usou nesta segunda-feira (14) o palco da cúpula do G20, em Miami, para apresentar suas exigências para o fim da guerra na Ucrânia. Falando por videoconferência, a convite do presidente dos Estados Unidos, Donald Trump, Putin agradeceu os esforços americanos por um acordo de paz, questionou a legitimidade do presidente ucraniano, Volodimir Zelenski, e exigiu novas eleições na Ucrânia como condição para encerrar a invasão.",
   "Putin recusou o convite para participar presencialmente do encontro, realizado no resort Trump National Doral Miami, e foi representado na sala pelo chanceler Serguei Lavrov. Zelenski, por sua vez, não foi convidado, embora líderes de mais de uma dezena de países fora do G20 tenham recebido convite. Trump justificou a decisão afirmando que a Rússia é membro do grupo e a Ucrânia, não.",
   "A intervenção provocou reação dos líderes europeus presentes, que condenaram a invasão russa e lembraram que Putin pode encerrar o conflito quando quiser. A presidente da Comissão Europeia, Ursula von der Leyen, afirmou que foi o presidente russo quem decidiu iniciar a guerra e que cabe a ele pôr fim a ela.",
   "Zelenski reagiu nas redes sociais agradecendo o apoio dos aliados europeus e afirmou que, mesmo fora da cúpula, a Ucrânia esteve no centro das discussões. O encontro de dois dias, que termina nesta terça-feira (15), tem ainda comércio, tarifas entre Estados Unidos e China e inteligência artificial na agenda."],
  fonte_nome="USA Today e UOL Notícias, com Associated Press",
  fonte_url="https://www.usatoday.com/story/news/world/2026/12/14/vladimir-putin-end-ukraine-war-demands-g20-summit/93232800007/"),
 dict(slug="explosao-fabrica-servia-14-mortos-1700-feridos-6-mil-evacuados", cat="mundo", cat_label="Mundo",
  titulo="Explosão em fábrica de explosivos na Sérvia deixa 14 mortos, mais de 1.700 feridos e evacua cidade inteira",
  subtitulo="Detonações destruíram a fábrica Prva Iskra, perto de Belgrado; quase 6 mil moradores de Barič deixaram suas casas e a causa do desastre ainda é investigada",
  raw="media-generation-bm2135-servia-explosao-0-96705f75-ae63-427e-8301-68aef41d0503.webp",
  img="brasil-mundo-servia-explosao-20261214-2135.webp",
  alt="Fábrica industrial destruída com fumaça subindo e socorristas de costas diante dos escombros",
  corpo=[
   "Uma série de explosões em uma fábrica de explosivos na Sérvia matou 14 pessoas, deixou mais de 1.700 feridos e obrigou a evacuação de quase todos os cerca de 6 mil moradores de Barič, a sudoeste de Belgrado. As detonações começaram na madrugada de sábado (12) na fábrica Prva Iskra, produtora de TNT e de materiais de defesa para uso militar e industrial, e destruíram as instalações.",
   "Nesta segunda-feira (14), ainda havia fumaça no local e equipes de resgate retomaram a busca nos prédios destruídos. Cerca de 150 pessoas permaneciam internadas, 15 delas em unidades de terapia intensiva, segundo a principal clínica de Belgrado. A maioria dos evacuados ficou com familiares e amigos, e 141 pessoas se abrigaram em um centro de exposições da capital.",
   "O presidente interino da Sérvia, Aleksandar Čupić, pediu cautela contra especulações enquanto a investigação, conduzida pela Promotoria para o Crime Organizado com polícia e Forças Armadas, apura a causa das explosões. O diretor da fábrica afirmou que a primeira detonação ocorreu em uma instalação de secagem automatizada que deveria ser absolutamente segura. A hipótese de sabotagem não foi descartada pelas autoridades.",
   "O governo decretou três dias de luto nacional. A Prva Iskra, fundada em 1938, é uma das poucas grandes produtoras de TNT da Europa e já havia registrado um acidente grave em 2006, quando uma explosão matou três trabalhadores."],
  fonte_nome="UOL Notícias e CNN, com informações da RTS",
  fonte_url="https://noticias.uol.com.br/internacional/ultimas-noticias/2026/12/14/explosao-mata-14-e-obriga-quase-6-mil-a-deixar-cidade-na-servia.ghtm"),
 dict(slug="reino-unido-acusa-russia-ciberataque-setor-energetico-sancoes", cat="mundo", cat_label="Mundo",
  titulo="Reino Unido acusa Rússia de ciberataque inédito contra seu setor de energia e anuncia sanções",
  subtitulo="Governo britânico diz ter quase certeza de que unidade do serviço secreto russo FSB atacou a infraestrutura energética em junho; Kremlin nega e chama acusação de infundada",
  raw="media-generation-bm2135-reino-unido-ciberataque-0-3a9bda80-4771-4eb6-8c3c-bb61aa23b8c4.webp",
  img="brasil-mundo-reino-unido-ciberataque-20261214-2135.webp",
  alt="Subestação de energia elétrica cercada à noite, com torres de transmissão e luzes de segurança",
  corpo=[
   "O Reino Unido acusou nesta segunda-feira (14) a Rússia de ter realizado, em junho, o primeiro ciberataque estatal contra a infraestrutura energética britânica. O primeiro-ministro Andy Burnham afirmou, a caminho da cúpula do G20 em Miami, que Londres tem quase certeza de que a ação foi executada pelo Centro 16, unidade de ciberespionagem do FSB, o serviço secreto russo.",
   "Segundo o governo britânico, o ataque teve impacto limitado e em nenhum momento ameaçou o fornecimento de energia do país, nem atingiu instalações nucleares. Londres não revelou publicamente qual foi o alvo, quanto durou a invasão ou quem foi afetado. A mesma unidade é acusada de uma operação cibernética contra a rede elétrica da Polônia em dezembro de 2025.",
   "Como resposta, o Reino Unido anunciou sanções contra o Centro 16. Burnham afirmou que a agressão russa não para nas fronteiras da Ucrânia e que o ataque mostra até onde o Kremlin está disposto a ir, mas disse não pretender elevar a tensão com Moscou.",
   "O Kremlin negou as acusações e as classificou como totalmente infundadas. A embaixada russa em Londres afirmou que a Rússia não tem planos, razões nem intenções de atacar o Reino Unido. O anúncio britânico ocorre às vésperas de um alerta do comando militar do país de que Putin deve intensificar, em 2027, a pressão sobre a Ucrânia e a guerra híbrida contra a Europa."],
  fonte_nome="Reuters e El País",
  fonte_url="https://www.reuters.com/de/welt/grobritannien-wirft-russland-cyberangriff-vor-kreml-dementiert-2026-12-14/"),
 dict(slug="evasao-licenciaturas-22-mil-professores-ano-brasil", cat="brasil", cat_label="Brasil",
  titulo="Evasão nas licenciaturas tira do Brasil 22 mil novos professores por ano",
  subtitulo="Seis em cada dez estudantes abandonam os cursos antes de se formar; conter o abandono cobriria 70% da carência de docentes projetada para a próxima década, aponta estudo",
  raw="media-generation-bm2135-professores-licenciatur-0-da45c3c2-d81a-4ac4-9b0f-a886822fa335.webp",
  img="brasil-mundo-professores-licenciatura-20261214-2135.webp",
  alt="Sala de aula universitária com muitas cadeiras vazias e poucos estudantes de costas ao fundo",
  corpo=[
   "O Brasil poderia formar cerca de 22 mil professores a mais por ano apenas evitando que estudantes abandonem os cursos de Pedagogia e demais licenciaturas. É o que mostra estudo inédito do Movimento Profissão Docente, divulgado nesta segunda-feira (14). Segundo o levantamento, conter a evasão supriria 70% da carência de docentes projetada para os anos de maior demanda da próxima década.",
   "A dimensão do abandono é grande: cerca de seis em cada dez estudantes de licenciatura desistem antes de se formar, de acordo com dados do Instituto Nacional de Estudos e Pesquisas Educacionais, o Inep, citados no estudo. Dos que ingressaram em 2020, 60,6% haviam abandonado o curso até 2024. Em Matemática, Física e Sociologia, a desistência chegou a 74% entre os ingressantes de 2016.",
   "O estudo projeta que o Brasil precisará de 581 mil novos professores, em escolas públicas e privadas, entre 2026 e 2036, dos quais cerca de 461 mil apenas para substituir quem vai se aposentar. Um em cada cinco professores em atividade deve se aposentar até 2036. Pedagogia é o curso em que o combate à evasão teria maior impacto, com potencial de 16,1 mil profissionais a mais por ano.",
   "Para o diretor-geral do Movimento Profissão Docente, Haroldo Corrêa Rocha, a principal ferramenta contra a evasão é a bolsa de estudos, por uma razão econômica: cerca de 80% das famílias dos estudantes de licenciatura têm renda de até três salários mínimos. O Ministério da Educação mantém o Pé-de-Meia Licenciaturas, que paga bolsa mensal de R$ 1.050 a estudantes presenciais com nota alta no Enem e ofereceu até 12 mil bolsas em 2026."],
  fonte_nome="O Estado de S. Paulo (Estadão), com estudo do Movimento Profissão Docente",
  fonte_url="https://painelrioverde.wordpress.com/2026/12/14/por-que-as-escolas-perdem-22-mil-novos-professores-por-ano-no-brasil/"),
 dict(slug="ipca-482-por-cento-12-meses-acima-teto-meta-alimentos", cat="economia", cat_label="Economia",
  titulo="Inflação oficial vai a 4,82% em 12 meses, acima do teto da meta, puxada pelos alimentos",
  subtitulo="IPCA subiu 0,36% em novembro e acumulou o terceiro mês seguido acima do limite de 4,5%; para o ano fechar dentro do teto, dezembro teria de ficar perto de zero",
  raw="media-generation-bm2135-ipca-inflacao-0-d958372f-a457-46fe-824b-1db443cbf870.webp",
  img="brasil-mundo-ipca-inflacao-20261214-2135.webp",
  alt="Carrinho de supermercado com alimentos básicos diante de prateleiras desfocadas",
  corpo=[
   "A inflação oficial do Brasil acelerou em novembro e segue acima do teto da meta. O Índice Nacional de Preços ao Consumidor Amplo, o IPCA, subiu 0,36% no mês, depois de avançar 0,14% em outubro, e acumulou alta de 4,82% em 12 meses, segundo o Instituto Brasileiro de Geografia e Estatística, o IBGE. No ano, de janeiro a novembro, a alta é de 4,47%.",
   "É o terceiro mês consecutivo em que a inflação de 12 meses fica acima do limite de tolerância da meta, cujo centro é de 3% e o teto, de 4,5%. Segundo o IBGE, para 2026 fechar dentro do teto, o IPCA de dezembro precisaria ficar em no máximo cerca de 0,03%, praticamente zero, em um mês tradicionalmente pressionado pelo consumo de fim de ano.",
   "Quem puxou os preços foi a comida. O grupo alimentação e bebidas subiu com força em novembro, e a alimentação no domicílio avançou 2,01% no mês, levando a alta acumulada em 12 meses desse item a mais de 8%. O IBGE apontou o clima, que atrasou a maturação e reduziu a oferta de produtos como o tomate, e a menor oferta de carnes entre os fatores da alta.",
   "Com a inflação resistente, o Banco Central manteve a taxa Selic em 13,75% ao ano na última reunião do Copom, em decisão unânime, pela segunda vez seguida. Juros nesse patamar encarecem o crédito para famílias e empresas e são a principal ferramenta do Banco Central para tentar trazer os preços de volta à meta."],
  fonte_nome="IBGE e UOL Economia",
  fonte_url="https://economia.uol.com.br/colunas/jose-paulo-kupfer/2026/12/11/inflacao-sobe-mesmo-com-atividade-mais-fraca-via-choque-em-alimentos.htm"),
 dict(slug="pis-pasep-265-mil-nao-sacaram-prazo-30-dezembro-1621", cat="economia", cat_label="Economia",
  titulo="Mais de 265 mil trabalhadores ainda não sacaram o abono PIS/Pasep; prazo termina dia 30",
  subtitulo="Benefício de até R$ 1.621, referente ao trabalho com carteira assinada em 2024, fica disponível até 30 de dezembro; depois, o dinheiro volta para o Fundo de Amparo ao Trabalhador",
  raw="media-generation-bm2135-pis-pasep-0-c066e9c4-5a61-430c-80bc-5a0b236f95b0.webp",
  img="brasil-mundo-pis-pasep-20261214-2135.webp",
  alt="Trabalhador de costas diante de caixa eletrônico de agência bancária, segurando cartão e carteira de trabalho",
  corpo=[
   "Mais de 265 mil trabalhadores ainda não sacaram o abono salarial PIS/Pasep de 2026, e cerca de R$ 291 milhões seguem parados na Caixa Econômica Federal e no Banco do Brasil, segundo levantamento do Ministério do Trabalho e Emprego. O prazo para retirar o dinheiro termina em 30 de dezembro. Depois dessa data, o valor não sacado retorna ao Fundo de Amparo ao Trabalhador.",
   "O abono de 2026 é referente ao ano-base 2024 e vale de R$ 136 a R$ 1.621, conforme os meses trabalhados com carteira assinada naquele ano: cada mês equivale a um doze avos do salário mínimo. Quem trabalhou os 12 meses recebe o valor cheio, de R$ 1.621. Todos os lotes do calendário, organizado pelo mês de nascimento, já foram liberados, o último em agosto.",
   "Tem direito quem está inscrito no PIS ou no Pasep há pelo menos cinco anos, trabalhou com carteira assinada por no mínimo 30 dias em 2024 e recebeu, em média, até R$ 2.766 por mês naquele ano. Trabalhadores da iniciativa privada recebem o PIS pela Caixa; servidores públicos recebem o Pasep pelo Banco do Brasil.",
   "A consulta é gratuita e pode ser feita no aplicativo Carteira de Trabalho Digital, no portal gov.br ou pelo telefone 158. O valor aparece na consulta, junto com o banco responsável pelo pagamento. Quem tem direito e ainda não conferiu deve verificar a situação antes do fim do prazo, no dia 30."],
  fonte_nome="Ministério do Trabalho e Emprego (MTE)",
  fonte_url="https://zmoney.com.br/blog/abono-salarial-265-mil-prazo-30-dezembro-2026/"),
]

def esc(s): return H.escape(s, quote=True)

def imagem(a):
    src = BASE / "capas-raw-2135" / a["raw"]; dst = BASE / "images" / a["img"]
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
tpl = (BASE/"brasil-e-mundo/morre-cacique-raoni-94-anos-luto-oficial-tres-dias.html").read_text(encoding="utf-8")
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
    print("OK 7 matérias 21:35")

if __name__ == "__main__": main()
