#!/usr/bin/env python3
import html as H, json, re, subprocess
from pathlib import Path
from urllib.parse import quote
from PIL import Image
BASE = Path.home() / "workspace/portal-livresom"
"""Edição 23:35 Brasil e Mundo (7 matérias). Fora do feed AMESC."""
DATA_ISO = "2026-12-14T23:35:00-03:00"; HORA = "23:35"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello, exclusiva da sessão

ARTIGOS = [
 dict(slug="lula-anuncia-ministros-quarta-gleisi-bolsa-familia-pimenta-previdencia", cat="brasil", cat_label="Brasil",
  titulo="Lula anuncia novos ministros na quarta; Gleisi deve cuidar do Bolsa Família e Pimenta, da Previdência",
  subtitulo="Presidente volta do G20 em Miami e fecha a montagem do quarto mandato, que começa em janeiro; até agora, só Fazenda e Segurança Pública têm nomes confirmados oficialmente",
  raw="media-generation-bm2335-lula-ministros-0-21601bf3-ce85-46a4-83b5-33dc052e087d.webp",
  img="brasil-mundo-lula-ministros-20261214-2335.webp",
  alt="Mesa longa de reunião vazia no Palácio do Planalto ao entardecer, com bandeira do Brasil ao fundo",
  corpo=[
   "O presidente Luiz Inácio Lula da Silva deve anunciar nesta quarta-feira (16), ao voltar da cúpula do G20 em Miami, a nova leva de ministros do seu quarto mandato, que começa em janeiro de 2027. A montagem do primeiro escalão avançou nos últimos dias nas conversas com o PT e com partidos aliados, e os nomes mais encaminhados colocam a deputada Gleisi Hoffmann no Ministério do Desenvolvimento e Assistência Social, responsável pelo Bolsa Família, e o deputado Paulo Pimenta na Previdência Social.",
   "Gleisi, ex-ministra das Relações Institucionais e ex-presidente nacional do PT, chegou a ser cotada para a Secretaria de Comunicação, mas dirigentes petistas defenderam uma pasta de maior alcance popular para ela. Já Pimenta, que coordenou a bancada do PT na CPMI do INSS após o escândalo das fraudes em aposentadorias, assumiria a Previdência no lugar do PDT, que perde o único ministério que comandava.",
   "Outros nomes dados como encaminhados são os senadores Camilo Santana, para a Casa Civil, e Rui Costa, para Minas e Energia, o governador reeleito do Piauí, Rafael Fonteles, para a Educação, e o deputado Reginaldo Lopes para a Secretaria de Comunicação, no lugar de Sidônio Palmeira. A articulação política com o Congresso deve ficar com o MDB, algo que não acontecia desde o governo Dilma Rousseff, e o presidente do PSD, Gilberto Kassab, comandaria o Ministério das Cidades.",
   "Oficialmente, Lula confirmou até agora apenas dois nomes: Luiz Carlos Trabuco, para o Ministério da Fazenda, e o vice-presidente Geraldo Alckmin, para o novo Ministério da Segurança Pública. As conversas de montagem apontam para um governo com até 40 ministérios, o maior número desde a redemocratização, e as posses do presidente e dos novos ministros estão previstas para 5 de janeiro de 2027."],
  fonte_nome="Times Brasil (CNBC)",
  fonte_url="https://timesbrasil.com.br/brasil/lula-monta-cozinha-do-planalto-mdb-volta-ao-nucleo-do-governo-e-kassab-fica-com-cidades/"),
 dict(slug="mp-proibicao-bets-comissao-nao-instalada-prazo-4-marco", cat="brasil", cat_label="Brasil",
  titulo="Proibição das bets segue valendo, mas Congresso nem instalou a comissão que decide o futuro da medida",
  subtitulo="Medida provisória que baniu apostas de quota fixa em setembro perde a validade em 4 de março se não for votada; Alckmin pediu aceleração e governo negocia com a Câmara",
  raw="media-generation-bm2335-mp-bets-0-bbbfd1fb-0a74-411b-af42-2bf7e9e7c1d7.webp",
  img="brasil-mundo-mp-bets-20261214-2335.webp",
  alt="Celular desligado ao lado de fichas de cassino sobre mesa escura, com bola de futebol desfocada ao fundo",
  corpo=[
   "A proibição das bets no Brasil continua valendo, mas o futuro dela está travado no Congresso. A Medida Provisória 1.394/2026, assinada pelo presidente Lula em 25 de setembro, baniu as apostas de quota fixa no país, incluindo apostas esportivas e jogos on-line, além da publicidade e dos patrocínios do setor. Mais de dois meses depois, a comissão mista de deputados e senadores que deveria analisar o texto ainda não foi instalada.",
   "A comissão foi designada em 30 de setembro e já tem 42 dos 52 integrantes confirmados, mas nunca se reuniu, não escolheu presidente nem relator e, sem isso, a medida não avança para votação na Câmara e no Senado. Cabe ao presidente do Congresso, Davi Alcolumbre, instalar o colegiado. O governo negocia com o presidente da Câmara, Hugo Motta, para acelerar o processo, e o vice-presidente Geraldo Alckmin pediu publicamente, em reunião no dia 10 de dezembro, que a comissão seja instalada para ratificar a proibição.",
   "O prazo é curto. Alcolumbre prorrogou a medida por 60 dias em novembro, e ela perde a validade em 4 de março de 2027 se o Congresso não votar. Como o recesso parlamentar vai de 23 de dezembro a 1º de fevereiro e o ano legislativo termina em 22 de dezembro, com o Orçamento de 2027 na frente da fila, a análise deve ficar mesmo para o início do próximo ano, com pouco mais de um mês para decidir.",
   "Se a medida cair sem votação, a proibição perde o efeito e o setor pode voltar ao marco regulatório que vigorava desde janeiro de 2025, quando as bets operavam de forma legalizada no país. Enquanto isso, nenhum site de apostas de quota fixa tem autorização para operar no Brasil, e seguem valendo os mecanismos de bloqueio de sites, aplicativos e transações financeiras ligados à atividade."],
  fonte_nome="Focus GN, com informações do Estadão e do Poder360",
  fonte_url="https://focusgn.com/latinoamerica/brasil-alckmin-prohibicion-apuestas-online"),
 dict(slug="orcamento-2027-receita-151-bilhoes-cide-digital-bancos", cat="economia", cat_label="Economia",
  titulo="Orçamento de 2027 ganha R$ 15,1 bilhões em receita com imposto sobre big techs e bancos",
  subtitulo="Comissão do Congresso aprovou a revisão nesta segunda-feira; Cide-Digital de 5% responde por R$ 7 bilhões e CSLL dos bancos sobe de 20% para 25%",
  raw="media-generation-bm2335-orcamento-2027-0-dc511a2a-ce8a-4bc2-bfa0-7184674e42ea.webp",
  img="brasil-mundo-orcamento-2027-20261214-2335.webp",
  alt="Bancada de comissão do Congresso Nacional com microfones, com as cúpulas do Congresso ao fundo",
  corpo=[
   "A Comissão Mista de Orçamento do Congresso aprovou nesta segunda-feira (14) uma revisão que acrescenta R$ 15,1 bilhões à previsão de receitas do Orçamento de 2027. O reforço vem das medidas do pacote de ajuste fiscal aprovado pelo Congresso na semana passada. O relatório, do deputado Neto Carletto, agora será incorporado ao parecer final pelo relator-geral do Orçamento, senador Eduardo Braga, e a expectativa é que o texto completo seja votado até sexta-feira.",
   "A maior parte do dinheiro vem da nova Cide-Digital, contribuição de 5% sobre a receita bruta das grandes empresas de tecnologia que prestam serviços digitais no Brasil, como publicidade on-line, intermediação por plataformas e exploração de dados de usuários. A estimativa é de R$ 7 bilhões em 2027. Em seguida vêm o aumento da CSLL dos bancos, de 20% para 25%, com previsão de R$ 4 bilhões, a tributação de investimentos hoje isentos, como LCI, LCA e fundos imobiliários, com R$ 2,5 bilhões, e mudanças no Sistema S, com R$ 1,5 bilhão.",
   "O valor aprovado ficou abaixo dos R$ 22 bilhões que o governo projetava arrecadar com o pacote. Somada à revisão anterior, de novembro, a previsão de receitas de 2027 já acumula um acréscimo de R$ 52,2 bilhões em relação à proposta original, com ganho líquido estimado de R$ 31,5 bilhões para a União, descontados os repasses obrigatórios a estados e municípios. Nas contas preliminares do governo, o superávit primário efetivo projetado para 2027 sobe de R$ 18,6 bilhões para mais de R$ 30 bilhões.",
   "As novas cobranças não começam de imediato. O projeto de lei do pacote ainda aguarda a sanção do presidente Lula, e tanto a Cide-Digital quanto o aumento da CSLL dos bancos só podem entrar em vigor 90 dias depois da publicação da lei. Ou seja, o efeito prático sobre o caixa do governo e sobre os preços dos serviços digitais aparece ao longo de 2027."],
  fonte_nome="Agência Brasil e UOL Economia",
  fonte_url="https://economia.uol.com.br/colunas/jessica-sant-ana/2026/12/14/orcamento-de-2027-ganha-r-151-bilhoes-em-receita-apos-pacote-fiscal.htm"),
 dict(slug="paraguai-enchentes-243-mil-familias-rio-acima-recorde-historico", cat="mundo", cat_label="Mundo",
  titulo="Enchentes no Paraguai atingem 24,3 mil famílias e rio passa do recorde histórico em Assunção",
  subtitulo="Cerca de 120 mil pessoas foram afetadas pela cheia do rio Paraguai e pelas chuvas do El Niño; governo declarou emergência por 30 dias e previsão é de chuva forte até fevereiro",
  raw="media-generation-bm2335-paraguai-enchente-0-58f93919-8fe8-46fc-8c02-e755856eec56.webp",
  img="brasil-mundo-paraguai-enchente-20261214-2335.webp",
  alt="Famílias de costas atravessando rua alagada com colchões e sacolas em direção a um caminhão",
  corpo=[
   "As enchentes no Paraguai já atingem 24.300 famílias em todo o país, cerca de 120 mil pessoas, segundo a Secretaria de Emergência Nacional. Só em Assunção, mais de 6 mil famílias foram deslocadas pela cheia do rio Paraguai, em torno de 30 mil pessoas, muitas delas abrigadas em 81 espaços temporários montados pela prefeitura e pelas Forças Armadas. O governo do presidente Pedro Alliana declarou emergência por 30 dias na capital e em sete departamentos.",
   "O rio Paraguai chegou a 6,83 metros em Assunção nesta segunda-feira (14), acima dos 6,72 metros registrados nas cheias históricas de 1982 e 1983, e continua subindo em ritmo médio de 20 centímetros por dia. As inundações são resultado do transbordamento do rio e das fortes chuvas associadas ao fenômeno El Niño. A previsão dos organismos internacionais é de 90% de probabilidade de o El Niño seguir muito forte até fevereiro, com chuvas intensas pelo menos até março.",
   "O desastre começou com um temporal na terça-feira passada, com ventos acima de 100 quilômetros por hora, que deixou ao menos 14 mortos, entre eles um cidadão argentino, derrubou cerca de 2 mil árvores em Assunção e deixou centenas de milhares de pessoas sem luz e sem água. Fora da capital, os departamentos mais atingidos são Presidente Hayes, com 3.500 famílias afetadas, Concepción, com mais de 3 mil, e Central, Amambay e Paraguarí, com 2.500 famílias cada um. Em Nanawa, no Baixo Chaco, mais de 80% da população teve de sair da área urbana, e Puerto Pinasco está isolada, sem ligação por terra.",
   "A ajuda já distribuiu mais de 620 toneladas de alimentos não perecíveis, e uma cooperação dos Emirados Árabes Unidos enviou 200 mil chapas de zinco e 12 mil colchões para as famílias desabrigadas. O ministro da Secretaria de Emergência Nacional, Arsenio Zárate, advertiu que a situação do rio segue preocupante e que o trabalho agora é reduzir ao máximo o impacto sobre quem perdeu a casa."],
  fonte_nome="Agencia IP (Medios del Estado do Paraguai) e UOL Notícias",
  fonte_url="https://mediosdelestado.gov.py/ip/2026/12/14/gobierno-coordina-asistencia-para-mas-de-24-000-familias-afectadas-por-la-emergencia-climatica/"),
 dict(slug="ebola-congo-13-mil-casos-oms-pede-tregua-seis-meses", cat="mundo", cat_label="Mundo",
  titulo="Ebola no Congo passa de 13 mil casos e OMS pede trégua de seis meses para conter a epidemia",
  subtitulo="Doença já matou mais de 6.300 pessoas em oito províncias e é causada por vírus sem vacina aprovada; violência no leste do país impede o trabalho das equipes de saúde",
  raw="media-generation-bm2335-ebola-congo-0-9ada212d-40cb-47b3-9662-7c652abdab77.webp",
  img="brasil-mundo-ebola-congo-20261214-2335.webp",
  alt="Profissional de saúde de costas, com roupa de proteção branca, entrando em tenda de centro de tratamento",
  corpo=[
   "A epidemia de ebola na República Democrática do Congo já passou de 13 mil casos confirmados e de 6.300 mortes desde maio, segundo a Organização Mundial da Saúde. É o surto mais grave e extenso da história do país. O diretor-geral da OMS, Tedros Adhanom Ghebreyesus, pediu ao Conselho de Segurança da ONU uma trégua de pelo menos seis meses nas regiões afetadas para que as equipes de saúde consigam trabalhar e conter o vírus.",
   "O surto é causado pelo vírus Bundibugyo, uma espécie rara de ebola para a qual ainda não existe vacina nem tratamento aprovados. A doença atingiu oito das 26 províncias congolesas, no nordeste do país. Nas quatro províncias sem violência, a transmissão foi interrompida. Nas outras quatro, onde os combates continuam, o vírus segue se espalhando, porque as equipes não conseguem chegar às comunidades para testar, tratar e acompanhar os contatos dos doentes.",
   "A insegurança virou o maior obstáculo ao controle da epidemia. A OMS verificou 119 ataques contra profissionais e instalações de saúde desde maio. No caso mais recente, dois jovens foram mortos enquanto transportavam suprimentos para um centro de tratamento de ebola no leste do país. Cerca de 60% das mortes acontecem fora dos centros de tratamento, sinal de que muita gente doente não está sendo alcançada.",
   "Nem tudo é retrocesso: a capacidade de testagem e de tratamento foi ampliada, testes de vacinas contra o vírus Bundibugyo avançam e cerca de 3.600 pessoas já se recuperaram da doença. A OMS mantém a epidemia como emergência de saúde pública de importância internacional e resume o pedido feito à ONU em uma frase: o melhor tratamento, agora, é a paz."],
  fonte_nome="Organização Mundial da Saúde (OMS) e UOL Notícias",
  fonte_url="https://www.who.int/news-room/speeches/item/who-director-general-s-opening-remarks-at-the-member-state-briefing-on-ebola-outbreak-in-the-democratic-republic-of-the-congo-11-december-2026"),
 dict(slug="trump-xi-divergem-tarifas-g20-tregua-vence-10-janeiro", cat="mundo", cat_label="Mundo",
  titulo="Trump e Xi divergem sobre tarifas no G20 e deixam trégua comercial para o jantar de terça-feira",
  subtitulo="Presidentes dos Estados Unidos e da China se encontram pela quarta vez no ano em Miami; pausa nas tarifas vence em 10 de janeiro e Washington diz que vai prorrogar, sem fechar os termos",
  raw="media-generation-bm2335-trump-xi-g20-0-f9bd87c7-915f-4e07-802d-5cfb81a36e50.webp",
  img="brasil-mundo-trump-xi-g20-20261214-2335.webp",
  alt="Mesa de jantar diplomático posta em resort na Flórida, com bandeiras dos Estados Unidos e da China ao fundo",
  corpo=[
   "Os presidentes dos Estados Unidos, Donald Trump, e da China, Xi Jinping, divergiram publicamente sobre tarifas nesta segunda-feira (14), na abertura da cúpula do G20 em Miami. Trump exaltou sua campanha de tarifas como motor de investimentos e crescimento nos Estados Unidos. Logo em seguida, Xi respondeu que o protecionismo não protege nem cria indústrias ou empregos e que o comércio sem restrições é fundamental para uma economia global saudável.",
   "Os dois voltam a se encontrar nesta terça-feira (15), em um jantar privado ao fim da cúpula, no resort de Trump em Doral, perto de Miami. Será o quarto encontro presencial entre eles neste ano. O tema central da conversa é a prorrogação da trégua comercial entre os dois países, que vence em 10 de janeiro de 2027. A pausa, acertada depois da guerra tarifária de 2025, limitou as tarifas americanas sobre produtos chineses a cerca de 20% e restaurou parte dos fluxos de terras raras da China, suspensos durante a escalada de retaliações.",
   "Trump afirmou publicamente que a trégua será prorrogada, mas prazo e termos ainda não foram fechados, e autoridades americanas dizem não esperar grandes anúncios no jantar, apenas uma conversa de alto nível sobre o acordo em vigor. Trump também mencionou uma possível negociação para vender petróleo bruto americano à China, para refino nas refinarias chinesas, sem detalhar onde os produtos seriam comercializados.",
   "O desfecho interessa diretamente ao Brasil. A tarifa de 25% imposta pelos Estados Unidos sobre produtos brasileiros segue em vigor desde julho, e uma nova rodada de tarifas americanas contra a China e outras economias, proposta em novembro por excesso de capacidade produtiva, continua em consulta pública. Se a trégua entre Washington e Pequim ruir em janeiro, as duas maiores economias do mundo podem voltar a tarifas muito altas uma contra a outra, com efeito sobre preços, câmbio e comércio em todo o planeta."],
  fonte_nome="Reuters",
  fonte_url="https://www.reuters.com/pt/economia/C5T47SW7VJNIJLZ3OHD7S6ZJIE-2026-12-14/"),
 dict(slug="uniao-europeia-sancoes-crime-organizado-bens-congelados", cat="mundo", cat_label="Mundo",
  titulo="União Europeia cria sanções contra crime organizado e poderá congelar bens de traficantes",
  subtitulo="Novo regime aprovado nesta segunda-feira mira tráfico de pessoas, contrabando de migrantes e tráfico de drogas e armas vindos de fora do bloco; ninguém foi listado ainda",
  raw="media-generation-bm2335-ue-sancoes-0-d3b66588-5219-45cd-8b37-7499d307d17c.webp",
  img="brasil-mundo-ue-sancoes-20261214-2335.webp",
  alt="Fileira de bandeiras azuis da União Europeia em frente a prédio oficial em Bruxelas ao entardecer",
  corpo=[
   "A União Europeia aprovou nesta segunda-feira (14) um novo regime de sanções voltado ao crime organizado transnacional. Pela primeira vez, o bloco poderá congelar bens e proibir a entrada de pessoas e empresas envolvidas em tráfico de pessoas, contrabando de migrantes e produção e tráfico ilícitos de drogas e armas, quando essas atividades partirem de fora da União Europeia e representarem ameaça grave à segurança dos países-membros.",
   "As medidas previstas são o congelamento de fundos de pessoas e empresas listadas, a proibição de viagem para a União Europeia e o veto a que qualquer pessoa ou empresa dentro do bloco disponibilize dinheiro ou recursos econômicos aos sancionados, direta ou indiretamente. O regime vale por 36 meses e ficará sob revisão constante. Por enquanto, nenhum nome foi incluído na lista: o Conselho criou a ferramenta, e os alvos serão definidos depois, caso a caso.",
   "A alta representante de Política Externa do bloco, Kaja Kallas, que presidiu a reunião dos ministros, afirmou que o novo regime permitirá impor congelamentos de bens e proibições de viagem a indivíduos e empresas envolvidos nessas atividades ilegais. A decisão vem depois de os líderes europeus classificarem o crime grave e organizado como uma das principais ameaças aos cidadãos e à segurança dos países-membros.",
   "Na prática, a União Europeia passa a tratar redes criminosas internacionais com o mesmo instrumento que usa contra governos e oligarcas em crises de política externa. Para organizações que lucram com rotas de drogas, armas e pessoas em direção à Europa, incluindo grupos que operam a partir da América Latina, o risco novo é perder acesso a contas, bens e viagens no bloco europeu."],
  fonte_nome="Conselho da União Europeia",
  fonte_url="https://consilium.eu:443/en/press/press-releases/2026/12/14/council-establishes-new-sanctions-regime-to-combat-human-trafficking-migrant-smuggling-drug-trafficking-and-other-actions-originating-outside-the-eu-that-pose-a-security-threat-to-the-eu/"),
]

def esc(s): return H.escape(s, quote=True)

def imagem(a):
    src = BASE / "capas-raw-2335" / a["raw"]; dst = BASE / "images" / a["img"]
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
tpl = (BASE/"brasil-e-mundo/stf-maioria-veta-delegados-militares-gabinetes-mendonca-vista.html").read_text(encoding="utf-8")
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
    print("OK 7 matérias 23:35")

if __name__ == "__main__": main()
