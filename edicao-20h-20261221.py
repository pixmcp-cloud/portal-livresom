#!/usr/bin/env python3
"""Edição das 20h de segunda, 21/12/2026 — coleta 19:21 sem fato novo publicável
(606 Celesc e 607 fibromialgia em apuração; 598 Câmara Gaivota sem resultado localizado).
Correção de serviço do item 589: post oficial da Prefeitura da Gaivota (21/12 16h55)
diverge da matéria publicada — ESFs/TFD/farmácias no dia 24 só das 7h30 às 11h30 e
SHE no dia 24 das 6h às 14h. Atualiza a mesma URL, sem duplicar."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "balneario-gaivota-saude-horarios-especiais-fim-de-ano"
VOZ_SAUDE = "avocado_v2:qvd_03311"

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

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

upd = ("Atualização — 21/12/2026 hr20:00: a Prefeitura de Balneário Gaivota divulgou nesta segunda-feira (21) "
 "os horários da Saúde no fim de ano, e dois horários mudam em relação ao que estava nesta matéria. "
 "As ESFs, o TFD e as farmácias atendem na quarta-feira, 24 de dezembro, véspera de Natal, somente "
 "das 7h30 às 11h30 — sem atendimento à tarde. Já o Serviço de Horário Estendido, o SHE, funciona "
 "no dia 24 das 6h às 14h. Nos demais dias, vale o que já estava publicado: ESFs, TFD e farmácias "
 "com atendimento normal na segunda-feira, 28 de dezembro, fechados na terça, 29, feriado do Dia do "
 "Município, e com ponto facultativo nos dias 30 e 31; o SHE fecha nos dias 25 de dezembro e "
 "1º de janeiro, atende das 8h às 17h nos dias 29 e 30 e das 6h às 14h no dia 31. "
 "Quem precisa de atendimento na véspera de Natal deve se programar para a manhã.")

cards_html = cards("🏥 Saúde da Gaivota no fim de ano — horários corrigidos", [
    ("🩺 ESFs, TFD e farmácias — 24/12", "Somente das 7h30 às 11h30, sem atendimento à tarde"),
    ("🕕 SHE — 24/12", "Serviço de Horário Estendido das 6h às 14h"),
    ("📅 28/12 normal · 29/12 fechado", "ESFs, TFD e farmácias: normal na segunda (28), fechados no feriado do Dia do Município (29)"),
    ("🎄 30 e 31/12", "Ponto facultativo nas ESFs, no TFD e nas farmácias; SHE das 8h às 17h no dia 30 e das 6h às 14h no dia 31")])

pag_path = BASE / "noticias" / f"{SLUG}.html"
pag = pag_path.read_text(encoding="utf-8")
assert "Atualização — 21/12/2026 hr20:00" not in pag
ancora = "<p>Atualização em 20 de dezembro de 2026"
assert ancora in pag
pag = pag.replace(ancora, cards_html + f"<p>{upd}</p>\n        " + ancora, 1)
# corrige os parágrafos antigos divergentes
velho_esf = "as ESFs, o TFD e as farmácias atendem no dia 24 de dezembro das 7h30 às 11h30 e das 13h às 17h, ou seja, a Saúde atende também à tarde na véspera de Natal."
novo_esf = "as ESFs, o TFD e as farmácias atendem no dia 24 de dezembro somente das 7h30 às 11h30, sem atendimento à tarde na véspera de Natal, conforme o informativo divulgado pela Prefeitura nesta segunda-feira (21)."
assert velho_esf in pag; pag = pag.replace(velho_esf, novo_esf, 1)
velho_she = "o SHE, tem horários próprios: no dia 24 de dezembro, das 6h às 17h;"
novo_she = "o SHE, tem horários próprios: no dia 24 de dezembro, das 6h às 14h;"
assert velho_she in pag; pag = pag.replace(velho_she, novo_she, 1)
pag = pag.replace(f"/audios/{SLUG}-v2.mp3", f"/audios/{SLUG}-v3.mp3")
assert pag.count('name="portal:audio"') == 1
pag_path.write_text(pag, encoding="utf-8")
print("pagina atualizada", len(pag))

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
for r in dados:
    if r["slug"] == SLUG:
        r["audio"] = SLUG + "-v3.mp3"
        r["subtitulo"] = ("ESFs, TFD e farmácias atendem no dia 24 só das 7h30 às 11h30 e o SHE funciona das 6h às 14h; "
                          "veja o expediente completo da Prefeitura e da Saúde no Natal e no Ano Novo")
        r["resumo"] = ("Saúde de Balneário Gaivota no fim de ano: ESFs, TFD e farmácias no dia 24 só pela manhã, "
                       "das 7h30 às 11h30, e SHE das 6h às 14h")
        r["label"] = "Serviço · Balneário Gaivota · 14/12, 16:00 · atualizado 21/12, 20h"
        corpo = r.get("corpo") or []
        corpo = [c.replace(velho_esf, novo_esf).replace(velho_she, novo_she) for c in corpo]
        # validade fica primeiro; atualização logo depois
        r["corpo"] = [corpo[0], upd] + corpo[1:] if corpo else [upd]
        break
else:
    raise SystemExit("slug nao encontrado")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

audio(SLUG + "-v3.mp3", VOZ_SAUDE,
      "Saúde de Balneário Gaivota no fim de ano: ESFs só pela manhã no dia 24 e SHE até as 14h. " + upd +
      " Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota e da "
      "Secretaria Municipal de Saúde. Narração: repórter do Portal LivreSom.")
print("edicao 20h pronta")
