#!/usr/bin/env python3
"""Edição 22:35 Brasil e Mundo (7 matérias). Fora do feed AMESC."""
import html as H, json, re, subprocess
from pathlib import Path
from urllib.parse import quote
from PIL import Image

BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-14T22:35:00-03:00"; HORA = "22:35"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello, exclusiva da sessão

ARTIGOS = [
 dict(slug="stf-maioria-veta-delegados-militares-gabinetes-mendonca-vista", cat="brasil", cat_label="Brasil",
  titulo="STF forma maioria para vetar delegados e militares em gabinetes; Mendonça pede vista e trava decisão",
  subtitulo="Placar está em 6 a 1 pela proibição proposta por Gilmar Mendes, mas o pedido de vista pode adiar o desfecho para abril de 2027, depois do recesso do Judiciário",
  raw="media-generation-bm2235-stf-delegados-0-aa2fc86b-0c01-4984-b3c3-3a51cf55ec8b.webp",
  img="brasil-mundo-stf-delegados-20261214-2235.webp",
  alt="Plenário de tribunal superior vazio ao entardecer, com cadeiras em semicírculo e bandeira do Brasil ao fundo",
  corpo=[
   "O Supremo Tribunal Federal formou maioria, nesta segunda-feira (14), para proibir que delegados da Polícia Federal, policiais e militares atuem nos gabinetes dos ministros como servidores cedidos. O placar chegou a 6 votos a 1 a favor da proposta do ministro Gilmar Mendes, mas o julgamento foi interrompido por um pedido de vista do ministro André Mendonça, e a decisão definitiva ficou para depois do recesso do Judiciário.",
   "Votaram pela proibição o presidente da Corte, Edson Fachin, relator do caso, e os ministros Alexandre de Moraes, Cristiano Zanin, Dias Toffoli, Flávio Dino e o próprio Gilmar Mendes. Luiz Fux foi o único voto divergente até aqui e fez críticas à condução do julgamento, afirmando ter sido pego de surpresa com a pauta. A análise é administrativa, em plenário virtual.",
   "A proposta, apresentada por Gilmar Mendes em setembro, veda a nomeação ou a designação de militares das Forças Armadas e de integrantes das carreiras policiais para cargos em comissão ou funções comissionadas no STF, mesmo que estejam licenciados ou cedidos, exceto para funções de segurança. Para Fachin, a livre nomeação prevista na Constituição não impede o tribunal de fixar critérios objetivos no regimento interno.",
   "Mendonça pediu vista logo no início do julgamento, argumentando que a proposta não teve parecer prévio da Comissão de Regimento e que nenhum documento explica por que a norma seria necessária. O prazo de vista é de até 90 dias, sem contar o recesso, o que pode empurrar a retomada para abril de 2027. Hoje, quatro delegados da Polícia Federal atuam cedidos ao Supremo em funções processuais, três deles no gabinete de Mendonça e um no de Moraes, segundo o Portal da Transparência."],
  fonte_nome="UOL Notícias e SBT News",
  fonte_url="https://noticias.uol.com.br/politica/ultimas-noticias/2026/12/14/stf-julga-proposta-que-veta-delegados-da-pf-em-gabinetes-de-ministros.ghtm"),
 dict(slug="salario-minimo-2027-1743-reais-reajuste-753-por-cento", cat="economia", cat_label="Economia",
  titulo="Salário mínimo de 2027 deve subir para R$ 1.743, com reajuste de 7,53%",
  subtitulo="Conta fechou com o INPC de 4,89% até novembro e o ganho real de 2,5% do PIB de 2025; novo piso vale a partir de 1º de janeiro e mexe com INSS, BPC, seguro-desemprego e abono",
  raw="media-generation-bm2235-salario-minimo-0-6582b42a-2e16-4d75-8cd3-091278bd6070.webp",
  img="brasil-mundo-salario-minimo-20261214-2235.webp",
  alt="Mãos de trabalhador contando cédulas de real sobre mesa de cozinha, com cesta de alimentos ao fundo",
  corpo=[
   "O salário mínimo de 2027 deve passar dos atuais R$ 1.621 para R$ 1.743 a partir de 1º de janeiro, um reajuste de R$ 122, equivalente a 7,53%. A conta fechou depois que o Instituto Brasileiro de Geografia e Estatística, o IBGE, divulgou na sexta-feira (11) o Índice Nacional de Preços ao Consumidor, o INPC, acumulado em 4,89% nos 12 meses encerrados em novembro. Falta apenas o decreto presidencial, publicado tradicionalmente no fim de dezembro, para oficializar o valor.",
   "Pela política de valorização do salário mínimo, o reajuste soma duas partes: a reposição da inflação pelo INPC até novembro e o ganho real dado pelo crescimento do Produto Interno Bruto de dois anos antes. O PIB de 2025 foi revisado pelo IBGE para 2,5%, que é também o teto de ganho real previsto no arcabouço fiscal. Aplicando os dois índices sobre os R$ 1.621 atuais, o resultado é R$ 1.742,77, arredondado para R$ 1.743. O valor fica R$ 2 acima dos R$ 1.741 estimados no projeto do Orçamento enviado em agosto.",
   "O novo piso mexe diretamente com o bolso de milhões de brasileiros. Aposentadorias e pensões do INSS pagas no piso, o Benefício de Prestação Continuada, o BPC, a parcela mínima do seguro-desemprego e o abono salarial do PIS/Pasep acompanham o salário mínimo e sobem junto, para R$ 1.743. No seguro-desemprego, quem recebe o piso passará a ter parcelas de R$ 1.743, totalizando R$ 5.229 em três parcelas e R$ 8.715 em cinco.",
   "Nem todo reajuste, porém, segue os 7,53%. Benefícios do INSS acima do piso são corrigidos apenas pela inflação acumulada no ano, índice que só fecha com o INPC de dezembro, a ser divulgado em janeiro. As faixas e o teto do seguro-desemprego também são reajustados pelo INPC e só serão conhecidos na portaria do Ministério do Trabalho, em janeiro."],
  fonte_nome="IBGE e Gazeta Mercantil",
  fonte_url="https://gazetamercantil.com/salario-minimo-2027"),
 dict(slug="supersalarios-projeto-lula-adiado-sem-prazo-congresso", cat="brasil", cat_label="Brasil",
  titulo="Projeto contra supersalários é adiado e fica sem prazo para chegar ao Congresso",
  subtitulo="Lula havia prometido enviar a proposta nesta segunda-feira, mas o governo recuou para articular com Câmara e Senado; teto do funcionalismo é de R$ 46.366,19 e penduricalhos custaram R$ 24,3 bilhões em 2025",
  raw="media-generation-bm2235-supersalarios-0-fee3b7df-6043-4a2b-8bba-200ed3ab0486.webp",
  img="brasil-mundo-supersalarios-20261214-2235.webp",
  alt="Congresso Nacional em Brasília ao anoitecer, com as cúpulas iluminadas sob céu azul profundo",
  corpo=[
   "O governo adiou o envio ao Congresso Nacional do projeto de lei de combate aos supersalários no funcionalismo público, que o presidente Luiz Inácio Lula da Silva havia prometido para esta segunda-feira (14). A proposta, anunciada por Lula no sábado (12) em transmissão ao vivo ao lado do deputado André Janones e reforçada pelo ministro da Fazenda, Dario Durigan, segue em fase de articulação política e está sem prazo para ser encaminhada ao Legislativo.",
   "O tema foi discutido na noite desta segunda-feira em reunião entre o presidente em exercício, Geraldo Alckmin, e os presidentes da Câmara, Hugo Motta, e do Senado, Davi Alcolumbre. Segundo Alcolumbre, o combate aos supersalários está entre as prioridades do governo. Durigan afirmou que a elaboração da proposta antecede o anúncio de Lula e deixou aberta a possibilidade de avançar nas negociações com o Legislativo antes do envio formal.",
   "O alvo do projeto são os chamados penduricalhos: benefícios, gratificações e verbas indenizatórias que permitem a servidores receber acima do teto constitucional, hoje fixado em R$ 46.366,19 por mês, valor do salário dos ministros do Supremo Tribunal Federal. Estimativas de entidades da sociedade civil apontam que os pagamentos acima do teto custaram R$ 24,3 bilhões em 2025, e a equipe econômica trabalha com economia anual entre R$ 2 bilhões e R$ 3 bilhões com a regulamentação.",
   "A regulamentação já tem prazo correndo: a lei complementar do pacote de ajuste fiscal, sancionada em 24 de novembro, estabeleceu até 60 dias para o Congresso aprovar a regra que define quais pagamentos podem ficar fora do teto. Enquanto isso, valem as regras provisórias fixadas pelo STF em março para magistratura e Ministério Público, que autorizam parcelas adicionais de até 70% do teto, elevando a remuneração mensal a R$ 78.822,52. Na última semana antes do recesso, as prioridades do Congresso são os vetos presidenciais e a Lei de Diretrizes Orçamentárias."],
  fonte_nome="Times Brasil (CNBC)",
  fonte_url="https://timesbrasil.com.br/brasil/projeto-contra-supersalarios-segue-sem-prazo-para-ir-ao-congresso/"),
 dict(slug="israel-comissao-inquerito-7-outubro-eisenkot-hamas-18-meses", cat="mundo", cat_label="Mundo",
  titulo="Novo governo de Israel abre inquérito sobre o 7 de Outubro e promete desarmar o Hamas em 18 meses",
  subtitulo="Primeiro-ministro Gadi Eisenkot lançou a comissão estatal que Netanyahu bloqueou por anos; ataques em Gaza continuam e mataram 24 pessoas desde sexta-feira, segundo autoridades de saúde locais",
  raw="media-generation-bm2235-israel-inquerito-0-b6014df9-2171-4709-9f85-2eb37cf1b45d.webp",
  img="brasil-mundo-israel-inquerito-20261214-2235.webp",
  alt="Sala de reunião de governo vazia com mesa oval e microfones, bandeira de Israel ao fundo",
  corpo=[
   "O novo governo de Israel decidiu nesta segunda-feira (14) criar uma comissão estatal de inquérito para investigar as falhas que permitiram o ataque do Hamas de 7 de outubro de 2023, no qual mais de 1.100 pessoas morreram e mais de 200 israelenses foram levados como reféns para Gaza. A medida, promessa central da campanha eleitoral de outubro, foi bloqueada durante anos pelo ex-primeiro-ministro Benjamin Netanyahu.",
   "Na primeira reunião completa do gabinete, o primeiro-ministro Gadi Eisenkot, ex-chefe das Forças Armadas que assumiu o cargo na quinta-feira após vencer a votação de confiança por 58 a 50, afirmou que a decisão chega muito tarde e que a comissão, a maior do tipo na história de Israel, deve restaurar a confiança pública no governo. O mandato detalhado ainda precisa ser aprovado pelo presidente da Suprema Corte. Eisenkot também reafirmou o compromisso de que, em um ano e meio, o Hamas estará destruído ou desarmado, dentro do plano de 20 pontos para Gaza proposto pelos Estados Unidos.",
   "A mudança de governo não interrompeu os ataques israelenses em Gaza. Segundo o ministério da Saúde local, controlado pelo Hamas, mais de 1.700 palestinos foram mortos no território desde o cessar-fogo declarado em outubro do ano passado, e os ataques desde sexta-feira mataram 24 pessoas, incluindo duas meninas de seis e sete anos, provocando condenação de países de maioria muçulmana nesta segunda-feira. A guerra já deixou mais de 75 mil mortos em Gaza.",
   "Nos primeiros dias, o governo Eisenkot também restaurou as detenções administrativas contra colonos judeus violentos na Cisjordânia ocupada e anunciou, pelo chanceler Yair Lapid, a retomada das relações diplomáticas plenas com Irlanda e Espanha. Lapid chamou o sofrimento dos civis em Gaza de tragédia humana, mas descartou um Estado palestino. A coalizão de Eisenkot é minoritária e considerada frágil, enquanto Netanyahu tenta derrubá-la."],
  fonte_nome="The Wall Street Journal e The Times",
  fonte_url="https://www.wsj.com/world/middle-east/israels-new-government-moves-quickly-to-break-with-netanyahu-9b05576c"),
 dict(slug="india-explosao-mina-carvao-50-trabalhadores-presos-resgate", cat="mundo", cat_label="Mundo",
  titulo="Explosão em mina de carvão na Índia deixa mais de 50 trabalhadores presos sob a terra",
  subtitulo="Socorristas lutam contra monóxido de carbono acima dos limites de segurança para avançar na mina Chinakuri, em Bengala Ocidental; ao menos um trabalhador morreu e não há contato com os presos",
  raw="media-generation-bm2235-india-mina-0-137f4905-56a5-4f9c-b919-ebf6ba512976.webp",
  img="brasil-mundo-india-mina-20261214-2235.webp",
  alt="Socorristas de costas com capacetes e lanternas diante da entrada escura de mina de carvão com fumaça",
  corpo=[
   "Equipes de resgate lutavam nesta segunda-feira (14) para alcançar ao menos 50 trabalhadores presos no fundo de uma mina de carvão no leste da Índia, depois de uma explosão na noite de domingo (13). Ao menos um trabalhador morreu e quatro ficaram feridos na mina Chinakuri nº 3, no estado de Bengala Ocidental, operada por uma empresa privada para a estatal Eastern Coalfields, subsidiária da Coal India, a maior mineradora de carvão do mundo.",
   "O principal obstáculo é o gás. A concentração de monóxido de carbono dentro da mina ultrapassou os limites de segurança, e os socorristas só conseguiram avançar até o nível 13 dos 32 da mina, enquanto os trabalhadores estariam entre os níveis 26 e 27, segundo fontes da operação. Ainda não houve contato com os presos, e não foi possível fornecer oxigênio a eles. A ventilação foi restaurada até o nível 16, e as equipes tentam estendê-la para descer mais.",
   "A explosão ocorreu por volta das 19h de domingo, pouco depois de os trabalhadores descerem para o segundo turno. As primeiras apurações apontam acúmulo de metano, gás altamente inflamável presente em minas de carvão, como causa provável. Os números ainda divergem: a empresa fala em cerca de 50 presos, enquanto o chefe de governo de Bengala Ocidental, Suvendu Adhikari, afirmou que 57 pessoas seguem presas e estimou de 10 a 14 horas para os socorristas chegarem até elas.",
   "A operação mobiliza equipes da força nacional de resposta a desastres e do estado, e a Força Aérea indiana enviou um avião para transportar uma equipe especializada de resgate em minas. Dois funcionários da empresa operadora foram presos por negligência, segundo autoridades locais. Do lado de fora, centenas de familiares aguardam notícias, e houve confronto com a polícia diante do local."],
  fonte_nome="Reuters",
  fonte_url="https://kwsn.com/2026/12/14/one-dead-50-feared-trapped-after-coal-mine-explosion-in-eastern-india/"),
 dict(slug="colombia-ataque-padilla-14-mortos-119-massacre-ano", cat="mundo", cat_label="Mundo",
  titulo="Homens armados invadem casa e matam ao menos 14 pessoas no sudoeste da Colômbia",
  subtitulo="Ataque em Padilla, no departamento de Cauca, é o 119º massacre do ano no país; nenhum grupo assumiu a autoria e presidente ordenou investigação",
  raw="media-generation-bm2235-colombia-padilla-0-6a186948-8507-4079-bfb3-4829af03635b.webp",
  img="brasil-mundo-colombia-padilla-20261214-2235.webp",
  alt="Casa rural simples cercada por fita de isolamento policial amarela, com montanhas verdes ao fundo",
  corpo=[
   "Homens armados invadiram uma casa no sudoeste da Colômbia e abriram fogo contra um grupo de pessoas reunidas no local, matando ao menos 14 e ferindo outras sete. O ataque aconteceu na noite de domingo (13) em Yarumales, área rural do município agrícola de Padilla, no departamento de Cauca, segundo autoridades colombianas. O presidente Abelardo de la Espriella anunciou inicialmente 13 mortos na manhã desta segunda-feira (14), e o governador de Cauca, Octavio Guzmán, atualizou o número para 14.",
   "De acordo com o vice-prefeito de Padilla, Cristóbal Lasso, jovens estavam reunidos em uma festa na casa quando os atiradores chegaram em duas caminhonetes. Doze pessoas morreram no local e outra a caminho do hospital, segundo os primeiros relatos. Nenhum grupo armado assumiu a autoria, e o presidente ordenou uma investigação para identificar e prender os responsáveis.",
   "Padilla fica em uma região onde gangues do tráfico e o grupo rebelde FARC-EMC, dissidência das antigas Farc que rejeitou o acordo de paz de 2016, disputam rotas de tráfico de drogas e esquemas de extorsão. O Instituto de Estudos para o Desenvolvimento e a Paz contou o ataque como o 119º massacre registrado na Colômbia neste ano, o 38º desde que De la Espriella assumiu o governo, em 7 de agosto.",
   "O massacre é o mais recente de uma onda de ataques no país. No domingo, dois ataques com drones mataram seis soldados e feriram nove no norte da Colômbia, perto da fronteira com a Venezuela. Nenhum grupo assumiu a autoria dos ataques recentes, que desafiam a ofensiva do governo contra os grupos armados."],
  fonte_nome="Associated Press e Reuters",
  fonte_url="https://www.reuters.com/world/americas/least-13-killed-seven-injured-southwest-colombia-attack-2026-12-14/"),
 dict(slug="meta-instagram-facebook-whatsapp-fora-do-ar-nao-foi-ciberataque", cat="mundo", cat_label="Mundo",
  titulo="Instagram, Facebook e WhatsApp saem do ar no mundo todo; Meta diz que não foi ciberataque",
  subtitulo="Pane na madrugada de domingo para segunda gerou mais de 34 mil relatos só no Instagram nos Estados Unidos; empresa atribui falha a problema técnico interno e diz que serviço foi restabelecido",
  raw="media-generation-bm2235-meta-fora-do-ar-0-4a58b016-b1be-4818-9a85-51f9e9a86e0d.webp",
  img="brasil-mundo-meta-fora-do-ar-20261214-2235.webp",
  alt="Pessoa de costas segurando celular com tela de carregamento travada, cercada por outras pessoas olhando celulares à noite",
  corpo=[
   "Instagram, Facebook e WhatsApp ficaram fora do ar para usuários em várias partes do mundo na madrugada de domingo (13) para segunda-feira (14). Os relatos de problema começaram a subir antes das 23h de domingo no horário da costa leste dos Estados Unidos e, no pico, passaram de 34 mil só para o Instagram, além de cerca de 8 mil para o Facebook e 3 mil para o WhatsApp, segundo o site de monitoramento Downdetector. Os registros caíram por volta das 2h da madrugada.",
   "A Meta afirmou que a pane não foi um ciberataque. O vice-presidente de comunicação da empresa, Andy Stone, escreveu na manhã desta segunda-feira que um problema técnico em um sistema interno interrompeu alguns serviços, que a questão foi resolvida o mais rápido possível e pediu desculpas pelo inconveniente. A empresa não informou qual sistema falhou nem quanto tempo durou a interrupção.",
   "Durante a falha, muitos usuários não conseguiam enviar mensagens, fotos e áudios no WhatsApp nem atualizar o feed do Instagram. A página de status da Meta registrou interrupções altas também em ferramentas de empresas, como a plataforma de negócios do WhatsApp, o Gerenciador de Anúncios e a API de marketing, depois marcadas como resolvidas.",
   "A pane aconteceu poucas horas depois de uma grande interrupção no serviço de nuvem Azure, da Microsoft, e dias depois de uma falha no ChatGPT, o que alimentou especulações nas redes sociais sobre ataques coordenados. A Meta, porém, foi categórica ao negar ciberataque, e os relatos de problema voltaram aos níveis normais ainda na manhã de segunda-feira."],
  fonte_nome="USA Today, com Downdetector",
  fonte_url="https://www.usatoday.com/story/tech/news/2026/12/14/instagram-facebook-down-meta-outage-no-cyberattack/93227874007/"),
]

def esc(s): return H.escape(s, quote=True)

def imagem(a):
    src = BASE / "capas-raw-2235" / a["raw"]; dst = BASE / "images" / a["img"]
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
    print("OK 7 matérias 22:35")

if __name__ == "__main__": main()
