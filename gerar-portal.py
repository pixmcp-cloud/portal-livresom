#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gerador do Portal LivreSom — nova arquitetura (ordem permanente 10/12/2026).

Fonte única de verdade: noticias.json (todas as matérias) + site.json (LED, tempo,
vídeos, TV AMESC, emergência). O gerador produz:
  - index.html ............ página inicial (só os blocos marcados são reescritos;
                            masthead, filtros, tempo, vídeos, TV, emergência e
                            rodapé são preservados byte a byte)
  - noticias/<slug>.html . página individual permanente de cada matéria
                            (OG + canônica + JSON-LD NewsArticle + botão verde
                            Compartilhar no WhatsApp com a URL individual)
  - sitemap.xml ........... todas as páginas
  - sitemap-news.xml ...... sitemap de notícias (Google News)
  - feed.xml ............... RSS 2.0 (tools/gerar-feed.py, últimas 50)
  - app.js ................ lista breakingItens atualizada (7 mais recentes)
  - preview.html / preview-widget.html ... regenerados via gerar-preview.py
  - LOG-MESTRE.md ......... registro de cada publicação (comando add)

Uso:
  python3 gerar-portal.py build                  # regenera tudo e valida
  python3 gerar-portal.py add --titulo "..." --resumo "..." --fonte "Nome"
      --fonte-url "https://..." --cidade "Sombrio" --categoria "Polícia"
      --imagem "foto.jpg" --imagem-credito "Foto: ..." --corpo "parágrafo 1"
      --corpo "parágrafo 2" [--data 2026-12-11] [--hora 09:30] [--destaque]
      [--secao grid|escolas|lateral]
  python3 gerar-portal.py validar                # só valida o que está gerado

NUNCA publique na Hostinger, nunca toque no painel e nunca faça push no GitHub:
o deploy é feito por Git (push na main implanta sozinho) — ver monitor-cron-novo.md.
"""
import argparse
import html
import json
import pathlib
import re
import subprocess
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone

BASE = pathlib.Path(__file__).resolve().parent
SITE_URL = "https://portal.livresom.com"
NOTICIAS_JSON = BASE / "noticias.json"
SITE_JSON = BASE / "site.json"
INDEX_HTML = BASE / "index.html"
APP_JS = BASE / "app.js"
TEMPLATE_ARTIGO = BASE / "templates" / "artigo.html"
LOG_MESTRE = BASE / "LOG-MESTRE.md"
MONITOR_LOG = BASE / "monitor-log.md"

CIDADES_FILTRO = ["sombrio", "gaivota", "ararangua", "criciuma", "turvo",
                  "meleiro", "jacinto-machado", "praia-grande", "sao-joao-do-sul",
                  "ermo", "santa-rosa-do-sul", "passo-de-torres", "morro-grande",
                  "timbe-do-sul", "arroio-do-silva", "torres", "maracaja", "regiao"]

# Identidade visual HOMOLOGADA (Ordem Mestre Definitiva, 10/12/2026 — ChatGPT/
# Commander restaurou; o gerador deve reproduzir exatamente esta identidade).
# NUNCA alterar estes caminhos sem autorização expressa do proprietário.
VERSAO_IDENTIDADE = "20261210-identidade-final2"
LOGO_WEBP = f"/logo-portal.webp?v={VERSAO_IDENTIDADE}"
FAVICON_PNG = f"/favicon.png?v={VERSAO_IDENTIDADE}"
LOGO_QUADRADO_WEBP = f"/logo-quadrado.webp?v={VERSAO_IDENTIDADE}"
OG_INSTITUCIONAL = f"{SITE_URL}/portal-compartilhar.jpg?v={VERSAO_IDENTIDADE}"
# Páginas individuais feitas à mão (fora do gerador): o build NUNCA as
# regenera, e as listas automáticas (últimas, relacionadas, sitemaps) não as
# incluem — é assim na versão homologada e deve continuar assim.
PRESERVAR_PAGINAS = {"salvetti-gaivota"}


# ---------------------------------------------------------------- utilidades
def esc(s):
    return html.escape(str(s), quote=True)


def meta_description(a):
    """Meta description única por matéria (SEO, 12/12/2026): o resumo do
    registro; sem resumo, o 1º parágrafo. Acima de 160 caracteres, corta
    na última palavra inteira (o Google trunca ~155-160)."""
    texto = " ".join((a.get("resumo") or
                      (a["corpo"][0] if a.get("corpo") else "")).split())
    if len(texto) > 160:
        texto = texto[:157].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return texto


def img_alt_texto(a):
    """Alt da foto de capa: img_alt do registro; sem ele, título + cidade
    (nunca vazio — acessibilidade e busca de imagens)."""
    if a.get("img_alt"):
        return a["img_alt"]
    cidade = a.get("cidade", "")
    return f"{a['titulo']} — {cidade}" if cidade else a["titulo"]


def slugify(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t[:80] or "materia"


def municipio_key(valor):
    chave = slugify(str(valor or ""))
    chave = {"balneario-gaivota": "gaivota", "balneario-arroio-do-silva": "arroio-do-silva", "torres-rs": "torres"}.get(chave, chave)
    return chave if chave in CIDADES_FILTRO and chave != "regiao" else ""


def municipios(a):
    extras = a.get("cidades_keys", [])
    return {k for k in (municipio_key(v) for v in [a.get("cidade_key"), a.get("cidade"), a.get("data_city")] + (extras if isinstance(extras, list) else [])) if k}


def data_br(a):
    d = a["data"]  # YYYY-MM-DD
    s = f"{d[8:10]}/{d[5:7]}"
    if a.get("hora"):
        s += f", {a['hora']}"
    return s


def data_br_longa(a):
    meses = ["", "janeiro", "fevereiro", "março", "abril", "maio", "junho",
             "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    d = a["data"]
    s = f"{int(d[8:10])} de {meses[int(d[5:7])]} de {d[0:4]}"
    if a.get("hora"):
        s += f", às {a['hora']}"
    return s


def data_iso(a):
    hora = a.get("hora") or "12:00"
    return f"{a['data']}T{hora}:00-03:00"


def url_artigo(a):
    if a.get("pagina_raiz"):
        return f"{SITE_URL}/{a['slug']}.html"
    return f"{SITE_URL}/noticias/{a['slug']}.html"


def href_artigo(a):
    """Link relativo usado dentro do site (index e relacionadas)."""
    if a.get("pagina_raiz"):
        return f"{a['slug']}.html"
    return f"noticias/{a['slug']}.html"


def src_imagem(a, prefixo="images/"):
    """Caminho da imagem de capa: matérias com pagina_raiz usam o arquivo
    na raiz do site (ex.: salvetti-inauguracao.webp); as demais, images/."""
    if a.get("pagina_raiz"):
        return a["imagem"]
    return f"{prefixo}{a['imagem']}"


def label(a):
    if a.get("label"):
        return a["label"]
    cat = a.get("categoria", "")
    return f"{cat} · {a['cidade']} · {data_br(a)}"


def data_cat(a):
    if a.get("data_cat"):
        return a["data_cat"]
    if a["secao"] == "escolas":
        return "escolas"
    ck = a.get("categoria_key", "")
    if ck == "policia":
        return "policia"
    if ck == "esporte":
        return "esporte"
    if a.get("cidade_key") == "torres":
        return "torres"
    return "amesc"


def carregar():
    artigos = json.loads(NOTICIAS_JSON.read_text(encoding="utf-8"))
    site = json.loads(SITE_JSON.read_text(encoding="utf-8"))
    return artigos, site


def ordenar_grade(artigos):
    return sorted([a for a in artigos if a["secao"] == "grid"],
                  key=lambda a: a.get("ordem", 999))


def ordenar_recentes(artigos):
    return sorted(artigos,
                  key=lambda a: (a["data"], a.get("hora") or "00:00"),
                  reverse=True)


def fonte_html(a, bloco=False):
    # Ordem do Maikon (2026-12-23): corpo cita a fonte em texto, sem link de
    # saída no meio; matéria nova termina com bloco "Fontes" (título + link
    # curto próprio fonte.livresom.com/ASSUNTOANO-NN sequencial, ex.:
    # IPTU2027-01, nova aba, nofollow). Registrar antes com
    # tools/fonte_curta.py (destino em fontes-links.json). Campos:
    # "fontes": [{"titulo": ..., "slug_curto": "IPTU2027-01"}] ou
    # "fonte_curta_slug": "IPTU2027-01" (+ fonte2_curta_slug opcional).
    nome = esc(a["fonte_nome"])
    if bloco:
        itens = [(f.get("titulo") or a["fonte_nome"], f["slug_curto"])
                 for f in a.get("fontes", []) if f.get("slug_curto")]
        if not itens and a.get("fonte_curta_slug"):
            itens = [(a["fonte_nome"], a["fonte_curta_slug"])]
            if a.get("fonte2_curta_slug"):
                itens.append((a.get("fonte2_nome", "Fonte complementar"),
                              a["fonte2_curta_slug"]))
        if itens:
            import sys as _sys
            _sys.path.insert(0, str(BASE / "tools"))
            from fonte_curta import bloco_html
            return bloco_html(itens)
    partes = [f"Fonte: {nome}"]
    if a.get("fonte_extra"):
        partes.append(f' ({esc(a["fonte_extra"])})')
    return "".join(partes)


# ------------------------------------------------------- render: blocos index
def render_manchete(a):
    paras = "".join(
        f'\n        <p class="headline-lead">{esc(p)}</p>' for p in a["corpo"])
    subtitulo = (f'\n        <p class="headline-sub">{esc(a["subtitulo"])}</p>'
                 if a.get("subtitulo") else "")
    # faixa visual da manchete: campos opcionais no JSON; sem eles, usa a
    # categoria e a cidade (nunca o texto do temporal anterior)
    v_badge = a.get("visual_badge") or a.get("categoria", "")
    v_big = a.get("visual_big") or a["cidade"]
    v_sub = a.get("visual_sub") or ""
    visual_sub = (f'\n        <span class="headline-visual-sub">{esc(v_sub)}</span>'
                  if v_sub else "")
    return f"""<article class="headline" data-city="{esc(a.get('cidade_key', 'regiao'))}">
      <div class="headline-visual" aria-label="{esc(a['titulo'])}">
        <span class="headline-visual-badge">{esc(v_badge)}</span>
        <span class="headline-visual-big">{esc(v_big)}</span>{visual_sub}
      </div>
      <figure class="headline-img">
        <img src="{esc(src_imagem(a))}" alt="{esc(a.get('img_alt', a['titulo']))}" loading="lazy">
        <figcaption>{esc(a.get('imagem_credito', 'Imagem ilustrativa'))}</figcaption>
      </figure>
      <div class="headline-body">
        <span class="section-label">{esc(label(a))}</span>
        <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
        <h1><a href="{esc(href_artigo(a))}">{esc(a['titulo'])}</a></h1>{subtitulo}{paras}
        <p class="source">{fonte_html(a)}</p>
      </div>
    </article>"""


def render_card(a):
    if a.get("pagina_raiz"):
        # Cartão da matéria com página na raiz (Salvetti): reproduz exatamente
        # o cartão homologado — imagem e link na raiz, sem byline nem legenda,
        # com os textos próprios do registro (resumo_card / label_card).
        return f"""
        <article class="news-card" data-cat="{esc(data_cat(a))}" data-city="{esc(a.get('cidade_key', 'regiao'))}">
  <figure class="news-thumb"><a href="{esc(a['slug'])}.html"><img src="{esc(a['imagem'])}" alt="{esc(a.get('img_alt', a['titulo']))}" loading="lazy"></a></figure>
  <div class="news-card-body">
    <span class="section-label">{esc(a.get('label_card') or label(a))}</span>
    <h3><a href="{esc(a['slug'])}.html">{esc(a['titulo'])}</a></h3>
    <p>{esc(a.get('resumo_card') or a.get('resumo', ''))}</p>
    <p class="source">{fonte_html(a)}</p>
  </div>
</article>"""
    resumo = a["corpo"][0] if a.get("corpo") else a.get("resumo", "")
    return f"""
        <article class="news-card" data-cat="{esc(data_cat(a))}" data-city="{esc(a.get('cidade_key', 'regiao'))}">
          <figure class="news-thumb"><img src="images/{esc(a['imagem'])}" alt="{esc(a.get('img_alt', a['titulo']))}" loading="lazy"></figure>
            <p class="img-caption">{esc(a.get('imagem_credito', 'Imagem ilustrativa'))}</p>
          <div class="news-card-body">
            <span class="section-label">{esc(label(a))}</span>
            {byline_html(x)}
            <h3><a href="noticias/{esc(a['slug'])}.html">{esc(a['titulo'])}</a></h3>
            <p>{esc(resumo)}</p>
            <p class="source">{fonte_html(a)}</p>
          </div>
        </article>"""


def render_ultimas(artigos):
    itens = []
    for a in ordenar_recentes(artigos)[:50]:
        if a.get("pagina_raiz"):
            continue  # homologado: página-raiz não aparece em Últimas
        itens.append(f"""        <li data-city="{esc(a.get('cidade_key', 'regiao'))}">
          <span class="latest-time">{esc(data_br(a))}</span>
          <a href="noticias/{esc(a['slug'])}.html">{esc(a['titulo'])}</a>
          <span class="latest-source">{esc(a['fonte_nome'])}</span>
        <span class="latest-byline">Por <strong>Maikon Cristian</strong> — Portal LivreSom</span>
        </li>""")
    return "\n".join(itens)


def render_led(site):
    partes = []
    for item in site["led"]:
        partes.append(f'<span class="led-item">{esc(item)}</span><span class="led-sep">•</span>')
    return "".join(partes)


# ------------------------------------------------------------ marcadores index
MARCADORES = {
    # nome: (regex de abertura, regex de fechamento, fechar_dentro?)
    # fechar_dentro=True  -> o marcador FIM fica DEPOIS da tag de fechamento
    #                        (o bloco inclui a tag; ex.: manchete, que o
    #                        render traz completa, com </article>)
    # fechar_dentro=False -> o marcador FIM fica ANTES da tag de fechamento
    #                        (o bloco é só o conteúdo interno; ex.: os cartões
    #                        dentro do .news-grid, os <li> dentro do <ul>)
    "MANCHETE": (r'<article class="headline"[^>]*>', r"</article>", True),
    "GRADE": (r'<div class="news-grid" id="news-grid">', r"</div>", False),
    "ESCOLAS": (r'<section id="escolas"[^>]*>.*?<div class="news-grid">', r"</div>", False),
    "ULTIMAS": (r'<ul class="latest-list">', r"</ul>", False),
    "LED": (r'<div class="led-track" id="led-track">', r"</div>", False),
}


def _limite_bloco(texto, inicio_re, fim_re, fechar_dentro, comeco=0):
    """Retorna (ini, conteudo_ini, conteudo_fim) do bloco dinâmico.
    conteudo_fim é o ponto onde o marcador FIM deve ser inserido:
    depois da tag de fechamento (fechar_dentro=True) ou antes dela."""
    m = re.search(inicio_re, texto[comeco:], re.S)
    if not m:
        return None
    ini = comeco + m.start()
    fim_inicio = comeco + m.end()
    if fim_re == r"</div>":
        # conta divs aninhadas; o fim é o INÍCIO do </div> correspondente
        prof = 1
        pos = fim_inicio
        ultimo_inicio = None
        while prof > 0:
            m2 = re.search(r"</?div\b[^>]*>", texto[pos:])
            if not m2:
                return None
            if m2.group(0).startswith("</"):
                prof -= 1
                ultimo_inicio = pos + m2.start()
            else:
                prof += 1
            pos += m2.end()
        return ini, fim_inicio, ultimo_inicio
    m2 = re.search(fim_re, texto[fim_inicio:], re.S)
    if not m2:
        return None
    fim = fim_inicio + (m2.end() if fechar_dentro else m2.start())
    return ini, fim_inicio, fim


def garantir_marcadores(texto):
    """Insere <!-- GERADOR:INICIO:X --> / <!-- GERADOR:FIM:X --> ao redor dos
    blocos dinâmicos, se ainda não existirem. Idempotente."""
    for nome, (ini_re, fim_re, fechar_dentro) in MARCADORES.items():
        ini_m = f"<!-- GERADOR:INICIO:{nome} -->"
        fim_m = f"<!-- GERADOR:FIM:{nome} -->"
        if ini_m in texto:
            continue
        lim = _limite_bloco(texto, ini_re, fim_re, fechar_dentro)
        if not lim:
            raise SystemExit(f"ERRO: bloco {nome} não encontrado em index.html")
        ini, conteudo_ini, conteudo_fim = lim
        if nome in ("MANCHETE",):
            # marcadores fora do article
            texto = (texto[:ini] + ini_m + "\n" + texto[ini:conteudo_fim]
                     + "\n" + fim_m + texto[conteudo_fim:])
        else:
            texto = (texto[:conteudo_ini] + "\n" + ini_m
                     + texto[conteudo_ini:conteudo_fim]
                     + "\n" + fim_m + texto[conteudo_fim:])
    return texto


def substituir_bloco(texto, nome, novo):
    ini_m = f"<!-- GERADOR:INICIO:{nome} -->"
    fim_m = f"<!-- GERADOR:FIM:{nome} -->"
    padrao = re.compile(re.escape(ini_m) + r".*?" + re.escape(fim_m), re.S)
    if not padrao.search(texto):
        raise SystemExit(f"ERRO: marcador {nome} ausente em index.html")
    return padrao.sub(ini_m + "\n" + novo + "\n" + fim_m, texto, count=1)


# ------------------------------------------------------- render: página artigo
def relacionadas(a, artigos):
    # páginas-raiz (Salvetti) não entram nas relacionadas: na versão homologada
    # elas não aparecem aqui e seus arquivos são feitos à mão
    cands = [x for x in artigos
             if x["slug"] != a["slug"] and not x.get("pagina_raiz")]
    propria = municipios(a)
    def relevancia(x):
        return 2 * bool(propria & municipios(x)) + bool(a.get("categoria_key") and x.get("categoria_key") == a.get("categoria_key"))
    escolha = sorted(ordenar_recentes(cands), key=relevancia, reverse=True)[:3]
    cards = []
    for x in escolha:
        resumo = x["corpo"][0] if x.get("corpo") else x.get("resumo", "")
        cards.append(f"""
        <article class="news-card" data-cat="{esc(data_cat(x))}" data-city="{esc(x.get('cidade_key', 'regiao'))}">
          <figure class="news-thumb"><img src="../images/{esc(x['imagem'])}" alt="{esc(img_alt_texto(x))}" loading="lazy"></figure>
            <p class="img-caption">{esc(x.get('imagem_credito', 'Imagem ilustrativa'))}</p>
          <div class="news-card-body">
            <span class="section-label">{esc(label(x))}</span>
            <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
            <h3><a href="{esc(x['slug'])}.html">{esc(x['titulo'])}</a></h3>
            <p>{esc(resumo)}</p>
            <p class="source">{fonte_html(x)}</p>
          </div>
        </article>""")
    return "\n".join(cards)


AUTORES_COLUNISTAS = {
    "Maikon Cristian": ("/maikon.html", "/maikon-cristian-colunista-20261216-480.webp"),
    "Franco Vasconcellos e Souza": ("/franco.html", "/franco-vasconcellos-colunista-20261215-480.webp"),
    "Jorge Pimentel": ("/pimentel.html", "/jorge-pimentel-colunista-20261215-480.webp"),
}


def autor_nome(a):
    return a.get("autor") or "Maikon Cristian"


def autor_url(a):
    if a.get("autor_url"):
        return a["autor_url"]
    return AUTORES_COLUNISTAS.get(autor_nome(a), ("/autor-maikon-cristian.html", ""))[0]


def autor_foto(a):
    # Miniatura redonda do autor junto à assinatura (ordem do Maikon
    # 16/12/2026): só quando o registro declara o autor, para não
    # alterar matérias antigas em massa numa regeneração.
    if a.get("autor_foto"):
        return a["autor_foto"]
    if a.get("autor"):
        return AUTORES_COLUNISTAS.get(a["autor"], ("", ""))[1]
    return ""


def byline_html(a):
    nome = autor_nome(a)
    foto = autor_foto(a)
    img = ""
    if foto:
        img = (f'<img class="autor-miniatura" src="{esc(foto)}" '
               f'alt="{esc(nome)}" width="36" height="36" loading="lazy" '
               'style="width:36px;height:36px;border-radius:50%;'
               'object-fit:cover;object-position:center top;'
               'vertical-align:middle;margin-right:8px">')
    return (f'<p class="byline">{img}Por <a href="{esc(autor_url(a))}">'
            f'{esc(nome)}</a> — Portal LivreSom</p>')


def json_ld(a):
    img_url = f"{SITE_URL}/images/{a['imagem']}"
    dados = {
        "@context": "https://schema.org",
        "@type": "NewsArticle",
        "mainEntityOfPage": {"@type": "WebPage", "@id": url_artigo(a)},
        "headline": a["titulo"],
        "description": meta_description(a),
        "image": [img_url],
        "datePublished": data_iso(a),
        "dateModified": data_iso(a),
        "author": {"@type": "Person", "name": autor_nome(a),
                   "@id": f"{SITE_URL}{autor_url(a)}#person",
                   "url": f"{SITE_URL}{autor_url(a)}"},
        "publisher": {"@type": "NewsMediaOrganization",
                      "@id": f"{SITE_URL}/#organization",
                      "name": "Portal LivreSom",
                      "url": SITE_URL,
                      "logo": {"@type": "ImageObject",
                               "url": f"{SITE_URL}/images/logo-portal.png"},
                      "sameAs": ["https://www.instagram.com/portal.livresom/"]},
        "articleSection": a.get("categoria", ""),
        "inLanguage": "pt-BR",
    }
    return json.dumps(dados, ensure_ascii=False, indent=2)


def render_artigo(a, artigos):
    tpl = TEMPLATE_ARTIGO.read_text(encoding="utf-8")
    corpo = "".join(f"\n        <p>{esc(p)}</p>" for p in a["corpo"])
    subtitulo = (f'\n        <p class="artigo-subtitulo">{esc(a["subtitulo"])}</p>'
                 if a.get("subtitulo") else "")
    wa_texto = f"{a['titulo']} — Portal LivreSom {url_artigo(a)}"
    import urllib.parse
    wa_url = ("https://wa.me/?text="
              + urllib.parse.quote(wa_texto, safe=""))
    # Áudio narrado (contrato docs/MUSE-AUDIO.md + Ordem Mestre Editorial):
    # MP3 em /audios/<slug>.mp3, linkado por UMA meta tag no head. O leitor
    # v3 detecta a meta e mostra o player de MP3 (com fallback p/ voz do
    # aparelho). Sem MP3, sem meta — o leitor usa só a voz do aparelho.
    # NÃO inserir caixa #pl-audio aqui: o leitor v3 a cria sozinho.
    audio_nome = a.get("audio") or f"{a['slug']}.mp3"
    audio_path = BASE / "audios" / audio_nome
    if audio_path.exists():
        audio_meta = (
            f'<meta name="portal:audio" '
            f'content="/audios/{audio_nome}">'
        )
    else:
        audio_meta = ""
    tokens = {
        "{{PAGE_TITLE}}": esc(f"{a['titulo']} — Portal LivreSom"),
        "{{META_DESCRIPTION}}": esc(meta_description(a)),
        "{{CANONICAL}}": url_artigo(a),
        "{{OG_TITLE}}": esc(a["titulo"]),
        "{{OG_DESCRIPTION}}": esc(meta_description(a)),
        "{{OG_IMAGE}}": f"{SITE_URL}/images/{a['imagem']}",
        "{{OG_IMAGE_W}}": str(a.get("img_w", 1200)),
        "{{OG_IMAGE_H}}": str(a.get("img_h", 630)),
        "{{OG_URL}}": url_artigo(a),
        "{{JSON_LD}}": json_ld(a),
        "{{DATA_ISO}}": data_iso(a),
        "{{DATA_BR}}": data_br_longa(a),
        "{{CIDADE}}": esc(a["cidade"]),
        "{{CATEGORIA}}": esc(a.get("categoria", "")),
        "{{LABEL}}": esc(label(a)),
        "{{TITULO}}": esc(a["titulo"]),
        "{{SUBTITULO_HTML}}": subtitulo,
        "{{IMG_SRC}}": f"../images/{a['imagem']}",
        "{{IMG_ALT}}": esc(img_alt_texto(a)),
        "{{IMG_CREDITO}}": esc(a.get("imagem_credito",
                                     "Imagem ilustrativa")),
        "{{AUDIO_META}}": audio_meta,
        "{{CORPO_HTML}}": corpo,
        "{{FONTE_HTML}}": fonte_html(a, bloco=True),
        "{{WHATSAPP_URL}}": wa_url,
        "{{RELACIONADAS_HTML}}": relacionadas(a, artigos),
        "{{ANO}}": a["data"][:4],
    }
    # Bloco Fontes é <section>, não cabe dentro do <p class="source"> do template
    tpl = tpl.replace('<p class="source fonte-box">{{FONTE_HTML}}</p>',
                      '{{FONTE_HTML}}', 1)
    for k, v in tokens.items():
        if k not in tpl:
            print(f"AVISO: token {k} não existe no template do artigo")
        tpl = tpl.replace(k, v)
    # Acréscimos estruturais escopados (2026-12-12, lote 2): PWA (manifest +
    # theme-color) e espaço de anúncio próprio dentro da matéria, via
    # portal-extras.css/js. Template protegido NÃO é alterado; a inserção é
    # feita aqui, só em matérias geradas daqui em diante (matérias antigas
    # não são regeneradas nem têm URL/imagem tocadas).
    # Assinatura ligada à página de autor (Google News/Discover, 12/12/2026):
    # inserção escopada, template protegido intacto.
    # Link interno (SEO, 12/12/2026): a cidade do breadcrumb leva à página
    # da cidade (/cidades.html?cidade=<slug>, slugs de cidades.json).
    _slugs_cidades = {"ararangua", "arroio-do-silva", "gaivota", "criciuma",
                      "ermo", "jacinto-machado", "maracaja", "meleiro",
                      "morro-grande", "passo-de-torres", "praia-grande",
                      "santa-rosa-do-sul", "sao-joao-do-sul", "sombrio",
                      "timbe-do-sul", "torres", "turvo"}
    chave = municipio_key(a.get("cidade")) or municipio_key(a.get("cidade_key"))
    if chave in _slugs_cidades:
        tpl = tpl.replace(
            f" / {esc(a['cidade'])} / ",
            f' / <a href="/cidades/{chave}.html">'
            f"{esc(a['cidade'])}</a> / ", 1)
    tpl = tpl.replace(
        '<p class="byline">Por Maikon Cristian — Portal LivreSom</p>',
        byline_html(a), 1)
    if "portal-extras" not in tpl:
        tpl = tpl.replace(
            "</head>",
            '<meta name="robots" content="max-image-preview:large">\n'
            '<meta name="theme-color" content="#0a0a0a">\n'
            '<link rel="manifest" href="/manifest.json">\n'
            '<link rel="stylesheet" href="/portal-extras.css?v=20261213-logo1">\n'
            "</head>", 1)
        tpl = tpl.replace(
            "<!-- ============ NOTÍCIAS RELACIONADAS ============ -->",
            '<div class="pl-ad-materia" data-ad-slot="materia"></div>\n\n'
            "  <!-- ============ NOTÍCIAS RELACIONADAS ============ -->", 1)
        tpl = tpl.replace(
            "</body>",
            '<script src="/portal-extras.js?v=20261218-premium1" defer></script>\n'
            "</body>", 1)
    # Logo do topo em TODA a largura nas páginas de matéria (ordem do
    # Maikon 2026-12-11, cobrada de novo em 13/12 23:09 com print no
    # celular: logo pequena com margens = "figurinha colada"). Causa:
    # a regra existe no fim do style.css e inline na home, mas a página
    # de matéria carregava ../style.css SEM versão (cache antigo no
    # aparelho) e sem a regra inline — valia o style inline da imagem
    # (min(440px,85vw)). Correção escopada, template protegido intacto:
    # versionar o style.css e injetar a mesma regra da home no head.
    tpl = tpl.replace('href="../style.css"',
                      'href="../style.css?v=20261213-logo-largura"', 1)
    tpl = tpl.replace('href="/style.css"',
                      'href="/style.css?v=20261213-logo-largura"', 1)
    if ".masthead .logo img{width:100%" not in tpl:
        tpl = tpl.replace(
            "</head>",
            "<style>/* Logo do Portal em toda a largura do topo "
            "(ordem do Maikon 2026-12-11/13): ponta a ponta, sem "
            "margem lateral, teto de altura no desktop. */\n"
            ".masthead .logo-row{max-width:none;padding:0;}\n"
            ".masthead .logo{display:block;}\n"
            ".masthead .logo img{width:100% !important;max-width:none;"
            "height:auto;max-height:340px;object-fit:cover;"
            "object-position:center;display:block;margin:0;}\n"
            ".masthead .tagline{text-align:center;padding:10px 16px 14px;"
            "margin:0;}</style>\n</head>", 1)
    # Player: nunca mencionar IA (regra do Maikon). O texto "voz de IA"
    # vem do leitor-noticias.js (asset protegido do GPT, não alterar);
    # troca só o texto exibido, sem tocar no funcionamento do player.
    if "pl-narracao-reporter" not in tpl:
        tpl = tpl.replace(
            "</body>",
            "<script>/* pl-narracao-reporter: texto do player sem "
            "mencionar IA (regra do Maikon) */(function(){function f(){"
            "var p=document.querySelector('.pl-recorded-heading p');"
            "if(p&&/voz de IA/i.test(p.textContent))"
            "p.textContent='Narração: repórter do Portal LivreSom.';}"
            "f();if(window.MutationObserver){var o=new MutationObserver(f);"
            "o.observe(document.body,{childList:true,subtree:true});"
            "setTimeout(function(){o.disconnect();},10000);}})();</script>\n"
            "</body>", 1)
    # Contrato compartilhado: nenhuma matéria nova sai sem tema/menu oficiais.
    from tools.portal_identity import ensure_identity
    from tools.portal_player_noticia import compact_news_player
    pagina = ensure_identity(tpl)
    # Player compacto é o único padrão (Maikon, 2026-12-21): nenhuma
    # página gerada/regenerada sai com o player antigo grande.
    return compact_news_player(pagina)


# ------------------------------------------------------------ sitemaps / app.js
def render_sitemap(artigos):
    hoje = date.today().isoformat()
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
               "  <url>",
               f"    <loc>{SITE_URL}/</loc>",
               f"    <lastmod>{hoje}</lastmod>",
               "    <changefreq>hourly</changefreq>",
               "    <priority>1.0</priority>",
               "  </url>"]
    # Páginas institucionais (credibilidade/autor): sem isto, regenerar o
    # sitemap apagava expediente/autor/etc. da lista (auditoria 12/12/2026).
    for pagina in ("sobre.html", "contato.html", "anuncie.html",
                   "agenda.html", "utilidade.html", "expediente.html",
                   "autor-maikon-cristian.html", "correcoes.html",
                   "privacidade.html", "transparencia-ia.html",
                   "cidades.html", "horoscopo.html", "videos.html",
                   "tempo.html"):
        linhas += ["  <url>",
                   f"    <loc>{SITE_URL}/{pagina}</loc>",
                   f"    <lastmod>{hoje}</lastmod>",
                   "    <changefreq>weekly</changefreq>",
                   "    <priority>0.5</priority>",
                   "  </url>"]
    for a in ordenar_recentes(artigos):
        # página-raiz entra no sitemap com a URL raiz (reconciliação 10/12)
        linhas += ["  <url>",
                    f"    <loc>{url_artigo(a)}</loc>",
                    f"    <lastmod>{a['data']}</lastmod>",
                    "    <changefreq>weekly</changefreq>",
                    "    <priority>0.8</priority>",
                    "  </url>"]
    for chave in sorted({k for a in artigos for k in municipios(a)}):
        if (BASE / "cidades" / f"{chave}.html").is_file():
            linhas += ["  <url>", f"    <loc>{SITE_URL}/cidades/{chave}.html</loc>", "  </url>"]
    linhas.append("</urlset>")
    return "\n".join(linhas) + "\n"


def render_sitemap_news(artigos):
    # REGRA GOOGLE NEWS (auditoria 12/12/2026, docs/GOOGLE-NEWS-DISCOVER.md):
    # sitemap de notícias leva SÓ as últimas 48h, no máximo 1.000 URLs,
    # com news:publication_date ORIGINAL da matéria. Matéria antiga sai
    # daqui (continua no sitemap.xml geral e na página permanente).
    # Regenerar a cada edição junto com o noticias.json.
    agora = datetime.now(timezone(timedelta(hours=-3)))
    corte = agora - timedelta(hours=48)
    recentes = []
    for a in ordenar_recentes(artigos):
        publicado = datetime.fromisoformat(data_iso(a))
        if corte <= publicado <= agora:
            recentes.append(a)
    recentes = recentes[:1000]
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
               'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">']
    for a in recentes:
        # página-raiz entra no sitemap de notícias com a URL raiz (reconciliação 10/12)
        linhas += ["  <url>",
                    f"    <loc>{url_artigo(a)}</loc>",
                    "    <news:news>",
                    "      <news:publication>",
                    "        <news:name>Portal LivreSom</news:name>",
                    "        <news:language>pt</news:language>",
                    "      </news:publication>",
                    f"      <news:publication_date>{data_iso(a)}</news:publication_date>",
                    f"      <news:title>{esc(a['titulo'])}</news:title>",
                    f"      <news:keywords>{esc(a['cidade'])}, {esc(a.get('categoria', ''))}</news:keywords>",
                    "    </news:news>",
                    "  </url>"]
    linhas.append("</urlset>")
    return "\n".join(linhas) + "\n"


def atualizar_app_js(artigos):
    js = APP_JS.read_text(encoding="utf-8")
    titulos = [a["titulo"] for a in ordenar_recentes(artigos)[:7]]
    novo = ("var breakingItens = [\n"
            + ",\n".join("    " + json.dumps(t, ensure_ascii=False)
                         for t in titulos)
            + "\n  ];")
    js2, n = re.subn(r"var breakingItens = \[.*?\];", novo, js, count=1, flags=re.S)
    if n != 1:
        raise SystemExit("ERRO: breakingItens não encontrado em app.js")
    APP_JS.write_text(js2, encoding="utf-8")
    return titulos[0]


# ------------------------------------------------------------------- build
def bloquear_geracao_legada():
    raise SystemExit("BLOQUEADO: build/add integral aposentado; template legado ausente e layout protegido. "
                     "Crie a página individual e atualize o catálogo/sitemaps pelo fluxo Muse; "
                     "execute python tools/editorial_municipal.py. Sem alterações realizadas.")


def build():
    bloquear_geracao_legada()
    artigos, site = carregar()
    print(f"{len(artigos)} matérias em noticias.json")
    # 1. index.html (só blocos marcados)
    texto = INDEX_HTML.read_text(encoding="utf-8")
    texto = garantir_marcadores(texto)
    destaque = next((a for a in artigos if a.get("destaque")), None)
    if not destaque:
        raise SystemExit("ERRO: nenhuma matéria com destaque=true")
    # matérias com página na raiz (Salvetti) abrem a grade — é assim na
    # versão homologada (cartão em primeiro lugar) e deve continuar assim
    grade = ([a for a in artigos if a.get("pagina_raiz")]
             + ordenar_grade(artigos))
    escolas = sorted([a for a in artigos if a["secao"] == "escolas"],
                     key=lambda a: a.get("ordem", 999))
    # grade: cartões de página-raiz primeiro; o cartão seguinte a um cartão
    # de página-raiz perde o recuo inicial — é assim no arquivo homologado
    # (artefato da inserção manual do cartão Salvetti; sem efeito visual) e
    # o gerador reproduz o arquivo byte a byte para o teste de regressão
    partes_grade = []
    anterior_raiz = False
    for a in grade:
        if a.get("destaque"):
            continue
        c = render_card(a)
        if anterior_raiz:
            c = c.replace("\n        <article", "\n<article", 1)
        partes_grade.append(c)
        anterior_raiz = bool(a.get("pagina_raiz"))
    texto = substituir_bloco(texto, "MANCHETE", render_manchete(destaque))
    texto = substituir_bloco(texto, "GRADE", "".join(partes_grade))
    texto = substituir_bloco(texto, "ESCOLAS",
                             "".join(render_card(a) for a in escolas))
    texto = substituir_bloco(texto, "ULTIMAS", render_ultimas(artigos))
    texto = substituir_bloco(texto, "LED", render_led(site))
    # breaking inicial = 1º item da rotação
    primeiro = ordenar_recentes(artigos)[0]["titulo"]
    texto2, n = re.subn(
        r'(<span class="breaking-text" id="breaking-text">)[^<]*(</span>)',
        r"\g<1>" + esc(primeiro) + r"\g<2>", texto, count=1)
    if n != 1:
        raise SystemExit("ERRO: breaking-text não encontrado em index.html")
    texto = texto2
    # rodapé: data de atualização = data da matéria mais recente
    mais_recente = ordenar_recentes(artigos)[0]["data"]
    d = mais_recente
    texto, n = re.subn(r"Conteúdo atualizado em \d{2}/\d{2}/\d{4}",
                        f"Conteúdo atualizado em {d[8:10]}/{d[5:7]}/{d[0:4]}",
                        texto, count=1)
    INDEX_HTML.write_text(texto, encoding="utf-8")
    print("index.html atualizado (manchete, grade, escolas, últimas, LED, breaking)")

    # 2. páginas individuais (exceto as feitas à mão — PRESERVAR_PAGINAS)
    pasta = BASE / "noticias"
    pasta.mkdir(exist_ok=True)
    geradas = 0
    for a in artigos:
        if a["slug"] in PRESERVAR_PAGINAS:
            continue  # página feita à mão (Salvetti): nunca regenerar
        (pasta / f"{a['slug']}.html").write_text(
            render_artigo(a, artigos), encoding="utf-8")
        geradas += 1
    print(f"noticias/: {geradas} páginas individuais geradas "
          f"(+ {len(PRESERVAR_PAGINAS)} preservadas à mão)")

    # 3. sitemaps + robots
    (BASE / "sitemap.xml").write_text(render_sitemap(artigos), encoding="utf-8")
    (BASE / "sitemap-news.xml").write_text(render_sitemap_news(artigos),
                                           encoding="utf-8")
    (BASE / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
        f"Sitemap: {SITE_URL}/sitemap-news.xml\n", encoding="utf-8")
    print("sitemap.xml, sitemap-news.xml e robots.txt gerados")
    # 3b. RSS (feed.xml) — mesmo noticias.json, via tools/gerar-feed.py
    subprocess.run([sys.executable, str(BASE / "tools" / "gerar-feed.py")],
                   check=True, cwd=str(BASE))

    # 4. app.js (breaking)
    atualizar_app_js(artigos)
    print("app.js: breakingItens atualizado (7 mais recentes)")

    # 5. previews
    subprocess.run([sys.executable, str(BASE / "gerar-preview.py")],
                   check=True, cwd=str(BASE))
    return artigos


# ---------------------------------------------------------------- validação
def validar(artigos=None):
    if artigos is None:
        artigos, _ = carregar()
    erros, avisos = [], []

    slugs = [a["slug"] for a in artigos]
    if len(slugs) != len(set(slugs)):
        erros.append("slugs duplicados em noticias.json")
    # SEO (12/12/2026): título e meta description únicos por matéria
    for campo in ("titulo", "resumo"):
        vals = [a.get(campo, "") for a in artigos if a.get(campo)]
        if len(vals) != len(set(vals)):
            erros.append(f"{campo} duplicado em noticias.json "
                         "(título/description devem ser únicos)")
    for a in artigos:
        if len(a.get("resumo") or "") > 160:
            avisos.append(f"{a['slug']}: resumo com "
                          f"{len(a['resumo'])} caracteres (>160; a meta "
                          "description é cortada na geração)")
        if not a.get("img_alt"):
            avisos.append(f"{a['slug']}: sem img_alt no registro "
                          "(alt gerado do título + cidade)")
    for a in artigos:
        raiz = bool(a.get("pagina_raiz"))
        for campo in ("titulo", "resumo", "fonte_nome",
                      "cidade", "categoria", "data", "imagem"):
            if not a.get(campo):
                erros.append(f"{a['slug']}: campo vazio: {campo}")
        # fonte_url pode ser vazia (fonte creditada sem link — texto puro)
        img_caminho = (BASE / a["imagem"]) if raiz else (BASE / "images" / a["imagem"])
        if not img_caminho.exists():
            erros.append(f"{a['slug']}: imagem não existe: "
                         f"{a['imagem'] if raiz else 'images/' + a['imagem']}")
        if not a.get("corpo"):
            erros.append(f"{a['slug']}: sem texto (corpo vazio)")
        pagina = BASE / "noticias" / f"{a['slug']}.html"
        if not pagina.exists():
            erros.append(f"{a['slug']}: página individual não gerada")
            continue
        txt = pagina.read_text(encoding="utf-8")
        tags_obrig = ("og:title", "og:description", "og:image", "og:url",
                      "canonical", "wa.me/?text=")
        if not raiz:
            # páginas feitas à mão (Salvetti) não têm JSON-LD NewsArticle nem
            # article:published_time/twitter:image — não exigir deles
            tags_obrig += ("NewsArticle", "article:published_time",
                           "twitter:image")
        for tag in tags_obrig:
            if tag not in txt:
                erros.append(f"{a['slug']}: falta {tag} na página individual")
        if "{{" in txt or "}}" in txt:
            erros.append(f"{a['slug']}: token {{...}} não substituído na página")
        link_esperado = (f"{a['slug']}.html" if raiz
                         else f"noticias/{a['slug']}.html")
        if link_esperado not in INDEX_HTML.read_text(encoding="utf-8"):
            erros.append(f"{a['slug']}: index.html não linka a página individual")

    # links internos de index.html e das matérias
    def checar_links(caminho, prefixo=""):
        txt = caminho.read_text(encoding="utf-8")
        for href in re.findall(r'(?:href|src)="([^"]+)"', txt):
            if href.startswith(("http", "https:", "mailto:", "#", "data:",
                                "tel:", "javascript:")):
                continue
            ref = href.split("#")[0].split("?")[0]
            if not ref:
                continue
            # caminhos absolutos na raiz do site (ex.: /favicon.png,
            # /logo-portal.webp) resolvem a partir da base do portal
            alvo = (BASE / ref.lstrip("/")) if ref.startswith("/") \
                else (caminho.parent / ref)
            if not alvo.exists():
                erros.append(f"{prefixo}{caminho.name}: link quebrado: {href}")

    checar_links(INDEX_HTML, "index: ")
    for p in sorted((BASE / "noticias").glob("*.html")):
        checar_links(p, "noticia: ")

    # sitemaps
    import xml.etree.ElementTree as ET
    for nome in ("sitemap.xml", "sitemap-news.xml"):
        try:
            ET.parse(BASE / nome)
        except Exception as e:
            erros.append(f"{nome}: XML inválido: {e}")
    sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
    for a in artigos:
        # página-raiz também deve estar no sitemap (URL raiz)
        if url_artigo(a) not in sm:
            erros.append(f"sitemap.xml não inclui {a['slug']}")

    # identidade homologada + Salvetti (Ordem Mestre Definitiva §13)
    idx = INDEX_HTML.read_text(encoding="utf-8")
    if "/logo-portal.webp" not in idx:
        erros.append("index.html sem o logotipo oficial (logo-portal.webp)")
    if idx.count('class="city-btn') < 17:
        erros.append("index.html com menos de 17 botões de cidade")
    if "salvetti-gaivota.html" not in idx:
        erros.append("index.html sem o cartão da reportagem Salvetti")
    for protegido in ("salvetti-gaivota.html",
                      "noticias/salvetti-gaivota.html",
                      "logo-portal.webp", "logo-quadrado.webp",
                      "favicon.png", "favicon.ico", "portal-compartilhar.jpg",
                      "salvetti-inauguracao.webp", "salvetti-cerimonia.webp",
                      "salvetti-compartilhar.jpg", "salvetti-video.mp4"):
        if not (BASE / protegido).exists():
            erros.append(f"arquivo oficial ausente: {protegido}")
    for proibido in ("logo-portal-branco", "og-portal.jpg", "favicon-192",
                     "images/apple-touch-icon.png", "logo-img", ">PL<"):
        if proibido in idx:
            erros.append(f"index.html contém referência provisória: {proibido}")

    # HTML/JS balanceados (index + páginas individuais)
    for nome in ("index.html",):
        txt = (BASE / nome).read_text(encoding="utf-8")
        for tag in ("html", "head", "body", "header", "main", "footer",
                    "article", "section", "div", "ul", "figure"):
            abertos = len(re.findall(rf"<{tag}[\s>]", txt))
            fechados = txt.count(f"</{tag}>")
            if abertos != fechados:
                erros.append(f"{nome}: tag <{tag}> desbalanceada "
                             f"({abertos} aberturas, {fechados} fechamentos)")
    for p in sorted((BASE / "noticias").glob("*.html")):
        txt = p.read_text(encoding="utf-8")
        for tag in ("html", "head", "body", "article", "section", "div",
                    "ul", "figure"):
            abertos = len(re.findall(rf"<{tag}[\s>]", txt))
            fechados = txt.count(f"</{tag}>")
            if abertos != fechados:
                erros.append(f"noticias/{p.name}: tag <{tag}> desbalanceada "
                             f"({abertos} aberturas, {fechados} fechamentos)")
    css = (BASE / "style.css").read_text(encoding="utf-8")
    if css.count("{") != css.count("}"):
        erros.append("style.css: chaves desbalanceadas")
    try:
        subprocess.run(["node", "--check", str(APP_JS)],
                       check=True, capture_output=True)
    except Exception:
        # node pode não existir; checagem simples de chaves/parênteses
        js = APP_JS.read_text(encoding="utf-8")
        for ab, fc in (("{", "}"), ("(", ")"), ("[", "]")):
            if js.count(ab) != js.count(fc):
                erros.append(f"app.js: {ab}{fc} desbalanceados")

    # mobile: sem rolagem horizontal
    if "overflow-x: hidden" not in css:
        avisos.append("style.css sem overflow-x: hidden no body")

    print(f"Validação: {len(artigos)} matérias, {len(erros)} erros, "
          f"{len(avisos)} avisos")
    for e in erros:
        print("  ERRO:", e)
    for a in avisos:
        print("  AVISO:", a)
    return not erros


# ---------------------------------------------------------------------- add
def add(args):
    bloquear_geracao_legada()
    artigos, _ = carregar()
    slug = slugify(args.titulo)
    if slug in PRESERVAR_PAGINAS:
        raise SystemExit(f"ERRO: slug protegido (página feita à mão): {slug}")
    if any(a["slug"] == slug for a in artigos):
        raise SystemExit(f"ERRO: slug já existe: {slug}")
    if not (BASE / "images" / args.imagem).exists():
        raise SystemExit(f"ERRO: imagem não existe: images/{args.imagem}")
    try:
        from PIL import Image
        w, h = Image.open(BASE / "images" / args.imagem).size
    except Exception:
        w, h = 1200, 630
    hoje = date.today().isoformat()
    extras_invalidas = [v for v in args.cidade_extra if not municipio_key(v)]
    if extras_invalidas:
        raise SystemExit("ERRO: município adicional desconhecido: " + ", ".join(extras_invalidas))
    cidade_key = municipio_key(args.cidade) or "regiao"
    if cidade_key not in CIDADES_FILTRO:
        print(f"AVISO: cidade '{args.cidade}' fora do filtro "
              f"({', '.join(CIDADES_FILTRO)}); usando 'regiao'")
        cidade_key = "regiao"
    novo = {
        "slug": slug,
        "titulo": args.titulo,
        "subtitulo": args.subtitulo or "",
        "cidade": args.cidade,
        "cidade_key": cidade_key,
        "cidades_keys": sorted({municipio_key(v) for v in args.cidade_extra if municipio_key(v)}),
        "categoria": args.categoria,
        "categoria_key": slugify(args.categoria),
        "data": args.data or hoje,
        "hora": args.hora,
        "resumo": args.resumo,
        "imagem": args.imagem,
        "img_w": w,
        "img_h": h,
        "imagem_credito": args.imagem_credito or "Imagem ilustrativa",
        "imagem_tipo": ("ilustrativa"
                        if (args.imagem_credito or "Imagem ilustrativa")
                        == "Imagem ilustrativa" else "foto"),
        "corpo": list(args.corpo),
        "fonte_nome": args.fonte,
        "fonte_url": args.fonte_url,
        "destaque": bool(args.destaque),
        "secao": args.secao,
        "ordem": 0,
    }
    if args.visual_badge:
        novo["visual_badge"] = args.visual_badge
    if args.visual_big:
        novo["visual_big"] = args.visual_big
    if args.visual_sub:
        novo["visual_sub"] = args.visual_sub
    if args.destaque:
        for a in artigos:
            a["destaque"] = False
    # renumera a grade: nova matéria no topo (posição 0 se destaque, 1 se não)
    grade = [a for a in artigos if a["secao"] == "grid"]
    grade.sort(key=lambda a: a.get("ordem", 999))
    if novo["secao"] == "grid":
        pos = 0 if novo["destaque"] else 1
        grade.insert(min(pos, len(grade)), novo)
        for i, a in enumerate(grade):
            a["ordem"] = i
        artigos = [a for a in artigos if a["secao"] != "grid"] + grade
    else:
        novo["ordem"] = max([a.get("ordem", 0) for a in artigos
                             if a["secao"] == novo["secao"]], default=-1) + 1
        artigos.append(novo)
    NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(f"Matéria adicionada: {slug} ({novo['data']}"
          f"{' ' + novo['hora'] if novo['hora'] else ''})")
    build()
    if not validar(artigos):
        raise SystemExit("ERRO: validação falhou após adicionar a matéria")
    # LOG-MESTRE + monitor-log
    from datetime import date, datetime, timedelta, timezonetime
    agora = datetime.now().strftime("%d/%m/%Y — %H:%M")
    entrada = (f"\n## {agora} — nova matéria (gerar-portal.py add)\n\n"
               f"- **{novo['titulo']}** — {novo['fonte_nome']}, "
               f"{novo['data']}{' ' + novo['hora'] if novo['hora'] else ''}\n"
               f"- URL individual: {url_artigo(novo)}\n"
               f"- Cidade: {novo['cidade']} · Categoria: {novo['categoria']} · "
               f"Imagem: images/{novo['imagem']} ({novo['imagem_credito']})\n"
               f"- Validação: OK (HTML/JS, links, OG, sitemaps)\n")
    with open(LOG_MESTRE, "a", encoding="utf-8") as f:
        f.write(entrada)
    with open(MONITOR_LOG, "a", encoding="utf-8") as f:
        f.write(f"\n## {agora}\n\n**Novidade adicionada ao portal (1):**\n"
                f"1. {novo['titulo']} — {novo['fonte_nome']}, "
                f"{novo['data']}{' ' + novo['hora'] if novo['hora'] else ''} "
                f"(página individual: noticias/{slug}.html).\n"
                f"- Previews regenerados e validados.\n"
                f"- NÃO publicado na Hostinger (upload separado) e painel não tocado.\n")
    print(f"URL individual: {url_artigo(novo)}")
    print("LOG-MESTRE.md e monitor-log.md atualizados")


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Gerador do Portal LivreSom")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build", help="legado bloqueado: use finalizar-edicao")
    sub.add_parser("validar", help="guard oficial e SEO municipal, somente leitura")
    sub.add_parser("finalizar-edicao", help="atualização incremental local e guard oficial")
    pa = sub.add_parser("add", help="legado bloqueado: siga o fluxo Muse")
    pa.add_argument("--titulo", required=True)
    pa.add_argument("--resumo", required=True)
    pa.add_argument("--fonte", required=True)
    pa.add_argument("--fonte-url", required=True)
    pa.add_argument("--cidade", required=True)
    pa.add_argument("--cidade-extra", action="append", default=[], help="Município adicional confirmado; repetir para cada município")
    pa.add_argument("--categoria", required=True)
    pa.add_argument("--imagem", required=True)
    pa.add_argument("--imagem-credito", default="Imagem ilustrativa")
    pa.add_argument("--corpo", required=True, action="append",
                    help="um parágrafo por ocorrência; repita para mais")
    pa.add_argument("--subtitulo", default="")
    pa.add_argument("--data", default=None, help="AAAA-MM-DD (padrão: hoje)")
    pa.add_argument("--hora", default=None, help="HH:MM")
    pa.add_argument("--destaque", action="store_true")
    pa.add_argument("--visual-badge", default=None,
                    help="texto da faixa da manchete (só com --destaque)")
    pa.add_argument("--visual-big", default=None,
                    help="título grande da faixa da manchete")
    pa.add_argument("--visual-sub", default=None,
                    help="subtítulo da faixa da manchete")
    pa.add_argument("--secao", default="grid",
                    choices=["grid", "escolas", "lateral"])
    args = ap.parse_args()
    if args.cmd == "build":
        artigos = build()
        ok = validar(artigos)
        sys.exit(0 if ok else 1)
    if args.cmd == "validar":
        sys.exit(subprocess.call([sys.executable, str(BASE / "tools" / "editorial_municipal.py"), "--check"], cwd=BASE))
    if args.cmd == "finalizar-edicao":
        sys.exit(subprocess.call([sys.executable, str(BASE / "tools" / "editorial_municipal.py")], cwd=BASE))
    if args.cmd == "add":
        add(args)


if __name__ == "__main__":
    main()
