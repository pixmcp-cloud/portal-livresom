#!/usr/bin/env python3
"""Correção de serviço 23/12/2026 — item 589, mesma URL e mesma capa.
Card da Secretaria de Saúde no Instagram oficial da Prefeitura (21/12):
ESFs/TFD/farmácias dia 24 só 7h30–11h30; SHE 6h–14h.
Página da Prefeitura mantém ESFs 7h30–11h30 e 13h–17h e SHE 6h–14h,
com campos em branco (30–31/12) e referência ao Decreto 098/2026
(CACS-Fundeb), diverso do Decreto 099/2026 do expediente administrativo.
Divergência entre canais oficiais persiste: artigo alerta, orienta pela
manhã (horário comum) e não afirma a tarde nem SHE após as 14h."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "balneario-gaivota-saude-horarios-especiais-fim-de-ano"
VOZ_SAUDE = "avocado_v2:qvd_03311"
HORA = "11:47"

def audio(nome, texto):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_SAUDE],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ_SAUDE in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

TITULO_VELHO = "Balneário Gaivota: Prefeitura fecha à tarde no dia 24 e tem ponto facultativo nos dias 30 e 31; veja saúde e SHE"
TITULO = "Balneário Gaivota: saúde no dia 24 tem divergência oficial; programe-se pela manhã e veja os horários de fim de ano"
SUBTITULO = ("Card da Secretaria de Saúde diz ESFs, TFD e farmácias só das 7h30 às 11h30 na véspera de Natal; "
             "página da Prefeitura informa também a tarde — confirme antes de ir. SHE das 6h às 14h")
RESUMO = ("Atenção, Balneário Gaivota: no dia 24, ESFs, TFD e farmácias têm horário divergente entre canais oficiais; "
          "o atendimento da manhã, das 7h30 às 11h30, é o horário comum. SHE das 6h às 14h")

UPD = ("Atualização — 23/12/2026 hr" + HORA + ": atenção quem precisa da Saúde de Balneário Gaivota amanhã, "
 "quinta-feira, 24 de dezembro, véspera de Natal. Há divergência entre os canais oficiais da Prefeitura sobre "
 "o atendimento à tarde. No card da Secretaria Municipal de Saúde publicado no perfil oficial da Prefeitura, "
 "as ESFs, o TFD e as farmácias atendem no dia 24 somente das 7h30 às 11h30, e o Serviço de Horário Estendido, "
 "o SHE, funciona das 6h às 14h. Já a página da Prefeitura sobre o fim de ano informa ESFs, TFD e farmácias "
 "das 7h30 às 11h30 e das 13h às 17h, mantendo o SHE das 6h às 14h; essa mesma página deixou em branco os "
 "campos da administração nos dias 30 e 31 e cita o Decreto nº 098/2026, que trata da nomeação do CACS-Fundeb, "
 "enquanto o ponto facultativo do expediente administrativo consta do Decreto nº 099/2026. Como a tarde ainda "
 "exige confirmação, a orientação segura é se programar pela manhã e não contar com atendimento das ESFs à "
 "tarde nem do SHE depois das 14h sem confirmar antes pelo telefone (48) 3583-0218, da Unidade Central de "
 "Saúde. Em emergência, ligue 192. O Portal LivreSom atualiza esta mesma matéria assim que a Secretaria "
 "confirmar o horário definitivo.")

pag_path = BASE / "noticias" / f"{SLUG}.html"
pag = pag_path.read_text(encoding="utf-8")
assert "Atualização — 23/12/2026" not in pag
assert pag.count(TITULO_VELHO) == 5, pag.count(TITULO_VELHO)
pag = pag.replace(TITULO_VELHO, TITULO)
velho_sub = "Decreto nº 099/2026 define o expediente de fim de ano; ESFs, TFD e farmácias atendem no dia 24 até as 17h e o SHE tem horários próprios"
assert velho_sub in pag; pag = pag.replace(velho_sub, SUBTITULO)
# cards do topo: fim da contradição interna
assert "7h30–11h30 e 13h–17h · atende também à tarde" in pag
pag = pag.replace("7h30–11h30 e 13h–17h · atende também à tarde",
                  "⚠️ Manhã: 7h30–11h30 · tarde divergente entre canais oficiais — confirme antes de ir")
assert "<b>24/12 · quinta</b><span>6h às 17h</span>" in pag
pag = pag.replace("<b>24/12 · quinta</b><span>6h às 17h</span>",
                  "<b>24/12 · quinta</b><span>6h às 14h, conforme o card da Secretaria de Saúde</span>")
# bloco de cards corrigidos vira alerta de divergência
pag = pag.replace("🏥 Saúde da Gaivota no fim de ano — horários corrigidos",
                  "⚠️ Saúde no dia 24 — divergência entre canais oficiais")
pag = pag.replace("<b>🩺 ESFs, TFD e farmácias — 24/12</b><span>Somente das 7h30 às 11h30, sem atendimento à tarde</span>",
                  "<b>🩺 ESFs, TFD e farmácias — 24/12</b><span>Programe-se pela manhã: 7h30–11h30. A tarde consta na página da Prefeitura, mas não no card da Secretaria de Saúde</span>")
pag = pag.replace("<b>🕕 SHE — 24/12</b><span>Serviço de Horário Estendido das 6h às 14h</span>",
                  "<b>🕕 SHE — 24/12</b><span>Serviço de Horário Estendido das 6h às 14h; não conte com atendimento depois das 14h sem confirmar</span>")
# parágrafo de atualização no topo do corpo, antes do bloco de 21/12
ancora = "<p>Atualização — 21/12/2026 hr20:00:"
assert ancora in pag
pag = pag.replace(ancora, f"<p>{UPD}</p>\n        " + ancora, 1)
# dia da semana certo e parágrafos sem contradição
pag = pag.replace("atendem na quarta-feira, 24 de dezembro", "atendem na quinta-feira, 24 de dezembro")
velho_p = ("Na Saúde, conforme informativo da Secretaria Municipal de Saúde divulgado pela Prefeitura, as ESFs, o TFD e as farmácias "
           "atendem no dia 24 de dezembro somente das 7h30 às 11h30, sem atendimento à tarde na véspera de Natal, conforme o "
           "informativo divulgado pela Prefeitura nesta segunda-feira (21).")
novo_p = ("Na Saúde, o card da Secretaria Municipal de Saúde informa ESFs, TFD e farmácias no dia 24 de dezembro somente das "
          "7h30 às 11h30, enquanto a página da Prefeitura informa também o período da tarde, das 13h às 17h — divergência "
          "detalhada na atualização de 23 de dezembro, no início desta matéria.")
assert velho_p in pag; pag = pag.replace(velho_p, novo_p)
pag = pag.replace('"dateModified": "2026-12-21T20:00:00-03:00"',
                  f'"dateModified": "2026-12-23T{HORA}:00-03:00"')
pag = pag.replace(f"/audios/{SLUG}-v3.mp3", f"/audios/{SLUG}-v4.mp3")
assert pag.count('name="portal:audio"') == 1
for marca in ("Ouça esta notícia", "&lt;style", "&lt;div", "/portal-player-editorial."):
    assert marca not in pag, marca
assert "/portal-leitor-compacto.css?v=4" in pag and "/portal-leitor-compacto.js?v=4" in pag
pag_path.write_text(pag, encoding="utf-8")
print("pagina", len(pag))

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
for r in dados:
    if r["slug"] == SLUG:
        r["titulo"] = TITULO; r["subtitulo"] = SUBTITULO; r["resumo"] = RESUMO
        r["audio"] = SLUG + "-v4.mp3"
        r["label"] = f"Serviço · Balneário Gaivota · 14/12, 16:00 · atualizado 23/12, {HORA}"
        corpo = [c.replace("atendem na quarta-feira, 24 de dezembro",
                           "atendem na quinta-feira, 24 de dezembro").replace(velho_p, novo_p)
                 for c in (r.get("corpo") or [])]
        r["corpo"] = [corpo[0], UPD] + corpo[1:] if corpo else [UPD]
        break
else:
    raise SystemExit("slug nao encontrado")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

cidade = BASE / "cidades" / "gaivota.html"
txt = cidade.read_text(encoding="utf-8"); assert TITULO_VELHO in txt
cidade.write_text(txt.replace(TITULO_VELHO, TITULO), encoding="utf-8")

sm = BASE / "sitemap.xml"; txt = sm.read_text(encoding="utf-8")
velho_sm = f"<loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n    <lastmod>2026-12-21</lastmod>"
assert velho_sm in txt
sm.write_text(txt.replace(velho_sm, velho_sm.replace("2026-12-21", "2026-12-23")), encoding="utf-8")

audio(SLUG + "-v4.mp3",
      "Atenção, Balneário Gaivota: saúde no dia 24 tem divergência oficial; programe-se pela manhã. " + UPD +
      " Nos demais dias, ESFs, TFD e farmácias têm atendimento normal na segunda-feira, 28 de dezembro, fecham na "
      "terça, 29, feriado do Dia do Município, e têm ponto facultativo nos dias 30 e 31. O SHE fecha nos dias 25 de "
      "dezembro e 1º de janeiro, atende das 8h às 17h nos dias 29 e 30 e das 6h às 14h no dia 31. "
      "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota, da Secretaria "
      "Municipal de Saúde e do Decreto nº 099/2026. Narração: repórter do Portal LivreSom.")
print("correcao pronta")
