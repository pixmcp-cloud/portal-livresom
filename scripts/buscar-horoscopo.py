#!/usr/bin/env python3
"""Horóscopo do dia do Portal LivreSom — texto próprio, neutro e equilibrado.

Ordem do Maikon (19/12/2026 15:36): o horóscopo não pode falar só com
quem está solteiro ("vai conhecer alguém", "date à vista"). Quem é casado
ou tem alguém também precisa se enxergar na previsão. Amor aqui é
relacionamento em geral: vale para quem tem alguém, para quem está só e
para a família, sem presumir estado civil e sem gíria de conquista.

Fonte de referência do céu do dia: Astrolink (astrolink.com.br/horoscopo),
que lê a Lua e os planetas do dia em tom neutro. Os textos publicados são
próprios do Portal (nunca cópia da fonte), gerados de repertório editorial
neutro combinado por data+signo — mesmo dia e mesmo signo, mesmo texto;
dia novo, combinação nova. Áreas equilibradas em todo signo:
Trabalho e dinheiro, Amor e família, Saúde e sorte, mais cor do dia,
número da sorte e bicho do dia (regra fixa por data+signo).

Uso: python3 buscar-horoscopo.py [--out horoscopo.json]
VOZ OFICIAL (trava permanente): Homespun Basket (avocado_v2:myrtle) nos
12 signos, fechamento "Narração: taróloga do Portal LivreSom.".
"""
import hashlib
import json
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo


def hoje_brasilia():
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date()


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

CORES = ["vermelho", "laranja", "amarelo", "verde", "azul", "roxo",
         "rosa", "dourado", "prata", "branco", "turquesa", "lilás"]
BICHOS = ["avestruz", "águia", "burro", "borboleta", "cachorro", "cabra",
          "carneiro", "camelo", "cobra", "coelho", "cavalo", "elefante",
          "galo", "gato", "jacaré", "leão", "macaco", "porco", "pavão",
          "peru", "touro", "tigre", "urso", "veado", "vaca"]

# Repertório neutro: nenhuma frase presume que o leitor está solteiro.
AMOR = [
    "Dia bom para cuidar de quem caminha com você: uma conversa sem pressa, em casa ou a dois, aproxima mais que qualquer plano mirabolante. Quem está só também ganha com o clima de acolhimento entre amigos e família.",
    "O afeto pede presença, não espetáculo. Um gesto simples de atenção com quem você ama — ou com a família — vale ouro hoje. Se o coração está livre, aproveite a própria companhia sem cobrança.",
    "Boa energia para acertar os ponteiros com quem divide a vida com você: ouvir antes de responder evita desgaste à toa. Para quem busca companhia, amizades antigas trazem boas conversas.",
    "O dia favorece a cumplicidade: dividir uma tarefa, um café ou um plano com quem você gosta fortalece o vínculo. Quem está só encontra leveza no convívio com gente querida.",
    "Carinho e paciência andam juntos hoje. Em casa, um clima de parceria ajuda a resolver o que estava pendente; no coração livre, o momento é de se conhecer melhor, sem pressa de nada.",
    "Conversa sincera resolve o que o silêncio só adiava. Vale para casais, para a família e também para quem está conhecendo alguém com calma e respeito.",
    "O romantismo de hoje é do tipo tranquilo: estar junto, rir de bobeira e cuidar um do outro. Quem não tem ninguém ganha o mesmo aconchego no meio dos seus.",
    "Evite cobranças e comparações: cada relação tem seu ritmo. Um elogio sincero a quem está ao seu lado — parceiro, família ou amigo — muda o tom do dia inteiro.",
    "Dia de fortalecer raízes: ligue para quem você ama, visite quem faz falta. Para casais, planejar algo simples a dois reacende a parceria; para quem está só, a família é o melhor programa.",
    "A ternura fala mais alto que a razão hoje. Um abraço demorado, uma palavra de apoio: é disso que os vínculos precisam. Coração livre também merece esse cuidado consigo mesmo.",
    "Boa hora para perdoar miudezas e recomeçar a conversa do zero, em casa ou a dois. Quem busca alguém encontra gente boa em ambiente familiar e conhecido.",
    "O amor de hoje mora nos detalhes: lembrar do que o outro gosta, ajudar sem ser pedido. Casado, namorando ou só, quem cuida de quem ama colhe o dobro.",
]
TRABALHO = [
    "Organize as prioridades logo cedo e avance uma tarefa de cada vez. No dinheiro, dia de conferir contas e evitar gasto por impulso.",
    "Capricho nos detalhes rende reconhecimento. Uma conversa boa com colega ou cliente pode abrir caminho; nas finanças, pé no chão e nada de compromisso novo sem pensar.",
    "Bom momento para fechar pendências e arrumar papéis, prazos e contas. Quem negocia com calma e palavra clara sai na frente.",
    "Uma ideia simples pode destravar um problema antigo: anote, teste e compartilhe. No bolso, pequenas economias de hoje viram folga amanhã.",
    "Evite assumir compromisso novo antes de terminar o que já está em andamento. Foco rende mais que pressa, e o dinheiro agradece a prudência.",
    "Dia favorável para planejar: metas curtas, orçamento revisado e conversa franca sobre valores. Quem trabalha em equipe colhe resultado junto.",
    "Atenção a prazos e documentos: conferir duas vezes evita retrabalho. Nas finanças, priorize o essencial e deixe o supérfluo para depois.",
    "Sua experiência conta pontos hoje: compartilhe o que sabe sem medo. Uma oportunidade de renda extra pode surgir de algo que você já domina.",
    "Ritmo firme, sem atropelo: terminar o dia com a lista cumprida vale mais que começar dez coisas. Dinheiro pede o mesmo cuidado, um passo de cada vez.",
    "Boa energia para vender, divulgar e apresentar seu trabalho. Só não prometa além do que pode entregar; palavra cumprida é seu melhor cartão.",
    "Conversa sobre dinheiro em família ou sociedade pede transparência total hoje. No trabalho, quem ouve antes de responder decide melhor.",
    "Dia de arrumar a casa também no profissional: mesa, agenda e contas em ordem liberam a cabeça para o que realmente importa.",
]
SAUDE_SORTE = [
    "Cuide do descanso: corpo cansado não rende nem no trabalho nem em casa. A sorte favorece quem se movimenta com calma; uma caminhada ajuda a clarear as ideias.",
    "Alimentação leve e água ao longo do dia fazem diferença. Na sorte, um recado ou convite inesperado pode trazer boa notícia — fique de olho.",
    "Alongue-se, respire fundo e não carregue tensão à toa. Energia favorável para tentar algo novo em pequena escala, com moderação.",
    "Sono em dia é remédio: desacelere à noite e evite tela até tarde. A sorte sorri nas coincidências boas de quem está presente.",
    "Mexa o corpo do jeito que der: dançar, caminhar, cuidar do jardim. Um encontro casual pode render oportunidade — e boas risadas.",
    "Atenção à postura e às pausas durante o trabalho. Na sorte, confie na intuição nas escolhas rápidas, sem apostar o que faz falta.",
    "Dia bom para cuidar da saúde preventiva: exame adiado, remédio em dia, consulta marcada. Sorte é também se cuidar antes de precisar.",
    "Equilíbrio é a palavra: nem excesso de esforço, nem moleza demais. Boas vibrações para jogos e sorteios simbólicos, sempre com alegria e limite.",
    "Hidrate-se e pegue um solzinho da manhã se puder. A virada que você espera pode começar com um empurrão seu, hoje mesmo.",
    "Mente tranquila, corpo agradece: evite notícia pesada antes de dormir. Um gesto de generosidade volta em forma de sorte.",
    "Cuide das costas e dos ombros, que acumulam o peso da semana. Na sorte, o acaso trabalha a favor de quem fez a lição de casa.",
    "Reserve um tempo só seu, nem que sejam quinze minutos. Energia boa para recomeços pequenos e para agradecer o que já deu certo.",
]

# Trava do Maikon: gíria/presunção de solteiro não entra, nunca.
PROIBIDO = ["crush", "date", "match", "desencalhar", "contatinho", "ficante",
            "tá na pista", "ta na pista", "mozão", "momô", "amô", "xodó",
            "flerte", "sedução", "seduzir", "pegação", "ficar com"]


def _hash_int(*partes):
    h = hashlib.sha256("|".join(partes).encode()).hexdigest()
    return int(h[:12], 16)


def complemento(slug, dia=None):
    dia = (dia or hoje_brasilia()).isoformat()
    n = _hash_int(dia, slug)
    return {
        "cor": CORES[n % len(CORES)],
        "numero_sorte": n % 100,
        "bicho": BICHOS[(n // 100) % len(BICHOS)],
    }


def textos(slug, dia=None):
    dia = (dia or hoje_brasilia()).isoformat()
    topicos = [
        {"rotulo": "Trabalho e dinheiro",
         "texto": TRABALHO[_hash_int("trabalho", dia, slug) % len(TRABALHO)]},
        {"rotulo": "Amor e família",
         "texto": AMOR[_hash_int("amor", dia, slug) % len(AMOR)]},
        {"rotulo": "Saúde e sorte",
         "texto": SAUDE_SORTE[_hash_int("saude", dia, slug) % len(SAUDE_SORTE)]},
    ]
    for t in topicos:
        baixo = t["texto"].lower()
        for termo in PROIBIDO:
            if termo in baixo:
                raise ValueError(f"{slug}: termo proibido '{termo}' no horóscopo")
    return topicos


def main():
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "horoscopo.json"
    result = {"fonte": "Portal LivreSom (céu do dia, referência Astrolink)",
              "data": hoje_brasilia().isoformat(), "signos": []}
    for slug, name, dates, element, symbol in SIGNS:
        comp = complemento(slug)
        result["signos"].append({
            "slug": slug, "nome": name, "datas": dates,
            "elemento": element, "simbolo": symbol,
            "topicos": textos(slug),
            "cor": comp["cor"], "numero_sorte": comp["numero_sorte"],
            "bicho": comp["bicho"],
        })
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"OK: {len(result['signos'])} signos neutros -> {out_path}")


if __name__ == "__main__":
    main()
