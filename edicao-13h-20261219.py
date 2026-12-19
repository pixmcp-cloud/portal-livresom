#!/usr/bin/env python3
"""Edição horária das 13h de 19/12/2026 — Portal LivreSom (feed AMESC).
Novas: cinema de Sombrio (item 457 da coleta, programação oficial conferida)
e recesso administrativo dos Bombeiros (item 456, aviso oficial 17º BBM)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais categorias)

def capa(slug, raw):
    src = BASE / raw
    dst = BASE / "images" / (slug + ".webp")
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200 / 800
    if w / h > alvo:
        nw = int(h * alvo); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
    else:
        nh = int(w / alvo); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000:
            break
    print("capa", dst.name, dst.stat().st_size, flush=True)
    return dst.name

def audio(nome_mp3, titulo, corpo, voz):
    mp3 = BASE / "audios" / nome_mp3
    if mp3.exists():
        print("audio existe", mp3.name); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (titulo + ". " + " ".join(corpo) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    texto = texto.replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome_mp3, x.stdout[:200], flush=True)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz retornada diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
    print("audio", mp3.name, mp3.stat().st_size, flush=True)

NOVAS = [
 {
  "voz": PADRAO, "ordem": 298,
  "raw": "capas-raw-1300-20261219/media-generation-foto-jornal-stica-foto-realist-0-1547c2d5-6a0e-489d-9570-e82f0012c17c.webp",
  "slug": "sombrio-cinema-duna-parte-tres-sessao-sabado-18h-vingadores",
  "titulo": "Cinema de Sombrio exibe \"Duna: Parte Três\" neste sábado às 18h; veja a programação",
  "subtitulo": "Sessão dublada na Sala 2 do Cine + Arte, no Shopping Outlet Japonês; \"Vingadores: Doutor Destino\" tem cinco sessões hoje, incluindo 3D às 20h45",
  "resumo": "O Cine + Arte Sombrio exibe \"Duna: Parte Três\" neste sábado (19) às 18h, dublado, na Sala 2; a programação do dia ainda tem cinco sessões de \"Vingadores: Doutor Destino\"",
  "cidade": "Sombrio", "cidade_key": "sombrio",
  "categoria": "Cultura", "categoria_key": "cultura",
  "img_alt": "Sala de cinema com poltronas vermelhas e tela grande exibindo um deserto dourado de ficção científica, com espectadores assistindo",
  "fonte_nome": "Cine + Arte Sombrio",
  "label": "Cultura · Sombrio · 19/12, 13:00",
  "corpo": [
   "⏳ Validade desta agenda: programação deste sábado, 19/12/2026, no Cine + Arte Sombrio. A grade muda a cada semana; confira os horários do dia antes de sair de casa.",
   "\"Duna: Parte Três\" está em cartaz no cinema de Sombrio. Neste sábado (19), o Cine + Arte exibe o filme às 18h, dublado e em 2D, na Sala 2, segundo a programação oficial do cinema. O longa de ficção científica e aventura tem 2 horas e 30 minutos de duração e classificação indicativa de 14 anos.",
   "O filme fecha a trilogia dirigida por Denis Villeneuve e estreou nos cinemas brasileiros nesta semana. No anúncio feito neste sábado, o cinema de Sombrio chamou o público para garantir o ingresso pelo site, no link da bio do perfil oficial.",
   "Quem prefere super-heróis tem outra opção na mesma grade: \"Vingadores: Doutor Destino\", também com classificação de 14 anos e 2 horas e 35 minutos, tem cinco sessões dubladas neste sábado — às 14h10 e às 17h30 na Sala 1, às 15h e às 21h na Sala 2, e em 3D às 20h45 na Sala 1.",
   "Serviço — onde: Cine + Arte Sombrio, Rua Francisco Possamai, 1473, no Shopping Outlet Japonês, bairro Januária, em Sombrio. Quando: \"Duna: Parte Três\" neste sábado (19), às 18h; \"Vingadores: Doutor Destino\" às 14h10, 15h, 17h30, 20h45 (3D) e 21h. Como acessar: ingresso pelo site do cinema, no link da bio do perfil oficial, ou na bilheteria. O Portal LivreSom atualizará esta matéria na troca da programação semanal.",
  ],
 },
 {
  "voz": PADRAO, "ordem": 297,
  "raw": "capas-raw-1300-20261219/media-generation-foto-jornal-stica-foto-realist-0-6274a5d3-2e64-49e1-a2c1-531e2939261b.webp",
  "slug": "ararangua-bombeiros-recesso-administrativo-21-dezembro-1-janeiro-193",
  "titulo": "Bombeiros de Araranguá e do extremo sul entram em recesso administrativo de 21 de dezembro a 1º de janeiro; emergência 193 segue normal",
  "subtitulo": "Aviso do 17º Batalhão, que atende Araranguá, Sombrio e o extremo sul, vale para o expediente administrativo; atendimento de emergência pelo 193 continua normalmente",
  "resumo": "O expediente administrativo do Corpo de Bombeiros Militar fica em recesso de 21 de dezembro a 1º de janeiro, segundo aviso do 17º BBM de Araranguá; emergência pelo 193 segue normal",
  "cidade": "Araranguá", "cidade_key": "ararangua",
  "cidades_keys": ["ararangua", "sombrio"],
  "categoria": "Serviço", "categoria_key": "servico",
  "img_alt": "Quartel do Corpo de Bombeiros com viatura vermelha estacionada em frente, em rua de cidade litorânea em dia nublado",
  "fonte_nome": "17º Batalhão de Bombeiros Militar (CBMSC)",
  "label": "Serviço · Araranguá · 19/12, 13:00",
  "corpo": [
   "⏳ Validade deste aviso: recesso administrativo de 21/12/2026 a 01/01/2027 (17º Batalhão de Bombeiros Militar). Depois disso, considere encerrado e confira a atualização mais recente.",
   "Quem precisar resolver assunto administrativo com o Corpo de Bombeiros Militar no extremo sul catarinense deve se programar: de 21 de dezembro a 1º de janeiro, o expediente administrativo da corporação fica em recesso de fim de ano. O aviso foi publicado neste sábado (19) pelo 17º Batalhão de Bombeiros Militar, sediado em Araranguá e responsável pelo atendimento em Araranguá, Sombrio e nos demais municípios do extremo sul.",
   "O recesso vale só para a parte administrativa, como protocolos, vistorias e atendimentos de balcão. O atendimento de emergência continua normalmente durante todo o período: em caso de incêndio, acidente, salvamento ou qualquer ocorrência urgente, o telefone segue sendo o 193, a qualquer hora.",
   "A pausa administrativa acontece justamente na virada para a alta temporada da Operação Estação Verão, quando o efetivo operacional e os guarda-vidas reforçam o atendimento nas praias da região. Para o morador, a orientação prática é antecipar para esta semana qualquer demanda administrativa junto ao batalhão ou aos quartéis da região, e deixar o 193 para emergências.",
   "Serviço — o quê: recesso do expediente administrativo do Corpo de Bombeiros Militar. Quando: de 21 de dezembro de 2026 a 1º de janeiro de 2027. Onde: 17º BBM, em Araranguá, e quartéis do extremo sul. Emergência: 193, funcionando normalmente durante todo o recesso.",
  ],
 },
]

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slugs_existentes = {d["slug"] for d in dados}

artigos = []
for n in NOVAS:
    assert n["slug"] not in slugs_existentes, n["slug"]
    img = capa(n["slug"], n["raw"])
    art = {
        "slug": n["slug"], "titulo": n["titulo"], "subtitulo": n["subtitulo"],
        "resumo": n["resumo"], "cidade": n["cidade"], "cidade_key": n["cidade_key"],
        "cidades_keys": n.get("cidades_keys", [n["cidade_key"]]),
        "categoria": n["categoria"], "categoria_key": n["categoria_key"],
        "data": "2026-12-19", "hora": "13:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "img_alt": n["img_alt"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
        "destaque": False, "secao": "grid", "ordem": n["ordem"],
        "label": n["label"], "data_cat": "", "data_city": "",
        "corpo": n["corpo"],
    }
    audio(n["slug"] + ".mp3", art["titulo"], art["corpo"], n["voz"])
    artigos.append(art)

ids = {a["slug"] for a in artigos}
resto = [d for d in dados[1:] if d["slug"] not in ids]
dados = [dados[0]] + artigos + resto
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:7]])

for art in artigos:
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1, art["slug"]
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art in artigos:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    assert u not in sm and u not in sn
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n"
               "    <lastmod>2026-12-19</lastmod>\n"
               "    <changefreq>daily</changefreq>\n"
               "    <priority>0.8</priority>\n  </url>\n")
    sm = sm.replace("</urlset>", entrada + "</urlset>", 1)
    entrada_n = ("  <url>\n" f"    <loc>{u}</loc>\n"
                 "    <news:news>\n      <news:publication>\n"
                 "        <news:name>Portal LivreSom</news:name>\n"
                 "        <news:language>pt</news:language>\n      </news:publication>\n"
                 "      <news:publication_date>2026-12-19T13:00:00-03:00</news:publication_date>\n"
                 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
                 f"      <news:keywords>{H.escape(art['cidade'])}, {H.escape(art['categoria'])}</news:keywords>\n"
                 "    </news:news>\n  </url>\n")
    idx = sn.find("  <url>")
    assert idx > 0
    sn = sn[:idx] + entrada_n + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
print("OK edição 13h")
