#!/usr/bin/env python3
"""Atualização 26/12/2026 21h — Araranguá/Morro dos Conventos:
segundo o Portal Agora (reel das 19h45, conferido no Instagram),
leitor identificado como Gustavo comprou telhas, cumeeiras e
parafusos, entregou pessoalmente à família cuja casa reconstruída
após incêndio há cerca de 20 dias foi destelhada pelo vendaval de
hoje, doou também R$ 200 e preferiu não aparecer no vídeo de
agradecimento. Mesma URL das 20h05, histórico preservado.
Item 831 da coleta das 20h21."""
import importlib.util, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723"  # Solemn Pillar, Clima (mesma das 20h05)

slug = "ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
img = "ararangua-vendaval-arvore-casa-defesa-civil-20261226-limpo.webp"
og = "ararangua-vendaval-arvore-casa-defesa-civil-20261226-og-limpo.jpg"
audio = slug + "-v2.mp3"

# ---- cards/galeria da página vigente, preservados
pagina_anterior = (BASE / "noticias" / f"{slug}.html").read_text(encoding="utf-8")
def segmento(ancora, marca):
    i = pagina_anterior.index(ancora)
    j = pagina_anterior.rfind("</p>", 0, i)
    seg = pagina_anterior[j + 4:i] if j >= 0 else pagina_anterior[:i]
    # recorta do primeiro <style> do bloco até a âncora
    k = seg.rfind("<style>")
    assert k >= 0 and marca in seg, ancora
    return seg[k:]
cards_originais = segmento("<p>A Defesa Civil de Araranguá", "pl-servico-cards")
galeria = segmento("<p>Segundo o coordenador", "pl-galeria")

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == slug)
assert "21:00" not in json.dumps(art, ensure_ascii=False), "já atualizada"
corpo_anterior = list(art["corpo"])
assert len(corpo_anterior) == 7, len(corpo_anterior)

atualizacao = [
 "Atualização — 26/12/2026 hr21:00: a família do Morro dos Conventos, em Araranguá, cuja casa reconstruída após um incêndio foi destelhada pelo vendaval deste sábado (26), recebeu ajuda ainda neste sábado. Segundo o Portal Agora, um leitor identificado como Gustavo comprou telhas, cumeeiras e parafusos e entregou pessoalmente o material à família.",
 "Ainda segundo o Portal Agora, Gustavo também doou R$ 200 em dinheiro para ajudar nas pequenas despesas e preferiu não aparecer no vídeo de agradecimento gravado pela família. A casa havia sido reconstruída depois que a família perdeu a antiga residência em um incêndio há cerca de 20 dias, e foi parcialmente destelhada pelo vendaval de hoje, que provocou seis destelhamentos e três quedas de árvores em Araranguá, conforme o balanço da Defesa Civil municipal publicado abaixo.",
 "Serviço — onde: Morro dos Conventos, Araranguá (SC); quando: vendaval e doação neste sábado (26), divulgada pelo Portal Agora às 19h45; emergência e risco de queda de árvore ou poste: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Não se aproxime de fio caído ou poste inclinado.",
]
corpo = atualizacao + [
 "Matéria original das 20h05, preservada abaixo:",
] + corpo_anterior[:-1] + [
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Araranguá e do Portal Agora. Narração: repórter do Portal LivreSom.",
]

art.update({
 "titulo": "Araranguá: vendaval destelha 6 casas e derruba 3 árvores; leitor doa telhas e R$ 200 a família do Morro dos Conventos",
 "subtitulo": "Defesa Civil registrou seis destelhamentos e três árvores caídas neste sábado (26); segundo o Portal Agora, leitor identificado como Gustavo entregou telhas, cumeeiras e parafusos e doou R$ 200 à família que perdeu a casa em incêndio há cerca de 20 dias e teve o novo imóvel destelhado",
 "resumo": "Vendaval deste sábado (26) em Araranguá provocou seis destelhamentos e três quedas de árvores, segundo a Defesa Civil; no Morro dos Conventos, leitor doou telhas, cumeeiras, parafusos e R$ 200 à família destelhada após incêndio, segundo o Portal Agora",
 "fonte_nome": "Defesa Civil de Araranguá, 26/12/2026; Portal Agora, 26/12/2026 às 19h45",
 "fontes": [
   {"titulo": "Portal Agora: leitor doa telhas e materiais à família atingida por ventania no Morro dos Conventos, em Araranguá, 26/12/2026",
    "slug_curto": "VENTO2026-16"},
   {"titulo": "Defesa Civil de Araranguá: balanço das ocorrências do vendaval de sábado, 26/12/2026",
    "slug_curto": "VENTO2026-15"},
 ],
 "label": "🌬️ Araranguá · 26/12, 20:05 · atualizado às 21:00",
 "audio": audio, "corpo": corpo,
})

# ---- áudio novo -v2: sino 3s + silêncio 2s + narração 1.15x, voz do Clima
mp3 = BASE / "audios" / audio
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    for e, f in [("199", "um nove nove"), ("193", "um nove três"),
                 ("R$ 200", "duzentos reais"), ("Maikon", "Máikon")]:
        texto = texto.replace(e, f)
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", audio, mp3.stat().st_size)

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

pagina = gp.render_artigo(art, dados)

ancora_upd = "<p>Atualização — 26/12/2026 hr21:00:"
assert ancora_upd in pagina
bloco_upd = cards("🤝 Solidariedade no Morro dos Conventos — atualização das 21h", [
  ("🏠 Telhas doadas", "Telhas, cumeeiras e parafusos entregues pessoalmente à família, segundo o Portal Agora"),
  ("💵 R$ 200", "Doação em dinheiro para pequenas despesas, segundo o veículo"),
  ("🙈 Sem aparecer", "O doador, identificado como Gustavo, preferiu não aparecer no vídeo de agradecimento"),
  ("🔥 Incêndio há ~20 dias", "Casa reconstruída após o incêndio foi destelhada pelo vendaval deste sábado (26)"),
  ("☎️ Emergências", "Defesa Civil 199 · Corpo de Bombeiros 193"),
])
pagina = pagina.replace(ancora_upd, bloco_upd + ancora_upd, 1)

ancora_orig = "<p>A Defesa Civil de Araranguá"
assert ancora_orig in pagina
pagina = pagina.replace(ancora_orig, cards_originais + ancora_orig, 1)
ancora_coord = "<p>Segundo o coordenador"
assert ancora_coord in pagina
pagina = pagina.replace(ancora_coord, galeria + ancora_coord, 1)

pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
pagina = pagina.replace('"dateModified": "2026-12-26T20:05:00-03:00"',
                        '"dateModified": "2026-12-26T21:00:00-03:00"', 1)
assert '"dateModified": "2026-12-26T21:00:00-03:00"' in pagina
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert audio in pagina and "VENTO2026-16" in pagina and "VENTO2026-15" in pagina
assert og in pagina and "Gustavo" in pagina and "R$ 200" in pagina
assert "instagram.com/reel" not in pagina  # sem link de saída no corpo
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

# ---- catálogos locais (base = main sincronizada; push reconcilia)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
links.setdefault("VENTO2026-16", {
    "titulo": "Portal Agora: leitor doa telhas e materiais à família atingida por ventania no Morro dos Conventos, em Araranguá, 26/12/2026",
    "url": "https://www.instagram.com/reel/Dhbc9bLtWAA/",
    "materia": slug, "criado": "2026-12-26"})
(BASE / "fontes-links.json").write_text(
    json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links VENTO2026-16 ok")

import html as H
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sn = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(slug) +
            r"\.html</loc>.*?<news:title>).*?(</news:title>)",
            lambda m: m.group(1) + H.escape(art["titulo"]) + m.group(2),
            sn, count=1, flags=re.S)
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemap-news titulo ok")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{audio}"}
(BASE / "home-audio.json").write_text(
    json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug])

subprocess.run(["python3", "tools/gerar-feed.py", "--limite", "50"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
