#!/usr/bin/env python3
"""Horóscopo do dia do Portal LivreSom — céu real, signo com personalidade.

Padrão de qualidade (ordens do Maikon, 19/12/2026 15:36, 15:49 e 15:50):
- Nada de frase genérica intercambiável: as posições são calculadas por
  efeméride (elementos keplerianos JPL + fórmula lunar) para o dia,
  conferidas em fontes reais de horóscopo do dia como referência do céu
  (nunca cópia de texto), e cada
  texto nasce dos trânsitos nas casas solares daquele signo.
- Cada signo abre pelo seu traço marcante (Leão orgulhoso e líder nato,
  Áries impulsivo e pioneiro etc.) e recebe orientação prática de como
  agir hoje — horóscopo decente fala característica e orienta.
- Amor neutro quanto a estado civil: vale para casados, quem tem alguém,
  quem está só e família. Sem gíria de conquista, sem presumir solteiro.
- Áreas: Trabalho e dinheiro, Amor e família, Saúde e sorte + cor,
  número e bicho.
- Travas anti-genérico: nenhuma frase pode se repetir entre signos; cada
  signo precisa citar ao menos dois trânsitos concretos do céu do dia;
  termo de conquista reprova a geração.

Uso: python3 buscar-horoscopo.py [--out horoscopo.json] [--data AAAA-MM-DD]
VOZ OFICIAL: Homespun Basket (avocado_v2:myrtle), fechamento
"Narração: Madame Astra, taróloga do Portal LivreSom." (nome dado pelo Maikon em 19/12/2026 16:33).
"""
import hashlib
import json
import math
import sys
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

SIGNS = [
    ("aries", "Áries", "21/03 a 20/04", "Fogo", "♈"),
    ("touro", "Touro", "21/04 a 20/05", "Terra", "♉"),
    ("gemeos", "Gêmeos", "21/05 a 20/06", "Ar", "♊"),
    ("cancer", "Câncer", "21/06 a 21/07", "Água", "♋"),
    ("leao", "Leão", "22/07 a 22/08", "Fogo", "♌"),
    ("virgem", "Virgem", "23/08 a 22/09", "Terra", "♍"),
    ("libra", "Libra", "23/09 a 22/10", "Ar", "♎"),
    ("escorpiao", "Escorpião", "23/10 a 21/11", "Água", "♏"),
    ("sagitario", "Sagitário", "22/11 a 21/12", "Fogo", "♐"),
    ("capricornio", "Capricórnio", "22/12 a 20/01", "Terra", "♑"),
    ("aquario", "Aquário", "21/01 a 19/02", "Ar", "♒"),
    ("peixes", "Peixes", "20/02 a 20/03", "Água", "♓"),
]
SIGN_NAMES = [s[1] for s in SIGNS]
RULER = {"aries": "Marte", "touro": "Vênus", "gemeos": "Mercúrio",
         "cancer": "Lua", "leao": "Sol", "virgem": "Mercúrio",
         "libra": "Vênus", "escorpiao": "Marte", "sagitario": "Júpiter",
         "capricornio": "Saturno", "aquario": "Saturno", "peixes": "Júpiter"}

# Traço marcante + sombra + orientação de caráter, por signo.
TRAIT = {
 "aries": ("pioneiro, direto e dono de uma coragem que abre caminho onde os outros ainda estão pensando",
           "a pressa de resolver tudo na hora, que às vezes atropela quem está do lado",
           "use a iniciativa para começar, mas conte até dez antes de responder no impulso"),
 "touro": ("firme, paciente e construtor: quando decide, ninguém tira você do rumo, e seu gosto pelo conforto é levado a sério",
           "a teimosia de não mudar de ideia nem quando o cenário já mudou",
           "segure o que é sólido, mas aceite ajustar a rota sem sentir que perdeu"),
 "gemeos": ("curioso, rápido de raciocínio e com uma conversa que prende qualquer roda",
            "a dispersão de querer abraçar dez assuntos e terminar nenhum",
            "escolha duas frentes do dia e feche essas antes de abrir outra"),
 "cancer": ("protetor, intuitivo e com memória afetiva que guarda cada detalhe de quem ama",
            "o recolhimento quando se sente magoado, que vira silêncio difícil de decifrar",
            "diga o que sente com palavras simples em vez de esperar que adivinhem"),
 "leao": ("orgulhoso no melhor sentido, líder nato, generoso e feito para brilhar sem pedir licença",
          "a vaidade ferida, que transforma crítica pequena em questão de honra",
          "lidere pelo exemplo e divida o palco: reconhecimento dividido volta dobrado"),
 "virgem": ("preciso, observador e dono de um senso prático que arruma o que os outros nem viram bagunçado",
            "a autocrítica dura e a mania de corrigir todo mundo",
            "capriche no essencial e deixe o detalhe imperfeito passar hoje"),
 "libra": ("diplomata, elegante e com senso de justiça que busca equilíbrio em qualquer relação",
           "a indecisão de pesar tanto os lados que o momento passa",
           "decida com o coração e sustente a escolha sem pedir votação"),
 "escorpiao": ("intenso, estratégico e dono de uma força silenciosa que renasce de qualquer queda",
               "o ciúme e a desconfiança que guardam mágoa por tempo demais",
               "use a intensidade para transformar, não para controlar"),
 "sagitario": ("otimista, franco e aventureiro, com uma fé na vida que contagia quem está perto",
               "o exagero de prometer mais do que o dia comporta",
               "mire longe, mas entregue o combinado de hoje antes de mirar o próximo"),
 "capricornio": ("disciplinado, ambicioso e construtor de longo prazo: você sobe a montanha sem fazer barulho",
                 "a dureza consigo mesmo, que cobra resultado até no descanso",
                 "trabalhe firme e permita-se uma pausa sem culpa"),
 "aquario": ("original, humanitário e à frente do seu tempo, com ideias que ninguém mais teve",
             "o distanciamento frio quando o assunto pede coração, não só lógica",
             "defenda sua ideia, mas escute quem vive o problema de perto"),
 "peixes": ("sensível, compassivo e dono de uma imaginação que enxerga o que não foi dito",
            "a fuga para o mundo da lua quando a realidade aperta",
            "sonhe, mas ancore o dia em uma tarefa concreta terminada"),
}

# ---------------------------------------------------------------- efeméride
EL = {  # elementos keplerianos aproximados JPL + taxas por século
 "Mercúrio": (0.38709927,0.20563593,7.00497902,252.25032350,77.45779628,48.33076593,0.00000037,0.00001906,-0.00594749,149472.67411175,0.16047689,-0.12534081),
 "Vênus": (0.72333566,0.00677672,3.39467605,181.97909950,131.60246718,76.67984255,0.00000390,-0.00004107,-0.00078890,58517.81538729,0.00268329,-0.27769418),
 "Terra": (1.00000261,0.01671123,-0.00001531,100.46457166,102.93768193,0.0,0.00000562,-0.00004392,-0.01294668,35999.37244981,0.32327364,0.0),
 "Marte": (1.52371034,0.09339410,1.84969142,-4.55343205,-23.94362959,49.55953891,0.00001847,0.00007882,-0.00813131,19140.30268499,0.44441088,-0.29257343),
 "Júpiter": (5.20288700,0.04838624,1.30439695,34.39644051,14.72847983,100.47390909,-0.00011607,-0.00013253,-0.00183714,3034.74612775,0.21252668,0.20469106),
 "Saturno": (9.53667594,0.05386179,2.48599187,49.95424423,92.59887831,113.66242448,-0.00125060,-0.00050991,0.00193609,1222.49362201,-0.41897216,-0.28867794),
 "Urano": (19.18916464,0.04725744,0.77263783,313.23810451,170.95427630,74.01692503,-0.00196176,-0.00004397,-0.00242939,428.48202785,0.40805281,0.04240589),
 "Netuno": (30.06992276,0.00859048,1.77004347,-55.12002969,44.96476227,131.78422574,0.00026291,0.00005105,0.00035372,218.45945325,-0.32241464,-0.00508664),
}

def _jd(dt):
    return dt.timestamp() / 86400 + 2440587.5

def _helio(name, T):
    a, e, I, L, varpi, node, da, de, dI, dL, dvarpi, dnode = EL[name]
    a += da*T; e += de*T; I += dI*T; L += dL*T; varpi += dvarpi*T; node += dnode*T
    w = varpi - node
    M = math.radians((L - varpi) % 360)
    E = M + e * math.sin(M)
    for _ in range(12):
        E = E - (E - e*math.sin(E) - M) / (1 - e*math.cos(E))
    xp = a*(math.cos(E) - e); yp = a*math.sqrt(1-e*e)*math.sin(E)
    v = math.atan2(yp, xp); r = math.hypot(xp, yp)
    u = v + math.radians(w); I = math.radians(I); node = math.radians(node)
    x = r*(math.cos(node)*math.cos(u) - math.sin(node)*math.sin(u)*math.cos(I))
    y = r*(math.sin(node)*math.cos(u) + math.cos(node)*math.sin(u)*math.cos(I))
    return x, y

def _moon_lon(dt):
    d = _jd(dt) - 2451545.0
    L = (218.316 + 13.176396*d) % 360
    M = math.radians((134.963 + 13.064993*d) % 360)
    F = math.radians((93.272 + 13.229350*d) % 360)
    D = math.radians((297.850 + 12.190749*d) % 360)
    Ms = math.radians((357.529 + 0.98560028*d) % 360)
    return (L + 6.289*math.sin(M) + 1.274*math.sin(2*D-M) + 0.658*math.sin(2*D)
            + 0.214*math.sin(2*M) - 0.186*math.sin(Ms) - 0.114*math.sin(2*F)) % 360

def positions(dt):
    """Longitudes eclípticas geocêntricas (graus) ao meio-dia de Brasília."""
    T = (_jd(dt) - 2451545.0) / 36525
    ex, ey = _helio("Terra", T)
    out = {"Sol": math.degrees(math.atan2(-ey, -ex)) % 360, "Lua": _moon_lon(dt)}
    for n in EL:
        if n == "Terra":
            continue
        x, y = _helio(n, T)
        out[n] = math.degrees(math.atan2(y-ey, x-ex)) % 360
    ano = dt.year + (dt.timetuple().tm_yday / 365.25)
    out["Plutão"] = (303.6 + 1.6*(ano - 2026)) % 360  # âncora 2026, aprox.
    return out

def sign_of(lon):
    return int(lon // 30) % 12

def house_of(sign_idx, lon):
    """Casa solar (signos inteiros): 1 = próprio signo."""
    return (sign_of(lon) - sign_idx) % 12 + 1

def moon_phase(pos):
    diff = (pos["Lua"] - pos["Sol"]) % 360
    illum = (1 - math.cos(math.radians(diff))) / 2 * 100
    if diff < 45: nome = "Nova"
    elif diff < 90: nome = "Crescente"
    elif diff < 135: nome = "Crescente gibosa"
    elif diff < 225: nome = "Cheia" if abs(diff-180) < 45 else "Gibosa"
    elif diff < 270: nome = "Minguante gibosa"
    elif diff < 315: nome = "Minguante"
    else: nome = "Minguante final"
    return nome, round(illum)

ASPECTS = [("conjunção", 0, 8), ("sextil", 60, 4), ("quadratura", 90, 6),
           ("trígono", 120, 6), ("oposição", 180, 8)]

def aspects(pos):
    out, names = [], list(pos)
    for i, a in enumerate(names):
        for b in names[i+1:]:
            d = abs(pos[a]-pos[b]) % 360
            d = min(d, 360-d)
            for nome, ang, orb in ASPECTS:
                if abs(d-ang) <= orb:
                    out.append((a, nome, b, round(abs(d-ang), 1)))
    return sorted(out, key=lambda x: x[3])

# ------------------------------------------------- leitura por casa solar
HOUSE_THEME = {1:"identidade e corpo",2:"dinheiro e valores",3:"conversas e deslocamentos",
 4:"casa e família",5:"prazer, filhos e criação",6:"rotina e saúde",
 7:"parcerias e casamento",8:"intimidade e dinheiro a dois",9:"estudos e horizontes",
 10:"carreira e imagem pública",11:"amizades e projetos",12:"descanso e bastidores"}

MOON_HOUSE = {
 1:"A Lua crescente passa pelo seu signo e deixa as emoções à flor da pele: você sente tudo mais forte e reage mais rápido. Aja a seu favor cuidando da imagem e do corpo logo cedo, sem decidir nada importante no calor do momento.",
 2:"A Lua crescente acende sua casa do dinheiro: vontade de comprar conforto e segurança. Confira o saldo antes do impulso e transforme a vontade em plano — guardar um pouco hoje rende tranquilidade na virada do ano.",
 3:"A Lua crescente movimenta sua casa das conversas: recado, visita curta e notícia de irmão ou vizinho pedem resposta. Fale claro e ouça até o fim; uma conversa de hoje resolve o que mensagens soltas não resolveram.",
 4:"A Lua crescente mexe com sua casa e sua família: assunto doméstico pede atenção e acolhimento. Arrume um canto, ligue para quem faz falta e não deixe mágoa antiga ditar o clima do fim de semana.",
 5:"A Lua crescente ilumina sua casa do prazer e da criação: vontade de se divertir, namorar o momento e mostrar o que você sabe fazer. Brinque com os filhos, crie alguma coisa e aceite o elogio sem se encolher.",
 6:"A Lua crescente cobra sua casa da rotina e da saúde: corpo pede ritmo, comida de verdade e sono. Organize a agenda do dia em blocos curtos e não pule refeição por causa de correria dos outros.",
 7:"A Lua crescente cai na sua casa das parcerias: o outro — cônjuge, sócio ou cliente — vira espelho do seu humor. Negocie com calma, cumpra o combinado e não transforme divergência pequena em disputa de ego.",
 8:"A Lua crescente toca sua casa da intimidade e do dinheiro a dois: conta compartilhada, dívida ou assunto guardado pede conversa franca. Transparência hoje evita desconfiança amanhã; no afeto, profundidade vale mais que quantidade.",
 9:"A Lua crescente abre sua casa dos horizontes: vontade de viajar, estudar ou mudar de ares. Planeje a escapada de fim de ano com pé no chão e aproveite para aprender algo que abra porta em 2027.",
 10:"A Lua crescente sobe à sua casa da carreira: chefia, cliente e público enxergam você com mais nitidez. Entregue o prometido, apareça sem arrogância e deixe o resultado falar por você.",
 11:"A Lua crescente agita sua casa das amizades e dos projetos: convite de grupo e ideia coletiva ganham força. Some com gente que soma, mas não assuma compromisso só para agradar a turma.",
 12:"A Lua crescente pede recolhimento na sua casa dos bastidores: cansaço acumulado e assunto não dito pesam. Descanse sem culpa, evite multidão e guarde energia — amanhã você rende o dobro.",
}

VENUS_HOUSE = {
 1:"Vênus na sua casa da identidade deixa você mais atraente e magnético, casado ou não: cuide da aparência por prazer, não por obrigação, e receba o carinho de quem está ao seu lado sem desconfiar.",
 2:"Vênus na sua casa do dinheiro adoça as finanças e o paladar: bom dia para negociar preço e para um prazer simples a dois ou em família, sem estourar o orçamento das festas.",
 3:"Vênus na sua casa das conversas deixa sua palavra macia e convincente: declaração, pedido de desculpa ou conversa com quem você ama flui melhor hoje. Escreva o que sente, nem que seja num bilhete.",
 4:"Vênus na sua casa da família enche o lar de aconchego: receber gente querida, cozinhar junto ou arrumar a casa a dois fortalece o vínculo mais que qualquer programa caro.",
 5:"Vênus na sua casa do prazer acende o romance e a vontade de celebrar: para quem tem alguém, é dia de namorar dentro da rotina; para quem está só, de se divertir sem cobrança e deixar a vida surpreender.",
 6:"Vênus na sua casa da rotina pede prazer no cotidiano: um almoço caprichado, roupa bonita para trabalhar e gentileza com colegas. Amor também se faz de cuidado repetido todo dia.",
 7:"Vênus na sua casa das parcerias favorece casamento, sociedade e acordo: quem tem alguém colhe cumplicidade; quem negocia, fecha trato bom. Só não prometa o que não vai cumprir.",
 8:"Vênus na sua casa da intimidade aprofunda o desejo e a confiança a dois: conversa sobre dinheiro e planos em comum aproxima mais que presente. Ciúme, hoje, só atrapalha.",
 9:"Vênus na sua casa dos horizontes traz encanto por gente e cultura de longe: planejar viagem a dois ou em família, ou estudar algo bonito, alimenta o coração e a relação.",
 10:"Vênus na sua casa da carreira melhora sua imagem diante de chefia e clientes: simpatia abre porta que currículo sozinho não abre. Em casa, compartilhe a conquista com quem torce por você.",
 11:"Vênus na sua casa das amizades aquece o convívio: reencontro, festa de grupo e apoio de amigo antigo. Quem tem alguém, inclua a pessoa na turma; quem está só, aceite o convite.",
 12:"Vênus na sua casa dos bastidores pede amor em voz baixa: gesto discreto, perdão silencioso e tempo a sós com quem você ama valem mais que exposição. Cuide também do seu coração cansado.",
}

MARS_HOUSE = {
 1:"Marte na sua casa da identidade dá gás e coragem, mas também pavio curto: gaste a energia em exercício e tarefa física antes de discutir com alguém.",
 2:"Marte na sua casa do dinheiro acelera ganhos e gastos na mesma medida: trabalhe pelo extra, mas trave o cartão antes da compra por impulso.",
 3:"Marte na sua casa das conversas afia a língua: defenda seu ponto com firmeza e sem ironia, e cuidado redobrado no trânsito e nas mensagens enviadas com raiva.",
 4:"Marte na sua casa da família pode esquentar discussão doméstica antiga: conserte o que está quebrado em casa e escolha a conversa, não o grito, com quem mora com você.",
 5:"Marte na sua casa do prazer põe fogo na diversão e no romance: energia boa para esporte e criação, ruim para aposta e exagero. Divirta-se sem se machucar.",
 6:"Marte na sua casa da rotina e da saúde pede movimento e método: arrume a agenda, cuide de inflamação e dor repetida e não trabalhe no automático até se esgotar.",
 7:"Marte na sua casa das parcerias testa a paciência com cônjuge, sócio ou cliente: divergência se resolve com regra clara, não com queda de braço.",
 8:"Marte na sua casa da intimidade e das dívidas pede coragem para encarar conta e assunto espinhoso: pague, negocie e fale a verdade, sem transformar ciúme em controle.",
 9:"Marte na sua casa dos horizontes dá vontade de ir longe e defender ideia com unhas e dentes: viaje com revisão feita e debata sem virar dono da verdade.",
 10:"Marte na sua casa da carreira empurra você para a frente: assuma a tarefa difícil e mostre serviço, sem passar por cima de colega para aparecer.",
 11:"Marte na sua casa das amizades agita o grupo e pode gerar atrito por liderança: proponha o plano, ouça a turma e não transforme projeto coletivo em palco solo.",
 12:"Marte na sua casa dos bastidores trabalha escondido: irritação sem motivo aparente pede sono, água e pausa. Não desconte em quem não tem nada com isso.",
}

SUNMERC_HOUSE = {
 1:"Sol e Mercúrio na sua casa da identidade põem você no centro das decisões: fale de si com clareza e assine só o que leu.",
 2:"Sol e Mercúrio na sua casa do dinheiro iluminam orçamento e preço: renegocie, compare e coloque no papel quanto entra e quanto sai nas festas.",
 3:"Sol e Mercúrio na sua casa das conversas deixam sua mente rápida e sua palavra certeira: bom dia para vender ideia, estudar e resolver papelada.",
 4:"Sol e Mercúrio na sua casa da família trazem conversa importante para dentro de casa: documento, imóvel ou decisão doméstica pede atenção e diálogo.",
 5:"Sol e Mercúrio na sua casa do prazer favorecem apresentação, criação e conversa leve com filhos e com quem você ama: mostre o que sabe fazer.",
 6:"Sol e Mercúrio na sua casa da rotina pedem método: lista, horário e exame em dia. Quem organiza o dia não é engolido por ele.",
 7:"Sol e Mercúrio na sua casa das parcerias põem o diálogo a dois e os contratos em destaque: ouça o outro lado antes de fechar questão.",
 8:"Sol e Mercúrio na sua casa da intimidade pedem conversa franca sobre dinheiro a dois, herança ou dívida: clareza hoje evita ressentimento depois.",
 9:"Sol e Mercúrio na sua casa dos horizontes abrem cabeça e caminho: curso, viagem e plano para 2027 ganham forma se você escrever o primeiro passo.",
 10:"Sol e Mercúrio na sua casa da carreira deixam sua competência visível: apresente resultado, peça o que merece e cuide da reputação nas redes.",
 11:"Sol e Mercúrio na sua casa das amizades e projetos favorecem ideia em grupo e contato que vira oportunidade: compartilhe o plano com gente certa.",
 12:"Sol e Mercúrio na sua casa dos bastidores pedem silêncio produtivo: revise, planeje longe do barulho e guarde a novidade até ela estar pronta.",
}

JUPITER_HOUSE = {
 1:"Júpiter na sua casa da identidade amplia confiança e presença: assuma o protagonismo sem arrogância.",
 2:"Júpiter na sua casa do dinheiro abre chance de ganho, com risco de gastar como se já tivesse recebido: receba primeiro, comemore depois.",
 3:"Júpiter na sua casa das conversas multiplica contatos e aprendizado: uma conversa de hoje pode virar renda ou parceria.",
 4:"Júpiter na sua casa da família traz expansão em casa — visita, reforma ou boa notícia de parente. Acolha sem virar banco da família.",
 5:"Júpiter na sua casa do prazer aumenta alegria, romance e sorte em criação: aproveite, sem apostar o que faz falta.",
 6:"Júpiter na sua casa da rotina melhora trabalho e saúde se você não exagerar na carga: oportunidade vem para quem está organizado.",
 7:"Júpiter na sua casa das parcerias favorece casamento, sociedade e cliente grande: compromisso assumido hoje tem fôlego longo.",
 8:"Júpiter na sua casa da intimidade e do dinheiro a dois pode trazer recurso compartilhado ou alívio de dívida: trate com transparência.",
 9:"Júpiter na sua casa dos horizontes é convite aberto a viajar, estudar e pensar grande para 2027.",
 10:"Júpiter na sua casa da carreira projeta seu nome: aceite o desafio visível e entregue com capricho.",
 11:"Júpiter na sua casa das amizades traz apoio de grupo e projeto coletivo com futuro: some forças.",
 12:"Júpiter na sua casa dos bastidores protege em silêncio: ajuda inesperada e fé renovada chegam sem alarde.",
}

CORES = ["vermelho","laranja","amarelo","verde","azul","roxo","rosa","dourado","prata","branco","turquesa","lilás"]
BICHOS = ["avestruz","águia","burro","borboleta","cachorro","cabra","carneiro","camelo","cobra","coelho","cavalo","elefante","galo","gato","jacaré","leão","macaco","porco","pavão","peru","touro","tigre","urso","veado","vaca"]
PROIBIDO = ["crush","date","match","desencalhar","contatinho","ficante","tá na pista","ta na pista","mozão","momô","flerte","sedução","seduzir","pegação","ficar com","vai conhecer alguém"]

def _hash_int(*partes):
    return int(hashlib.sha256("|".join(partes).encode()).hexdigest()[:12], 16)

def sky_summary(pos, dia):
    fase, illum = moon_phase(pos)
    def onde(p):
        return f"{p} em {SIGN_NAMES[sign_of(pos[p])]} ({pos[p]%30:.0f}°)"
    asp = aspects(pos)
    principais = [f"{a} em {n} com {b}" for a, n, b, o in asp if o <= 4][:4]
    return {
        "lua": f"Lua {fase.lower()} em {SIGN_NAMES[sign_of(pos['Lua'])]} ({illum}% iluminada)",
        "posicoes": {p: onde(p) for p in pos},
        "aspectos": principais,
        "resumo": (f"Céu de {dia.strftime('%d/%m/%Y')}: Lua {fase.lower()} em "
                   f"{SIGN_NAMES[sign_of(pos['Lua'])]}, {onde('Sol')}, {onde('Mercúrio')}, "
                   f"{onde('Vênus')}, {onde('Marte')}, {onde('Júpiter')}, {onde('Saturno')}. "
                   + ("Aspectos fortes: " + "; ".join(principais) + "." if principais else "")),
    }

def build(dia):
    # meio-dia de Brasília do dia pedido
    dt = datetime.combine(dia, time(12, 0), tzinfo=ZoneInfo("America/Sao_Paulo")).astimezone(timezone.utc)
    pos = positions(dt)
    # Lua à noite (21h BRT) para avisar troca de signo quando houver
    pos_noite = positions(datetime.combine(dia, time(21, 0), tzinfo=ZoneInfo("America/Sao_Paulo")).astimezone(timezone.utc))
    troca_lua = sign_of(pos_noite["Lua"]) != sign_of(pos["Lua"])
    hora_troca = None
    if troca_lua:  # varre o dia em passos de 10 min até a Lua trocar de signo
        base = datetime.combine(dia, time(0, 0), tzinfo=ZoneInfo("America/Sao_Paulo"))
        anterior = sign_of(positions(base.astimezone(timezone.utc))["Lua"])
        for passo in range(1, 145):
            momento = base + timedelta(minutes=10*passo)
            atual = sign_of(positions(momento.astimezone(timezone.utc))["Lua"])
            if atual != anterior:
                hora_troca = momento.strftime("%Hh%M")
                break
            anterior = atual
    fase_lua, _illum = moon_phase(pos)
    asp_dia = [a for a in aspects(pos) if a[3] <= 4][:2]
    GUIA_ASPECTO = {
        "conjunção": "concentre a energia num objetivo só, sem se espalhar",
        "sextil": "aproveite a abertura com um passo concreto ainda hoje",
        "trígono": "o fluxo está a seu favor: avance sem forçar a barra",
        "quadratura": "respire antes de reagir: atrito de hoje vira ajuste, não briga",
        "oposição": "escute o outro lado antes de fechar questão",
    }
    def frase_aspecto(idx, asp):
        a, nome_asp, b, _orb = asp
        return (f"No céu do dia, {a} em {nome_asp} com {b} liga {HOUSE_THEME[house_of(idx, pos[a])]} "
                f"a {HOUSE_THEME[house_of(idx, pos[b])]} na sua vida: {GUIA_ASPECTO[nome_asp]}.")
    signos = []
    for idx, (slug, nome, datas, elemento, simbolo) in enumerate(SIGNS):
        traco, sombra, orienta = TRAIT[slug]
        regente = RULER[slug]
        reg_signo = SIGN_NAMES[sign_of(pos[regente])]
        abertura = (f"{nome} é {traco}. Hoje, com a {sky_summary(pos, dia)['lua']} "
                    f"na sua casa {house_of(idx, pos['Lua'])} ({HOUSE_THEME[house_of(idx, pos['Lua'])]}), "
                    f"seu regente {regente} transita por {reg_signo} ({pos[regente]%30:.0f}°): {orienta} — e cuidado com {sombra}.")
        trabalho = (SUNMERC_HOUSE[house_of(idx, pos["Sol"])] + " " +
                    JUPITER_HOUSE[house_of(idx, pos["Júpiter"])])
        if asp_dia:
            trabalho += " " + frase_aspecto(idx, asp_dia[0])
        amor = (VENUS_HOUSE[house_of(idx, pos["Vênus"])] +
                f" Com Vênus em {SIGN_NAMES[sign_of(pos['Vênus'])]} ({pos['Vênus']%30:.0f}°) ativando "
                f"{HOUSE_THEME[house_of(idx, pos['Vênus'])]} para {nome}, o gesto de carinho de hoje "
                f"vale mais que promessa grande: presença, escuta e palavra cumprida.")
        lua_texto = MOON_HOUSE[house_of(idx, pos["Lua"])].replace(
            "Lua crescente", f"Lua {fase_lua.lower()}")
        saude = lua_texto + " " + MARS_HOUSE[house_of(idx, pos["Marte"])]
        if len(asp_dia) > 1:
            saude += " " + frase_aspecto(idx, asp_dia[1])
        if troca_lua:
            saude += (f" No fim da tarde, por volta das {hora_troca}, a Lua entra em {SIGN_NAMES[sign_of(pos_noite['Lua'])]}, "
                      f"sua casa {house_of(idx, pos_noite['Lua'])}: o clima muda para "
                      f"{HOUSE_THEME[house_of(idx, pos_noite['Lua'])]} — feche o dia nesse ritmo.")
        n = _hash_int(dia.isoformat(), slug, str(round(pos["Lua"])))
        signos.append({
            "slug": slug, "nome": nome, "datas": datas, "elemento": elemento,
            "simbolo": simbolo, "abertura": abertura,
            "topicos": [
                {"rotulo": "Trabalho e dinheiro", "texto": trabalho},
                {"rotulo": "Amor e família", "texto": amor},
                {"rotulo": "Saúde e sorte", "texto": saude},
            ],
            "cor": CORES[n % len(CORES)], "numero_sorte": n % 100,
            "bicho": BICHOS[(n // 100) % len(BICHOS)],
        })
    validate(signos)
    return {"fonte": "Portal LivreSom (céu calculado por efeméride)",
            "data": dia.isoformat(), "ceu_do_dia": sky_summary(pos, dia),
            "signos": signos}

def validate(signos):
    """Trava anti-genérico e anti-solteiro: reprova a geração se falhar."""
    frases = {}
    for s in signos:
        textos = [s["abertura"]] + [t["texto"] for t in s["topicos"]]
        junto = " ".join(textos).lower()
        for termo in PROIBIDO:
            if termo in junto:
                raise ValueError(f"{s['slug']}: termo proibido '{termo}'")
        citados = [p for p in ("lua","sol","mercúrio","vênus","marte","júpiter","saturno")
                   if p in junto]
        if len(citados) < 3:
            raise ValueError(f"{s['slug']}: poucos trânsitos citados {citados}")
        for texto in textos:
            for frase in texto.split(". "):
                chave = frase.strip().lower()[:80]
                if len(chave) > 40:
                    if chave in frases and frases[chave] != s["slug"]:
                        raise ValueError(f"frase repetida entre {frases[chave]} e {s['slug']}: {chave}")
                    frases[chave] = s["slug"]

def main():
    out = sys.argv[sys.argv.index("--out")+1] if "--out" in sys.argv else "horoscopo.json"
    if "--data" in sys.argv:
        dia = date.fromisoformat(sys.argv[sys.argv.index("--data")+1])
    else:
        dia = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    data = build(dia)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(data["ceu_do_dia"]["resumo"])
    print(f"OK: {len(data['signos'])} signos com céu real -> {out}")

if __name__ == "__main__":
    main()
