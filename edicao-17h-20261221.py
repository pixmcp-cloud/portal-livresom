#!/usr/bin/env python3
"""Edição das 17h de segunda, 21/12/2026 — atualizações nas mesmas URLs:
584 identificação/velório do motorista da SC-449 (Sombrio) e
588 Amanhecer com Deus no calendário de verão do Arroio do Silva.
Item 585 (saneamento) segurado: horários só na imagem, sem confirmação."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
TRANSITO = "avocado_v2:melody"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

# ---------- 584: identificação e velório (Sombrio) ----------
SLUG = "sombrio-homem-29-anos-morre-acidente-retiro-da-uniao"
upd = ("Atualização — 21/12/2026 hr17:00: o motorista que morreu na manhã desta segunda-feira (21) no acidente "
 "da SC-449, em Sombrio, foi identificado como Gustavo Casagrande Warmling, de 29 anos, morador do bairro "
 "Morro Chato, em Turvo. Ele conduzia um Volkswagen CrossFox no sentido Sombrio–Jacinto Machado quando o "
 "carro saiu da pista no quilômetro 7,5, capotou e atingiu árvores, sem envolver outro veículo. A Polícia "
 "Militar Rodoviária foi acionada por volta das 7h30 e o Corpo de Bombeiros confirmou a morte no local; as "
 "causas da perda de controle ainda não foram esclarecidas. O velório começa às 18h desta segunda-feira, na "
 "Capela Mortuária do bairro Morro Chato, em Turvo, com cerimônia de despedida às 16h30 de terça-feira (22) "
 "e sepultamento em seguida, segundo a Funerária Santa Terezinha.")
cards = (CARDS_CSS + '<h2 class="pl-servico-titulo">🕯️ Velório e despedida em Turvo</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🕕 Velório hoje, às 18h</b><span>Capela Mortuária do bairro Morro Chato, em Turvo</span></div>'
 '<div class="pl-servico-card"><b>🕟 Despedida terça, 16h30</b><span>Cerimônia na terça-feira (22), com sepultamento em seguida</span></div>'
 '<div class="pl-servico-card"><b>📍 SC-449, km 7,5</b><span>Trecho de reta, pista simples e sem acostamento, em Sombrio</span></div>'
 '<div class="pl-servico-card"><b>🔎 Causa em apuração</b><span>Perda de controle ainda sem esclarecimento oficial</span></div>'
 '</div>')
pag = (BASE / "noticias" / f"{SLUG}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr17:00" not in pag
ancora = "<p>Um homem de 29 anos morreu"
assert ancora in pag
pag = pag.replace(ancora, cards + f"<p>{upd}</p>\n        " + ancora, 1)
pag = pag.replace(f"/audios/{SLUG}.mp3", f"/audios/{SLUG}-v2.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{SLUG}.html").write_text(pag, encoding="utf-8")
for r in dados:
    if r["slug"] == SLUG:
        r["audio"] = SLUG + "-v2.mp3"
        r["fonte_nome"] = "Corpo de Bombeiros Militar, Polícia Militar Rodoviária, Revista Única e Funerária Santa Terezinha (21/12/2026)"
        r["fonte_url"] = ""
        r["corpo"] = [upd] + (r.get("corpo") or [])
audio(SLUG + "-v2.mp3", TRANSITO,
      "Motorista morto em acidente na SC-449, em Sombrio, é identificado; velório começa nesta segunda em Turvo. "
      + upd + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
print("atualizada", SLUG)

# ---------- 588: Amanhecer com Deus (calendário de verão do Arroio) ----------
ARR = "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos"
upd2 = ("Atualização — 21/12/2026 hr17:00: a Prefeitura de Balneário Arroio do Silva detalhou nesta "
 "segunda-feira (21) mais uma edição do Amanhecer com Deus, dentro da programação do verão 2027. O evento "
 "será no domingo, 10 de janeiro de 2027, a partir das 3h da manhã, no Parque da Arrancada de Caminhões, "
 "com participação do Ministério de Louvor Avodah e do Pagode Restaura, reunindo momentos de fé, louvor e "
 "espiritualidade. Serviço — onde: Parque da Arrancada de Caminhões, em Balneário Arroio do Silva. Quando: "
 "domingo, 10 de janeiro de 2027, a partir das 3h. Como participar: a Administração Municipal convida a "
 "comunidade e os visitantes; o Portal LivreSom atualizará esta matéria se houver informação oficial sobre "
 "entrada e estrutura do evento.")
cards2 = (CARDS_CSS + '<h2 class="pl-servico-titulo">🌅 Amanhecer com Deus no Arroio do Silva</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>📅 Domingo, 10/01/2027</b><span>A partir das 3h da manhã</span></div>'
 '<div class="pl-servico-card"><b>📍 Parque da Arrancada</b><span>Parque da Arrancada de Caminhões, Balneário Arroio do Silva</span></div>'
 '<div class="pl-servico-card"><b>🎶 Louvor Avodah</b><span>Ministério de Louvor Avodah na programação</span></div>'
 '<div class="pl-servico-card"><b>🥁 Pagode Restaura</b><span>Participação confirmada pela Prefeitura</span></div>'
 '</div>')
pag = (BASE / "noticias" / f"{ARR}.html").read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr17:00" not in pag
ancora = "<p>Atualização — 21/12/2026 hr16:00"
assert ancora in pag
pag = pag.replace(ancora, cards2 + f"<p>{upd2}</p>\n        " + ancora, 1)
pag = pag.replace("/audios/" + ARR + "-v4.mp3", "/audios/" + ARR + "-v5.mp3")
assert pag.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{ARR}.html").write_text(pag, encoding="utf-8")
for r in dados:
    if r["slug"] == ARR:
        r["audio"] = ARR + "-v5.mp3"
        r["fonte_nome"] = "Prefeitura de Balneário Arroio do Silva (21/12/2026) e calendário oficial do verão"
        r["fonte_url"] = ""
        corpo = r.get("corpo") or []
        r["corpo"] = ([corpo[0], upd2] + corpo[1:]) if corpo and corpo[0].startswith("⏳") else [upd2] + corpo
audio(ARR + "-v5.mp3", PADRAO,
      "Amanhecer com Deus do Arroio do Silva será em 10 de janeiro, às 3h, no Parque da Arrancada. "
      + upd2 + " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
print("atualizada", ARR)

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
