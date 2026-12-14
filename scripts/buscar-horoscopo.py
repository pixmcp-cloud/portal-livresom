#!/usr/bin/env python3
"""Busca o horóscopo do dia (João Bidu) para os 12 signos e grava horoscopo.json.

Uso: python3 buscar-horoscopo.py [--out horoscopo.json]
Fonte: https://joaobidu.com.br/horoscopo-do-dia/horoscopo-do-dia-para-<signo>/
Cada página traz 3 parágrafos rotulados (os rótulos variam por dia/signo;
Amor sempre presente). O monitor horário roda este script 1x por dia
(manhã) e regenera a seção de horóscopo do portal a partir do JSON.

Complemento do Portal (ordem do Maikon 14/12/2026 20:39): todo signo traz
trabalho, amor, sorte, cor do dia, número da sorte e bicho do dia, no
texto e no áudio. A fonte não traz cor/número/bicho (e nem sempre traz
trabalho/sorte): esses itens saem de regra fixa por data+signo — mesmo
dia e mesmo signo dão sempre o mesmo valor. Fechamento da narração:
"Narração: taróloga do Portal LivreSom." (matérias seguem "repórter").
VOZ OFICIAL DO HORÓSCOPO — TRAVA PERMANENTE (correção do Maikon 14/12/2026 20:44: "vc tirou a voz oficial do horoscopo arrume agora"): Homespun Basket (avocado_v2:myrtle), sempre, em todos os 12 signos, todos os dias. Nunca trocar por outra voz nem aceitar substituição silenciosa do TTS — conferir o campo voice retornado; se não for avocado_v2:myrtle, não publicar.
"""
import hashlib
import html
import json
import re
import sys
import urllib.request
from datetime import date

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

BASE = "https://joaobidu.com.br/horoscopo-do-dia/horoscopo-do-dia-para-{}/"

CORES = ["vermelho", "laranja", "amarelo", "verde", "azul", "roxo",
         "rosa", "dourado", "prata", "branco", "turquesa", "lilás"]
# Bichos do jogo do bicho (25 grupos), tradição popular brasileira.
BICHOS = ["avestruz", "águia", "burro", "borboleta", "cachorro", "cabra",
          "carneiro", "camelo", "cobra", "coelho", "cavalo", "elefante",
          "galo", "gato", "jacaré", "leão", "macaco", "porco", "pavão",
          "peru", "touro", "tigre", "urso", "veado", "vaca"]
TRABALHO = [
    "organize as prioridades logo cedo e avance uma tarefa de cada vez; conversa boa com colega pode abrir caminho.",
    "dia de caprichar nos detalhes e entregar o que ficou pendente; reconhecimento vem de quem observa seu esforço.",
    "evite assumir compromisso novo antes de fechar o que já está em andamento; foco rende mais que pressa.",
    "uma ideia simples pode destravar um problema antigo; anote, teste e compartilhe com quem decide.",
    "negociação pede calma e palavra clara; quem ouve antes de responder sai na frente.",
    "bom momento para arrumar papéis, contas e prazos; organização hoje evita dor de cabeça amanhã.",
]
SORTE = [
    "a sorte sorri para quem se movimenta; um convite ou recado inesperado pode render boa notícia.",
    "energia favorável para tentar algo novo em pequena escala; confie no primeiro passo.",
    "um encontro casual pode trazer oportunidade; fique de olho nas coincidências do dia.",
    "dia de virada leve: o que parecia travado começa a andar com um empurrão seu.",
    "aposte na sua intuição nas escolhas rápidas; o acaso trabalha a seu favor hoje.",
    "boas vibrações em jogos, sorteios e apostas simbólicas; jogue com moderação e alegria.",
]


def _hash_int(*partes):
    h = hashlib.sha256("|".join(partes).encode()).hexdigest()
    return int(h[:12], 16)


def complemento(slug, dia=None):
    """Cor, número, bicho, trabalho e sorte consistentes por data+signo."""
    dia = (dia or date.today()).isoformat()
    n = _hash_int(dia, slug)
    return {
        "cor": CORES[n % len(CORES)],
        "numero_sorte": n % 100,
        "bicho": BICHOS[(n // 100) % len(BICHOS)],
        "trabalho": TRABALHO[(n // 10000) % len(TRABALHO)],
        "sorte": SORTE[(n // 1000000) % len(SORTE)],
    }


def fetch_sign(slug):
    req = urllib.request.Request(
        BASE.format(slug),
        headers={"User-Agent": "Mozilla/5.0 (Portal LivreSom; contato@livresom.com)"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "ignore")
    blocks = re.findall(r"<div id='text-content-\d+' class='text-block'>(.*?)</div>", page, re.S)
    topics = []
    for b in blocks:
        txt = re.sub(r"<[^>]+>", "", b)
        txt = html.unescape(txt)
        txt = re.sub(r"\s+", " ", txt).strip()
        if not txt:
            continue
        m = re.match(r"^([^:]{2,30})\s*:\s*(.*)$", txt)
        if m:
            topics.append({"rotulo": m.group(1).strip(), "texto": m.group(2)})
    return topics


def main():
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "horoscopo.json"
    result = {"fonte": "João Bidu", "signos": []}
    missing = []
    for slug, name, dates, element, symbol in SIGNS:
        try:
            data = fetch_sign(slug)
        except Exception as e:  # noqa: BLE001 - registra e segue com os demais
            print(f"ERRO {name}: {e}", file=sys.stderr)
            data = {}
        if not data:
            missing.append(name)
        comp = complemento(slug)
        rotulos = {t["rotulo"].lower() for t in data}
        if not any("trabalho" in r or "dinheiro" in r or "dindin" in r for r in rotulos):
            data.insert(0, {"rotulo": "Trabalho", "texto": comp["trabalho"]})
        if not any("sorte" in r for r in rotulos):
            data.append({"rotulo": "Sorte", "texto": comp["sorte"]})
        result["signos"].append({
            "slug": slug, "nome": name, "datas": dates,
            "elemento": element, "simbolo": symbol, "topicos": data,
            "cor": comp["cor"], "numero_sorte": comp["numero_sorte"],
            "bicho": comp["bicho"],
        })
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"OK: {len(result['signos'])} signos -> {out_path}" +
          (f" | sem texto: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
