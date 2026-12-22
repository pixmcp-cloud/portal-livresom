#!/usr/bin/env python3
"""Gerador editorial automático de matéria de coluna — Portal LivreSom.

Ordem do titular (16/12/2026): quando o colunista põe foto e matéria
(pacote aprovado exportado do editor), a página sai formatada e
profissional no padrão da Muse, com timbre no final:
"Opinião e visão pessoal do colunista."

Uso:
  python3 tools/gerar-coluna.py pacote.json [--raiz .]
  python3 tools/gerar-coluna.py --atualizar-audio AUTOR SLUG audios/versao.mp3 [--raiz .]

Pacote (JSON) — campos obrigatórios:
  autor      slug do colunista em colunas.json (maikon|franco|pimentel)
  titulo     título da coluna
  subtitulo  linha fina (resumo)
  texto      texto integral: parágrafos separados por linha em branco;
             linha começando com "## " vira subtítulo
  foto       caminho da foto da matéria (relativo à raiz), já inédita
  legenda    legenda da foto
  credito    crédito da foto (obrigatório)
  data       AAAA-MM-DD (data de publicação)
Opcionais:
  slug       slug do artigo (padrão: derivado do título)
  numero     número da coluna (padrão: próximo do autor)
  audio      opcional na publicação: sem MP3 o mesmo player usa a voz provisória
             do aparelho; o MP3 revisado é na voz do Brasil e Mundo
             (Astonished Cello, avocado_v2:vd2_suave_cello; ordem do
             titular 16/12/2026, nunca voz padrão robótica), sino 3s +
             1.15x, fechamento "Narração: repórter do Portal LivreSom."
  og         imagem OG 1200x630 (padrão: a foto)
  alt        texto alternativo da foto (padrão: legenda)

Efeitos (sem edição manual de HTML):
  1. gera <autor>/<slug>.html no padrão homologado das colunas;
  2. insere o cartão no topo do feed "Ler a coluna" da página do autor
     (o catálogo "Artigos" lê esses cartões — nomes clicáveis, sem digitar);
  3. atualiza "Última coluna" no card de colunistas.html;
  4. registra em colunas.json (arquivo do colunista).
Fora do feed de notícias e do RSS regional, por construção.
Não implementa painel/autenticação/publicação automática: consome o
pacote já aprovado e exportado; quem publica é a rotina editorial.
"""
import argparse, html, json, re, sys, unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path

TIMBRE = "Opinião e visão pessoal do colunista."
WPP = "https://wa.me/5548999951729?text="
# Patrocínio da coluna: automático pelo publicidade.json (ver patrocinio_html).

CSS = """
.fr-wrap{max-width:980px;margin:auto;padding:24px 16px 52px;line-height:1.65}
.fr-kicker{font-weight:900;letter-spacing:.14em;color:#cc0000;text-transform:uppercase;font-size:13px;margin:0 0 8px}
.fr-wrap h1{font-size:clamp(32px,5.4vw,54px);line-height:1.08;margin:0 0 12px}
.fr-sub{font-size:clamp(18px,2.8vw,22px);line-height:1.45;opacity:.88;margin:0 0 16px}
.fr-byline{display:flex;align-items:center;gap:12px;margin:0 0 6px;font-weight:700}
.fr-byline img{width:52px;height:52px;object-fit:cover;border-radius:50%;box-shadow:0 4px 14px rgba(0,0,0,.25)}
.fr-wrap h2{margin:34px 0 10px;font-size:clamp(21px,3.6vw,28px)}
.fr-wrap p{margin:11px 0;font-size:17px}
.fr-acoes{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin:26px 0 6px}
.fr-btn{display:inline-flex;align-items:center;justify-content:center;gap:9px;background:linear-gradient(135deg,#128c4b,#1faa55);color:#fff!important;font-weight:700;font-size:15px;text-decoration:none;padding:12px 22px;border-radius:999px;box-shadow:0 6px 18px rgba(18,140,75,.35);border:0;cursor:pointer;font-family:inherit}
.fr-btn-azul{background:linear-gradient(135deg,#1450a0,#1d6fd1);box-shadow:0 6px 18px rgba(20,80,160,.35)}
.fr-voltar{text-align:center;margin:22px 0 0;font-weight:700}
.cl-capa{margin:18px 0 8px}.cl-capa img{display:block;width:100%;height:auto;border-radius:16px;box-shadow:0 14px 34px rgba(0,0,0,.22)}
.cl-leg{font-size:14px;opacity:.8;margin:6px 2px 0}
.cl-opiniao{border:1px solid #8886;border-left:5px solid #cc0000;border-radius:12px;padding:12px 16px;margin:16px 0;font-size:15px}
.cl-audio{margin:18px 0}.cl-audio audio{width:100%}
.cl-assina{margin-top:30px;padding-top:16px;border-top:1px solid #8886;font-weight:700}
.cl-timbre{margin:26px 0 6px;padding:16px 20px;border:1px solid rgba(212,175,55,.55);border-radius:14px;text-align:center;background:linear-gradient(135deg,rgba(212,175,55,.12),transparent 65%)}
.cl-timbre p{margin:0;font-size:16px;font-style:italic}
.cl-timbre strong{font-style:normal;letter-spacing:.04em}
.cl-patrocinio{border:1px solid rgba(128,128,128,.35);border-radius:14px;padding:18px 20px;margin:30px 0 6px;text-align:center}
.cl-patrocinio-rotulo{margin:0 0 8px;font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;opacity:.65}
.cl-patrocinio p{margin:0 auto 10px;max-width:640px}
.cl-patrocinio-acao{margin:14px 0 2px!important}
.cl-wpp-icone{width:52px;height:52px;padding:0;border-radius:50%}.cl-patrocinio-banner{display:block;margin:4px auto 10px;max-width:860px}.cl-patrocinio-banner img{display:block;width:100%;height:auto;object-fit:contain;border-radius:12px;box-shadow:0 10px 26px rgba(0,0,0,.25)}.cl-patrocinio-nome{font-size:19px;font-weight:900;margin:0 auto 4px!important}
"""

WPP_SVG = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" '
           'aria-hidden="true" style="flex:none"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2Zm5.4 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1.1 2.2 1.4 2.5 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.3Z"/></svg>')


def slugify(texto):
    t = unicodedata.normalize("NFD", texto.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t[:80].strip("-")


def esc(s):
    return html.escape(str(s), quote=True)


def patrocinio_html(raiz, autor_slug, nome):
    """REGRA PERMANENTE (Maikon, 17/12/2026 22:50): coluna nova de
    colunista com patrocinador vigente nasce com as publicidades
    AUTOMÁTICAS (banner grande aqui + rodapé alternando patrocinador/
    jingle via portal-extras.js), sem ordem nem correção manual e sem
    o convite genérico. O patrocinador vive no publicidade.json:
    anúncio com "patrocinador_coluna": "<slug>" e espaço
    "coluna-<slug>", respeitada a validade (vencida sem pagamento
    confirmado pelo Maikon, volta o convite genérico)."""
    try:
        dados = json.loads((raiz / "publicidade.json").read_text(encoding="utf-8"))
    except Exception:
        dados = {}
    agora = datetime.now(timezone.utc)
    for ad in dados.get("anuncios", []):
        if ad.get("patrocinador_coluna") != autor_slug or ad.get("ativo") is False:
            continue
        vigente = True
        for campo, sinal in (("validade_de", 1), ("validade_ate", -1)):
            if ad.get(campo):
                try:
                    limite = datetime.fromisoformat(ad[campo])
                except ValueError:
                    continue
                if sinal > 0 and agora < limite:
                    vigente = False
                if sinal < 0 and agora > limite:
                    vigente = False
        if not vigente:
            continue
        img = ""
        if ad.get("imagem"):
            srcset = f' srcset="{esc(ad["srcset"])}"' if ad.get("srcset") else ""
            img = (f'<img src="{esc(ad["imagem"])}"{srcset} '
                   f'sizes="(max-width:900px) 100vw, 860px" width="1200" '
                   f'height="337" loading="lazy" alt="{esc(ad.get("alt") or ad.get("titulo", ""))}">')
        sub = f"<p>{esc(ad['sub'])} Toque no banner e conheça.</p>" if ad.get("sub") else ""
        return (f'<section class="cl-patrocinio" data-patrocinio-anuncio="{esc(ad["id"])}" '
                f'data-colunista-nome="{esc(nome)}" aria-label="Patrocínio da coluna">'
                f'<p class="cl-patrocinio-rotulo">{esc(ad.get("rotulo") or "Patrocínio da coluna")}</p>'
                f'<a class="cl-patrocinio-banner" href="{esc(ad["href"])}" rel="sponsored" '
                f'aria-label="Patrocínio da coluna: {esc(ad.get("titulo", ""))} — conhecer">{img}</a>'
                f'<p class="cl-patrocinio-nome">{esc(ad.get("titulo", ""))}</p>{sub}</section>')
    return (f"""<section class="cl-patrocinio" data-colunista-nome="{esc(nome)}" aria-label="Patrocínio da coluna"><p class="cl-patrocinio-rotulo">Patrocínio da coluna</p><p><strong>Patrocine esta coluna.</strong> Sua marca toda semana ao lado de {esc(nome.split()[0])}, bem aqui no rodapé de cada artigo.</p><p class="cl-patrocinio-acao"><a class="fr-btn cl-wpp-icone" href="{WPP}Ol%C3%A1%2C%20Portal%20LivreSom%21%20Quero%20saber%20sobre%20patrocinar%20a%20coluna%20de%20{esc(nome.replace(' ', '%20'))}." target="_blank" rel="noopener" aria-label="Falar com a redação sobre patrocinar a coluna de {esc(nome)}" title="Patrocine esta coluna">{WPP_SVG}</a></p></section>""")


def corpo_html(texto):
    blocos = []
    for parte in re.split(r"\n\s*\n", texto.strip()):
        parte = parte.strip()
        if not parte:
            continue
        if parte.startswith("## "):
            blocos.append(f"<h2>{esc(parte[3:].strip())}</h2>")
        else:
            blocos.append(f"<p>{esc(' '.join(parte.split()))}</p>")
    return "\n".join(blocos)


def validar_mp3(raiz, valor):
    audio = str(valor or "").lstrip("/")
    if not re.fullmatch(r"audios/[a-z0-9][a-z0-9-]*\.mp3", audio):
        raise SystemExit("ERRO: áudio deve ser um MP3 local em audios/")
    arquivo = (raiz / audio).resolve()
    if not arquivo.is_relative_to((raiz / "audios").resolve()) or not arquivo.is_file():
        raise SystemExit(f"ERRO: áudio não encontrado: {audio}")
    if not 0 < arquivo.stat().st_size <= 20 * 1024 * 1024:
        raise SystemExit("ERRO: tamanho de MP3 fora do limite")
    with arquivo.open("rb") as f:
        header = f.read(3)
    if not (header == b"ID3" or (len(header) >= 2 and header[0] == 255 and header[1] & 224 == 224)):
        raise SystemExit("ERRO: arquivo sem cabeçalho MP3")
    return audio


def _compactar_player(pagina):
    # Permite o gerador executado diretamente como tools/gerar-coluna.py.
    import runpy
    modulo = runpy.run_path(str(Path(__file__).with_name("portal_player_noticia.py")))
    return modulo["compact_news_player"](pagina)


def atualizar_audio(raiz, autor, slug, caminho):
    registro = json.loads((raiz / "colunas.json").read_text(encoding="utf-8"))
    if not all(re.fullmatch(r"[a-z0-9][a-z0-9-]*", x) for x in (autor, slug)):
        raise SystemExit("ERRO: autor ou slug inválido")
    if autor not in registro["colunistas"] or not any(
        a["autor"] == autor and a["slug"] == slug for a in registro["artigos"]
    ):
        raise SystemExit("ERRO: artigo não encontrado na coluna indicada")
    audio = validar_mp3(raiz, caminho)
    destino = raiz / autor / f"{slug}.html"
    pagina = destino.read_text(encoding="utf-8")
    if '<main class="fr-wrap" data-pl-column-audio>' not in pagina:
        raise SystemExit("ERRO: artigo ainda não usa o player compartilhado")
    meta = f'<meta name="portal:audio" content="/{esc(audio)}">'
    regra = r'<meta name="portal:audio" content="[^"]*"\s*/?>'
    if meta in pagina:
        atualizada = _compactar_player(pagina)
        if atualizada != pagina:
            destino.write_text(atualizada, encoding="utf-8")
        return destino
    head, sep, body = pagina.partition("</head>")
    if not sep or len(re.findall(regra, head)) > 1:
        raise SystemExit("ERRO: metadado de áudio inconsistente")
    head, n = re.subn(regra, lambda _: meta, head, count=1)
    destino.write_text(_compactar_player(head + ("" if n else meta) + sep + body), encoding="utf-8")
    return destino


def gerar(pacote, raiz, permitir_sem_audio=False):
    registro = json.loads((raiz / "colunas.json").read_text(encoding="utf-8"))
    autores = registro["colunistas"]
    autor_slug = pacote.get("autor", "")
    if autor_slug not in autores:
        raise SystemExit(f"ERRO: autor '{autor_slug}' não está em colunas.json")
    autor = autores[autor_slug]

    for campo in ("titulo", "subtitulo", "texto", "foto", "legenda", "credito", "data"):
        if not str(pacote.get(campo, "")).strip():
            raise SystemExit(f"ERRO: campo obrigatório vazio: {campo} (nada é inventado)")
    foto = pacote["foto"].lstrip("/")
    if not (raiz / foto).is_file():
        raise SystemExit(f"ERRO: foto não encontrada: {foto}")
    audio = validar_mp3(raiz, pacote["audio"]) if pacote.get("audio") else ""
    try:
        data = datetime.strptime(pacote["data"], "%Y-%m-%d")
    except ValueError:
        raise SystemExit("ERRO: data deve ser AAAA-MM-DD")

    artigos = [a for a in registro["artigos"] if a["autor"] == autor_slug]
    numero = int(pacote.get("numero") or (max([a["numero"] for a in artigos], default=0) + 1))
    slug = pacote.get("slug") or slugify(pacote["titulo"])
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        raise SystemExit(f"ERRO: slug inválido: {slug}")
    destino = raiz / autor_slug / f"{slug}.html"
    if destino.exists() or any(a["slug"] == slug for a in registro["artigos"]):
        raise SystemExit(f"ERRO: slug já existe (URL compartilhada nunca muda): {slug}")
    # capa inédita: mesma foto não pode ilustrar outra coluna
    if any(a.get("foto") == foto for a in registro["artigos"]):
        raise SystemExit(f"ERRO: foto já usada em outra coluna (capa sempre inédita): {foto}")

    url = f"https://portal.livresom.com/{autor_slug}/{slug}.html"
    data_br = data.strftime("%d/%m/%Y")
    iso = data.replace(hour=12, tzinfo=timezone(timedelta(hours=-3))).isoformat()
    og = (pacote.get("og") or foto).lstrip("/")
    nome = autor["nome"]
    coluna = autor["coluna"]
    ld = {"@context": "https://schema.org", "@type": "Article",
          "headline": pacote["titulo"], "description": pacote["subtitulo"],
          "image": f"https://portal.livresom.com/{og}", "datePublished": iso,
          "author": {"@type": "Person", "name": nome,
                     "url": f"https://portal.livresom.com/{autor['pagina']}"},
          "publisher": {"@type": "Organization", "name": "Portal LivreSom",
                        "url": "https://portal.livresom.com"},
          "mainEntityOfPage": url}
    ld_json = json.dumps(ld, ensure_ascii=False).replace("<", r"\u003c")
    patrocinio = patrocinio_html(raiz, autor_slug, nome)
    pagina = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(pacote['titulo'])} | {esc(coluna)} — Portal LivreSom</title><meta name="description" content="{esc(pacote['subtitulo'])}"><link rel="canonical" href="{url}"><meta property="og:title" content="{esc(pacote['titulo'])}"><meta property="og:description" content="{esc(pacote['subtitulo'])}"><meta property="og:type" content="article"><meta property="og:url" content="{url}"><meta property="og:image" content="https://portal.livresom.com/{esc(og)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">{f'<meta name="portal:audio" content="/{esc(audio)}">' if audio else ''}<script type="application/ld+json">{ld_json}</script><link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/style.css?v=20261210-logo-largura"><link rel="stylesheet" href="/editorial.css?v=1"><link rel="stylesheet" href="/leitor-noticias.css?v=20261216-botao-3d-premium"><script src="/leitor-noticias.js?v=20261216-botao-3d-premium" defer></script><link rel="stylesheet" href="/portal-player-editorial.css?v=20261219-ref2"><script src="/portal-player-editorial.js?v=20261219-ref2" defer></script><link rel="stylesheet" href="/portal-nav.css?v=1"><style>{CSS}</style><link rel="stylesheet" href="/portal-identidade.css?v=20261214-cabecalho1"><script src="/portal-identidade.js?v=20261214-cabecalho1"></script></head><body><header class="masthead"><div class="logo-row"><a href="/" class="logo"><img src="/logo-portal.webp?v=20261210-identidade-final2" alt="Portal LivreSom" style="display:block;width:min(440px,85vw);height:auto;margin:auto"></a><p class="tagline">O jornal do sul de Santa Catarina — região da AMESC</p></div><nav class="main-nav" aria-label="Navegação"><a class="nav-link" href="/">Início</a><a class="nav-link" href="/tempo.html">Tempo</a><a class="nav-link" href="/cidades.html">Cidades</a><a class="nav-link" href="/horoscopo.html">Horóscopo</a><a class="nav-link" href="/videos.html">Vídeos</a><a class="nav-link" href="/videos.html#tv-amesc">TV AMESC</a></nav></header><main class="fr-wrap" data-pl-column-audio>
<p class="fr-kicker">{esc(coluna)} · Coluna {numero:02d}</p>
<h1>{esc(pacote['titulo'])}</h1>
<p class="fr-sub">{esc(pacote['subtitulo'])}</p>
<p class="fr-byline"><img src="/{esc(autor['foto'])}" alt="{esc(nome)}, colunista do Portal LivreSom" width="52" height="52">Por {esc(nome)} · {data_br}</p>
<div class="cl-opiniao"><strong>Coluna de opinião.</strong> Este texto é assinado pelo colunista e expressa a visão dele.</div>
<figure class="cl-capa"><img src="/{esc(foto)}" fetchpriority="high" alt="{esc(pacote.get('alt') or pacote['legenda'])}"><figcaption class="cl-leg">{esc(pacote['legenda'])} Foto: {esc(pacote['credito'])}.</figcaption></figure>
<div class="artigo-corpo">{corpo_html(pacote['texto'])}</div>
<p class="cl-assina">{esc(nome)} — coluna {esc(coluna)}</p>
<div class="cl-timbre" role="note" aria-label="Timbre da coluna"><p><strong>{TIMBRE}</strong><br>— {esc(nome)}</p></div>
{patrocinio}
<div class="fr-acoes"><a class="fr-btn" href="/{esc(autor['pagina'])}#colunas">📰 Ler a coluna</a><a class="fr-btn fr-btn-azul" href="/{esc(autor['pagina'])}#buscar-colunas">📚 Artigos</a><button class="fr-btn fr-btn-azul" type="button" id="cl-compartilhar">Compartilhar coluna</button></div>
<p class="fr-voltar"><a href="/{esc(autor['pagina'])}">← Página de {esc(nome)}</a> · <a href="/colunistas.html">Conheça os colunistas do Portal LivreSom</a></p>
</main><footer class="footer"><div class="logo-row"><p class="footer-logo"><img src="/logo-rodape-portal-20261214.webp" alt="Portal LivreSom" style="display:block;width:min(100vw,1240px);max-width:none;height:auto;margin-left:calc(50% - min(50vw,620px))"></p></div></footer><script src="/portal-nav.js?v=15" defer></script><script src="/portal-extras.js?v=20261221-arte-proporcao" defer></script>
<script>document.getElementById('cl-compartilhar').addEventListener('click',async function(){{var dados={{title:document.title,text:document.title,url:'{url}'}};if(navigator.share){{try{{await navigator.share(dados)}}catch(e){{}}}}else{{try{{await navigator.clipboard.writeText(dados.url);this.textContent='Link copiado!'}}catch(e){{}}}}}});</script>
</body></html>
"""
    # Valide todos os pontos de catálogo antes de escrever qualquer saída.
    pagina_autor = raiz / autor["pagina"]
    html_autor = pagina_autor.read_text(encoding="utf-8")
    card = (f'<a class="fr-artigo-card" data-data="{data_br}" href="/{autor_slug}/{slug}.html">'
            f'<h3>Coluna {numero:02d} — {esc(pacote["titulo"])}</h3>'
            f'<p>{esc(pacote["subtitulo"])} · {data_br}</p></a>\n')
    if f'href="/{autor_slug}/{slug}.html"' in html_autor:
        raise SystemExit("ERRO: catálogo do autor já aponta para essa URL")
    feed = list(re.finditer(r'<section class="fr-feed"[^>]*>\n', html_autor))
    if len(feed) == 1:
        pos = feed[0].end()
        # Retire somente a mensagem vazia que abre esse feed.
        resto = re.sub(r'^<div class="fr-artigos">.*?</div>\n', "", html_autor[pos:], count=1, flags=re.S)
        novo_autor = html_autor[:pos] + card + resto
    elif not feed:
        # O perfil original de Franco usa uma seção de estreia, não um feed.
        estreia = list(re.finditer(r'(<section class="fr-artigos" aria-label="[^"]+">).*?</section>', html_autor, re.S))
        if len(estreia) != 1 or estreia[0].start() < html_autor.find('id="colunas"') or 'id="colunas"' not in html_autor:
            raise SystemExit("ERRO: área de artigos do autor não encontrada")
        m = estreia[0]
        abertura = m.group(1).replace('class="fr-artigos"', 'class="fr-feed"', 1)
        novo_autor = html_autor[:m.start()] + abertura + '\n' + card + '</section>' + html_autor[m.end():]
    else:
        raise SystemExit("ERRO: área de artigos duplicada")

    pagina_cards = raiz / "colunistas.html"
    html_cards = pagina_cards.read_text(encoding="utf-8")
    ultima = (f'<p class="pl-ultima"><span>Última coluna</span>'
              f'<a href="/{autor_slug}/{slug}.html">Coluna {numero:02d} — {esc(pacote["titulo"])}</a></p>\n')
    blocos = list(re.finditer(rf'<article class="pl-colunista">\s*<a href="/{re.escape(autor["pagina"])}".*?</article>',
                             html_cards, re.S))
    if len(blocos) != 1:
        raise SystemExit("ERRO: cartão do autor ausente ou duplicado")
    bloco = blocos[0]
    trecho = bloco.group(0)
    if trecho.count('class="pl-ultima"') == 1:
        novo, n = re.subn(r'<p class="pl-ultima">.*?</p>\n', lambda _: ultima, trecho, count=1, flags=re.S)
        if n != 1:
            raise SystemExit("ERRO: cartão de última coluna inconsistente")
    elif 'class="pl-ultima"' not in trecho and trecho.count('<p class="pl-acoes">') == 1:
        novo = trecho.replace('<p class="pl-acoes">', ultima + '<p class="pl-acoes">', 1)
    else:
        raise SystemExit("ERRO: cartão do autor inconsistente")
    novos_cards = html_cards[:bloco.start()] + novo + html_cards[bloco.end():]

    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(_compactar_player(pagina), encoding="utf-8")
    pagina_autor.write_text(novo_autor, encoding="utf-8")
    pagina_cards.write_text(novos_cards, encoding="utf-8")

    registro["artigos"].insert(0, {
        "autor": autor_slug, "numero": numero, "slug": slug,
        "titulo": pacote["titulo"], "subtitulo": pacote["subtitulo"],
        "data": pacote["data"], "foto": foto, "url": url})
    (raiz / "colunas.json").write_text(
        json.dumps(registro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return destino, url


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pacote", nargs="?", help="JSON do pacote editorial do colunista")
    ap.add_argument("--atualizar-audio", nargs=3, metavar=("AUTOR", "SLUG", "MP3"),
                    help="troca somente a narração de uma coluna existente")
    ap.add_argument("--raiz", default=".", help="raiz do site (padrão: atual)")
    ap.add_argument("--permitir-sem-audio", action="store_true",
                    help="compatibilidade: a voz provisória agora é o padrão sem MP3")
    args = ap.parse_args()
    if args.atualizar_audio:
        if args.pacote:
            ap.error("escolha gerar um pacote ou atualizar só o áudio")
        destino = atualizar_audio(Path(args.raiz).resolve(), *args.atualizar_audio)
        print(f"OK áudio atualizado: {destino}")
        return
    if not args.pacote:
        ap.error("informe o pacote ou use --atualizar-audio")
    pacote = json.loads(Path(args.pacote).read_text(encoding="utf-8"))
    destino, url = gerar(pacote, Path(args.raiz).resolve(), args.permitir_sem_audio)
    print(f"OK coluna gerada: {destino}\nURL: {url}")
    print("Agora: gate (editorial_municipal, portal_identity --check, verify_portal), "
          "Log Mestre e push sincronizado com a main.")


if __name__ == "__main__":
    main()
