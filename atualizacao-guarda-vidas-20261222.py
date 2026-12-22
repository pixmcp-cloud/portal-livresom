#!/usr/bin/env python3
"""Retorno 22/12/2026 11h30: Posto de Guarda-Vidas Central da Gaivota entregue
na manhã desta terça (22). Mesma URL/slug, capa real e vídeo do Maikon preservados.
Desfecho confirmado no registro em vídeo da entrega (chaves passadas às equipes,
guarda-vidas do CBMSC presentes, assinatura dos documentos), publicado pela
Speck News às 11h18; site/Instagram oficiais da Prefeitura ainda sem post do
desfecho nesta checagem. Sem inventar nomes/horários de funcionamento."""
import json, re, subprocess, urllib.parse
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro"
TITULO_ANTIGO = "Posto de Guarda-Vidas Central de Balneário Gaivota será inaugurado nesta terça-feira (22), às 10h, na Beira-Mar"
TITULO = "Posto de Guarda-Vidas Central de Balneário Gaivota é entregue na Beira-Mar e entra em operação na semana do Natal"
SUBTITULO = ("Chaves foram passadas às equipes de salvamento na manhã desta terça-feira (22), no Centro; "
 "estrutura de 160 m² tem sala de observação elevada e será a base dos guarda-vidas na praia central")
RESUMO = ("Novo Posto de Guarda-Vidas Central de Balneário Gaivota foi entregue nesta terça-feira (22), "
 "na Avenida Beira-Mar, e entra em funcionamento na semana do Natal")
VALIDADE = ("✅ Atualizado em 22/12/2026: o Posto de Guarda-Vidas Central de Balneário Gaivota foi entregue "
 "na manhã desta terça-feira (22), na Avenida Beira-Mar, Centro. A estrutura entra em funcionamento na semana do Natal.")
ATUALIZACAO = ("Atualização — 22/12/2026 hr11:30: o novo Posto de Guarda-Vidas Central de Balneário Gaivota foi "
 "entregue na manhã desta terça-feira (22), na Avenida Beira-Mar, no Centro. No ato, as chaves da estrutura foram "
 "passadas às equipes de salvamento que atuam na orla, com guarda-vidas do Corpo de Bombeiros Militar de Santa "
 "Catarina presentes e a assinatura dos documentos da entrega. A nova base tem 160 metros quadrados e sala de "
 "observação elevada, com vista para a faixa de areia e para o mar, de onde as equipes acompanham os banhistas e "
 "percebem mais rápido uma situação de risco na água. A estrutura deve entrar em funcionamento na semana do Natal, "
 "quando o movimento de moradores e turistas na praia central aumenta. A obra passou um período parada, foi "
 "retomada em setembro deste ano e, segundo a Prefeitura, foi viabilizada por Transferência Especial Voluntária "
 "do deputado estadual Jessé Lopes, com contrapartida do município. Em caso de emergência na praia, o Corpo de "
 "Bombeiros atende pelo telefone 193, ou diretamente nos postos de guarda-vidas. Serviço — onde: Avenida "
 "Beira-Mar, Centro, Balneário Gaivota. O que mudou: a estrutura já foi entregue e passa a ser a base central dos "
 "guarda-vidas na praia central nesta temporada de verão.")
ASSINATURA = ("Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota, "
 "confirmação no local na manhã de 21 de dezembro e registro da entrega publicado pela Speck News. "
 "Narração: repórter do Portal LivreSom.")
FONTE = "Prefeitura de Balneário Gaivota e Speck News (registro da entrega, 22/12/2026)"

def audio(mp3_nome, voz, texto):
    mp3 = BASE / "audios" / mp3_nome
    if mp3.exists():
        print("audio existe", mp3_nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3_nome, mp3.stat().st_size)

# ---- noticias.json ----
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
rec = next(d for d in dados if d["slug"] == SLUG)
assert rec["titulo"] == TITULO_ANTIGO, rec["titulo"]
assert not any(b.startswith("Atualização — 22/12/2026") for b in rec["corpo"])
rec["titulo"] = TITULO
rec["subtitulo"] = SUBTITULO
rec["resumo"] = RESUMO
rec["fonte_nome"] = FONTE
rec["audio"] = SLUG + "-v7.mp3"
# corpo: validade nova + atualização + blocos anteriores (sem validade velha) + assinatura nova
resto = [b for b in rec["corpo"][1:-1]]
rec["corpo"] = [VALIDADE, ATUALIZACAO] + resto + [ASSINATURA]
audio(SLUG + "-v7.mp3", "avocado_v2:vdc_5723_pt_br_2324b424",
      TITULO + ". " + ATUALIZACAO + " " + ASSINATURA)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

# ---- página (edição cirúrgica, preserva vídeo/capa/player) ----
p = BASE / "noticias" / f"{SLUG}.html"
h = p.read_text(encoding="utf-8")
assert TITULO_ANTIGO in h and "posto-guarda-vidas-gaivota-maikon-local-20261221-v6.mp4" in h
h = h.replace(TITULO_ANTIGO, TITULO)
h = h.replace("Entrega das chaves é nesta terça-feira (22), às 10h, na Avenida Beira-Mar, no Centro; estrutura de 160 m² tem sala de observação elevada com vista panorâmica da areia e do mar", SUBTITULO)
h = h.replace("Inauguração do Posto de Guarda-Vidas Central de Balneário Gaivota é nesta terça-feira (22), às 10h, na Avenida Beira-Mar, no Centro", RESUMO)
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-22T11:30:00-03:00"', h, count=1)
h = h.replace(SLUG + "-v6.mp3", SLUG + "-v7.mp3")
velha_validade = ("⏳ Validade deste aviso: inauguração do Posto de Guarda-Vidas Central de Balneário Gaivota marcada para "
 "terça-feira, 22/12/2026, às 10h, na Avenida Beira-Mar, Centro. Depois do ato, considere encerrado e confira a atualização mais recente.")
assert velha_validade in h
h = h.replace(f"<p>{velha_validade}</p>", f"<p>{VALIDADE}</p>\n        <p>{ATUALIZACAO}</p>", 1)
# cards: de convite para desfecho
h = h.replace("<h2 class=\"pl-servico-titulo\">🛟 Inauguração</h2>",
              "<h2 class=\"pl-servico-titulo\">🛟 Posto entregue</h2>", 1)
h = h.replace("<b>🗓️ Terça-feira, 22/12</b><span>Às 10h, na praia central</span>",
              "<b>✅ Entregue nesta terça (22)</b><span>Chaves passadas às equipes de salvamento na praia central</span>", 1)
h = h.replace("<b>👥 Aberta à comunidade</b><span>Entrega das chaves com a Prefeitura e o Corpo de Bombeiros Militar</span>",
              "<b>🎄 Em operação na semana do Natal</b><span>Nova base dos guarda-vidas; emergência pelo 193</span>", 1)
h = h.replace("🎥 Maikon Cristian no local, em frente ao novo Posto de Guarda-Vidas Central, na manhã de 21/12/2026 — a inauguração é nesta terça-feira (22), às 10h. Vídeo: Portal LivreSom",
              "🎥 Maikon Cristian no local, em frente ao novo Posto de Guarda-Vidas Central, na manhã de 21/12/2026 — a estrutura foi entregue nesta terça-feira (22). Vídeo: Portal LivreSom", 1)
h = h.replace("<p>Balneário Gaivota ganha um reforço importante para a segurança dos banhistas nesta temporada de verão. O novo Posto de Guarda-Vidas Central, na Avenida Beira-Mar, no Centro, será entregue às equipes de resgate nesta terça-feira, 22 de dezembro, às 10h, em cerimônia aberta à comunidade, com representantes da Prefeitura e do Corpo de Bombeiros Militar de Santa Catarina.</p>",
              "<p>Balneário Gaivota ganha um reforço importante para a segurança dos banhistas nesta temporada de verão. O novo Posto de Guarda-Vidas Central, na Avenida Beira-Mar, no Centro, foi entregue às equipes de resgate nesta terça-feira, 22 de dezembro, com representantes da Prefeitura e do Corpo de Bombeiros Militar de Santa Catarina.</p>", 1)
h = h.replace("<p>Serviço — onde: Avenida Beira-Mar, Centro, Balneário Gaivota. Quando: terça-feira, 22 de dezembro de 2026, às 10h. Como participar: cerimônia aberta à comunidade, sem inscrição.</p>",
              "<p>Serviço — onde: Avenida Beira-Mar, Centro, Balneário Gaivota. Situação: estrutura entregue nesta terça-feira (22) e em funcionamento na semana do Natal. Emergência na praia: Corpo de Bombeiros pelo 193 ou diretamente nos postos de guarda-vidas.</p>", 1)
h = h.replace("Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota e confirmação no local na manhã de 21 de dezembro. Narração: repórter do Portal LivreSom.", ASSINATURA, 1)
h = h.replace('<p class="source fonte-box">Fonte: Prefeitura de Balneário Gaivota</p>',
              f'<p class="source fonte-box">Fonte: {FONTE}</p>', 1)
# share WhatsApp com título novo
share_velho = urllib.parse.quote(TITULO_ANTIGO + " — Portal LivreSom https://portal.livresom.com/noticias/" + SLUG + ".html", safe="")
share_novo = urllib.parse.quote(TITULO + " — Portal LivreSom https://portal.livresom.com/noticias/" + SLUG + ".html", safe="")
if share_velho in h:
    h = h.replace(share_velho, share_novo, 1)
# travas
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
    assert marca not in h, marca
assert "/portal-leitor-compacto.css?v=4" in h and "/portal-leitor-compacto.js?v=4" in h
assert h.count('name="portal:audio"') == 1 and SLUG + "-v7.mp3" in h
assert "será inaugurado" not in h and "a inauguração é nesta" not in h
p.write_text(h, encoding="utf-8")
print("pagina", len(h))

# ---- agenda: marcar entregue ----
agp = BASE / "agenda.html"
ag = agp.read_text(encoding="utf-8")
velho = "<h3>Inauguração do Posto de Guarda-Vidas Central — 10h</h3><p>Avenida Beira-Mar, Centro. Estrutura de 160 m² com sala de observação elevada.</p>"
novo = "<h3>Posto de Guarda-Vidas Central entregue — terça (22)</h3><p>Avenida Beira-Mar, Centro. Estrutura de 160 m² com sala de observação elevada, em operação na semana do Natal.</p>"
assert velho in ag
agp.write_text(ag.replace(velho, novo, 1), encoding="utf-8")
print("agenda atualizada")

# ---- lista municipal: título novo ----
gp_ = BASE / "cidades/gaivota.html"
t = gp_.read_text(encoding="utf-8")
if TITULO_ANTIGO in t:
    gp_.write_text(t.replace(TITULO_ANTIGO, TITULO), encoding="utf-8"); print("gaivota.html titulo novo")

# ---- sitemap lastmod ----
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sm2 = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + SLUG + r"\.html</loc>\s*<lastmod>)[^<]+(</lastmod>)",
             r"\g<1>2026-12-22\g<2>", sm, count=1)
(BASE / "sitemap.xml").write_text(sm2, encoding="utf-8")
print("sitemap lastmod", sm2 != sm)
print("OK")
