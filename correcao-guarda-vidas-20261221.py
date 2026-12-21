#!/usr/bin/env python3
"""Correção urgente 21/12/2026: Posto de Guarda-Vidas Central da Gaivota é 22/12, não 21/12.
Mesma URL/slug. Maikon confirmou no local na manhã de 21/12."""
import importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SLUG = "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro"
TITULO_ANTIGO = "Novo Posto de Guarda-Vidas Central de Balneário Gaivota será inaugurado na segunda-feira (21), às 10h, na Beira-Mar"
TITULO = "Correção: Posto de Guarda-Vidas Central de Balneário Gaivota será inaugurado na terça-feira (22), às 10h, na Beira-Mar"
CORRECAO = ("Correção — 21/12/2026 hr10:24: a inauguração do novo Posto de Guarda-Vidas Central de Balneário Gaivota "
 "é nesta terça-feira, 22 de dezembro, às 10h, na Avenida Beira-Mar, no Centro — e não nesta segunda-feira (21), "
 "como esta matéria informou desde a atualização de 18 de dezembro. A data certa sempre foi o dia 22, como publicamos "
 "originalmente; erramos ao trocar para o dia 21 e pedimos desculpas a quem se programou, inclusive a quem foi ao local "
 "nesta segunda de manhã. Quem quiser acompanhar a entrega das chaves deve ir nesta terça-feira (22), às 10h, na Avenida "
 "Beira-Mar, no Centro. A cerimônia é aberta à comunidade e contará com representantes da administração municipal e do "
 "Corpo de Bombeiros Militar de Santa Catarina. Serviço — onde: Avenida Beira-Mar, Centro, Balneário Gaivota. Quando: "
 "terça-feira, 22 de dezembro de 2026, às 10h. Como participar: cerimônia aberta à comunidade, sem inscrição.")
VALIDADE = ("⏳ Validade deste aviso: inauguração do Posto de Guarda-Vidas Central de Balneário Gaivota marcada para "
 "terça-feira, 22/12/2026, às 10h, na Avenida Beira-Mar, Centro. Depois do ato, considere encerrado e confira a atualização mais recente.")
ASSINATURA = ("Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota e confirmação no local "
 "na manhã de 21 de dezembro. Narração: repórter do Portal LivreSom.")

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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
rec = next(d for d in dados if d["slug"] == SLUG)
assert rec["titulo"] == TITULO_ANTIGO, rec["titulo"]
assert not any(b.startswith("Correção — 21/12/2026") for b in rec["corpo"])
# corpo: validade + correção + blocos corretos anteriores (sem o bloco errado de 18/12) + assinatura
resto = [b for b in rec["corpo"][1:-1] if not b.startswith("Atualização — 18/12/2026")]
rec["titulo"] = TITULO
rec["subtitulo"] = ("Entrega das chaves é nesta terça-feira (22), às 10h, na Avenida Beira-Mar, no Centro — não nesta segunda, "
 "como informamos antes; estrutura de 160 m² tem sala de observação elevada com vista panorâmica da areia e do mar")
rec["resumo"] = ("Correção: inauguração do Posto de Guarda-Vidas Central de Balneário Gaivota é nesta terça-feira (22), às 10h, "
 "na Avenida Beira-Mar, e não nesta segunda (21)")
rec["audio"] = SLUG + "-v5.mp3"
rec["autor"] = "Maikon Cristian"; rec["autor_url"] = "/maikon.html"
rec["autor_foto"] = "/maikon-cristian-colunista-20261216-480.webp"
rec["corpo"] = [VALIDADE, CORRECAO] + resto + [ASSINATURA]
audio(SLUG + "-v5.mp3", "avocado_v2:vdc_5723_pt_br_2324b424",
      TITULO + ". " + CORRECAO + " " + ASSINATURA)
pagina = gp.render_artigo(rec, dados)
assert pagina.count('name="portal:audio"') == 1
assert SLUG + "-v5.mp3" in pagina and "segunda-feira (21), às 10h" not in pagina
CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
cards = (CARDS_CSS + '<h2 class="pl-servico-titulo">🛟 Inauguração — data corrigida</h2>'
 '<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🗓️ Terça-feira, 22/12</b><span>Às 10h — não é nesta segunda-feira (21)</span></div>'
 '<div class="pl-servico-card"><b>📍 Avenida Beira-Mar</b><span>Centro de Balneário Gaivota, na praia central</span></div>'
 '<div class="pl-servico-card"><b>🏖️ Estrutura de 160 m²</b><span>Sala de observação elevada com vista panorâmica da areia e do mar</span></div>'
 '<div class="pl-servico-card"><b>👥 Aberta à comunidade</b><span>Entrega das chaves com a Prefeitura e o Corpo de Bombeiros Militar</span></div>'
 '</div>')
marcador = "Correção — 21/12/2026 hr10:24"
assert marcador in pagina
pagina = pagina.replace(f"<p>{marcador}", cards + f"<p>{marcador}", 1)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

# Agenda: 21 dez seg -> 22 dez ter
ag = (BASE / "agenda.html").read_text(encoding="utf-8")
velho = '<div class="pl-date"><b>21</b><span>dez · seg</span></div><div><span class="pl-tag">Balneário Gaivota</span><h3>Inauguração do Posto de Guarda-Vidas Central — 10h</h3>'
novo = '<div class="pl-date"><b>22</b><span>dez · ter</span></div><div><span class="pl-tag">Balneário Gaivota</span><h3>Inauguração do Posto de Guarda-Vidas Central — 10h</h3>'
assert velho in ag
(BASE / "agenda.html").write_text(ag.replace(velho, novo, 1), encoding="utf-8")
print("agenda corrigida")

# Título antigo em cards relacionados e lista municipal (só a string do título)
for rel in ["noticias/natal-dunas-encantadas-balneario-gaivota-papai-noel.html",
            "noticias/balneario-gaivota-farmacias-antonelli-nova-unidade-avenida-interpraias.html",
            "cidades/gaivota.html"]:
    p = BASE / rel; t = p.read_text(encoding="utf-8")
    if TITULO_ANTIGO in t:
        p.write_text(t.replace(TITULO_ANTIGO, TITULO), encoding="utf-8"); print("titulo corrigido em", rel)

# sitemap.xml: lastmod da URL
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
import re
sm2 = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + SLUG + r"\.html</loc>\s*<lastmod>)[^<]+(</lastmod>)",
             r"\g<1>2026-12-21\g<2>", sm, count=1)
(BASE / "sitemap.xml").write_text(sm2, encoding="utf-8")
print("sitemap lastmod", sm2 != sm)
