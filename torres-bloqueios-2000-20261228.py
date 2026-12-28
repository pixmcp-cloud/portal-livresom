#!/usr/bin/env python3
"""Edição 20h 28/12/2026 — item 935 do coletor: bloqueios do Réveillon de Torres.
ATUALIZAÇÃO na mesma URL reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis,
fonte primária Prefeitura de Torres (nota oficial 28/12/2026, conferida ao vivo).
Áudio novo -v3 só com o fato novo (regra: atualização narra só o balanço/fato novo)."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
URL_FONTE = "https://torres.rs.gov.br/2026/12/28/utilidade-publica-prefeitura-de-torres-divulga-mapa-de-bloqueios-de-transito-na-orla-e-no-centro-para-o-reveillon-2026-2027/"
VOZ_TRANSITO = "avocado_v2:melody"  # Dynamic Sparkler

# fonte curta sequencial
x = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", "REVEILLON2026-05",
                    "Prefeitura de Torres: mapa de bloqueios de trânsito na orla e no Centro para o Réveillon 2026/2027, 28/12/2026",
                    URL_FONTE, SLUG], cwd=BASE, capture_output=True, text=True)
print(x.stdout, x.stderr); assert x.returncode == 0

PARAS = [
 "Atualização — 28/12/2026 hr20:00: a Prefeitura de Torres divulgou nesta segunda-feira (28) o mapa de bloqueios de trânsito na orla e no Centro para o Réveillon 2026/2027. As interdições temporárias começam às 2h de quinta-feira (31 de dezembro) e seguem até as 8h de sexta-feira (1º de janeiro). Durante todo o período, apenas residentes terão permissão para circular de veículo pelas vias bloqueadas, segundo a Prefeitura.",
 "Os pontos de bloqueio em cruzamentos serão: Rua Firmino Torelli com Avenida Beira-Mar; Rua Dom Pedro II com Avenida Beira-Mar; Rua Aragão Bozano com Avenida Beira-Mar; Rua Osvaldo Aranha com Avenida Beira-Mar; Rua Leonardo Truda com Avenida Beira-Mar; Rua Alexandrino de Alencar com Avenida Beira-Mar; Rua General Firmino Paim com Avenida Beira-Mar; e Rua Almirante Barroso com Avenida Ernesto Alves.",
 "Também haverá bloqueios de acesso na Rua Desembargador Vieira Pires com Avenida Beira-Mar; na Rua Borges de Medeiros com Rua José Antônio Picoral; na Rua XV de Novembro com Rua José Antônio Picoral; na Rua Marechal Deodoro com Rua XV de Novembro; na Rua XV de Novembro com Avenida Beira-Mar; e no acesso ao Morro do Farol pela Rua Alferes Ferreira Porto.",
 "Serviço — onde: orla e Centro de Torres (RS), nos cruzamentos e acessos listados acima; quando: das 2h de 31 de dezembro de 2026 às 8h de 1º de janeiro de 2027; quem circula: apenas residentes nas vias bloqueadas; como se deslocar: a Prefeitura orienta consultar o mapa oficial dos bloqueios antes de sair de casa, planejar rotas alternativas e respeitar a sinalização local. A programação completa dos shows dos dias 30 e 31 segue na atualização abaixo.",
]

# áudio só do fato novo
mp3 = BASE / "audios" / f"{SLUG}-v3.mp3"
if not mp3.exists():
    texto = ("Atualização do Portal LivreSom sobre o Réveillon de Torres. "
      "A Prefeitura de Torres divulgou nesta segunda-feira, dia vinte e oito de dezembro, o mapa de bloqueios de trânsito na orla e no Centro para a Festa da Virada. "
      "As interdições temporárias começam às duas horas da madrugada de quinta-feira, dia trinta e um de dezembro, e seguem até as oito horas da manhã de sexta-feira, dia primeiro de janeiro. "
      "Durante todo o período, apenas residentes terão permissão para circular de veículo pelas vias bloqueadas. "
      "Os bloqueios em cruzamentos ficam na Avenida Beira-Mar com as ruas Firmino Torelli, Dom Pedro Segundo, Aragão Bozano, Osvaldo Aranha, Leonardo Truda, Alexandrino de Alencar e General Firmino Paim, além da Rua Almirante Barroso com a Avenida Ernesto Alves. "
      "Também haverá bloqueios de acesso na Rua Desembargador Vieira Pires com a Beira-Mar, na Borges de Medeiros e na Quinze de Novembro com a José Antônio Picoral, na Marechal Deodoro com a Quinze de Novembro, na Quinze de Novembro com a Beira-Mar e no acesso ao Morro do Farol pela Rua Alferes Ferreira Porto. "
      "A orientação da Prefeitura é consultar o mapa oficial dos bloqueios antes de sair de casa, planejar rotas alternativas e respeitar a sinalização local. "
      "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom.")
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_TRANSITO],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "melody" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3.name, mp3.stat().st_size)

# noticias.json
n = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
d = next(e for e in n if e["slug"] == SLUG)
if not d["corpo"][0].startswith("Atualização — 28/12/2026"):
    d["corpo"] = PARAS + d["corpo"]
d["label"] = "Eventos · Torres · 11/12, 18:00 · atualizado às 20:00 de 28/12"
d["audio"] = f"{SLUG}-v3.mp3"
fontes = d.get("fontes") or [{"titulo": "Prefeitura de Torres: programação completa do Réveillon Torres 2027, dias 30 e 31 de dezembro, 26/12/2026", "slug_curto": "REVEILLON2026-04"}]
if not any(f.get("slug_curto") == "REVEILLON2026-05" for f in fontes):
    fontes.append({"titulo": "Prefeitura de Torres: mapa de bloqueios de trânsito na orla e no Centro para o Réveillon 2026/2027, 28/12/2026", "slug_curto": "REVEILLON2026-05"})
d["fontes"] = fontes
(BASE / "noticias.json").write_text(json.dumps(n, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(n), "alpha1", n[0]["slug"])

# HTML da matéria
p = BASE / "noticias" / f"{SLUG}.html"
h = p.read_text(encoding="utf-8")
h = h.replace("atualizado às 22:00 de 26/12", "atualizado às 20:00 de 28/12")
h = h.replace(f'content="/audios/{SLUG}-v2.mp3"', f'content="/audios/{SLUG}-v3.mp3"')
CARDS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
 '<h2 class="pl-servico-titulo">🚧 Bloqueios do Réveillon — atualização das 20h</h2><div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>🕑 Quando</b><span>Das 2h de quinta-feira (31/12) às 8h de sexta-feira (01/01)</span></div>'
 '<div class="pl-servico-card"><b>🏠 Quem circula</b><span>Apenas residentes nas vias bloqueadas da orla e do Centro</span></div>'
 '<div class="pl-servico-card"><b>🌊 Cruzamentos com a Beira-Mar</b><span>Firmino Torelli, Dom Pedro II, Aragão Bozano, Osvaldo Aranha, Leonardo Truda, Alexandrino de Alencar e General Firmino Paim; Almirante Barroso com Ernesto Alves</span></div>'
 '<div class="pl-servico-card"><b>⛔ Acessos bloqueados</b><span>Desembargador Vieira Pires; Borges de Medeiros e XV de Novembro com José Antônio Picoral; Marechal Deodoro com XV de Novembro; XV de Novembro com Beira-Mar; Morro do Farol pela Alferes Ferreira Porto</span></div>'
 '</div>')
# corrige typo proposital de digitação se presente
CARDS = CARDS.replace("<span>Apenas residentes", "<span>Apenas residentes")
bloco = CARDS + "".join(f"<p>{t}</p>\n        " for t in PARAS)
if "Bloqueios do Réveillon — atualização das 20h" not in h:
    marca = '<div class="artigo-corpo">'
    assert marca in h
    h = h.replace(marca, marca + "\n        " + bloco, 1)
if "REVEILLON2026-05" not in h:
    li = ('<li><span class="pl-fonte-titulo">Prefeitura de Torres: mapa de bloqueios de trânsito na orla e no Centro para o Réveillon 2026/2027, 28/12/2026</span><br>'
          '<a href="https://fonte.livresom.com/REVEILLON2026-05" target="_blank" rel="nofollow noopener">fonte.livresom.com/REVEILLON2026-05</a></li>')
    assert "</ul></section>" in h
    h = h.replace("</ul></section>", li + "</ul></section>", 1)
p.write_text(h, encoding="utf-8")
for m in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert m not in h, m
assert h.count('name="portal:audio"') == 1
print("html ok, travas zeradas")
