#!/usr/bin/env python3
"""Gera as páginas exclusivas dos patrocinadores (ordem do Maikon 14/12/2026
23:50): clicar na propaganda do carrossel abre a página estática dedicada
do patrocinador dentro do Portal.

Novo patrocinador: acrescentar o anúncio em /publicidade.json com o bloco
"pagina" (chamada, texto, beneficios, wpp, site opcional) e
href="/patrocinador/<id>.html"; rodar este script e publicar.
"""
import html, json, os, urllib.parse

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WPP_ICON = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" '
            'aria-hidden="true" style="flex:none"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2Zm5.4 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1.1 2.2 1.4 2.5 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.3Z"/></svg>')
CSS = """
.pl-wrap{max-width:860px;margin:auto;padding:24px 16px 48px;line-height:1.65}
.pl-wrap h1{font-size:clamp(26px,5vw,40px);line-height:1.15;margin:6px 0 14px;text-align:center}
.pl-wrap p{margin:10px 0}
.pl-btn{display:flex;width:fit-content;align-items:center;justify-content:center;gap:9px;background:linear-gradient(135deg,#128c4b,#1faa55);color:#fff!important;font-weight:700;font-size:15px;line-height:1.2;text-decoration:none;padding:12px 22px;border-radius:999px;margin:14px auto;white-space:nowrap;max-width:100%;box-shadow:0 6px 18px rgba(18,140,75,.35),inset 0 1px 0 rgba(255,255,255,.25)}
.pl-btn-share{background:linear-gradient(135deg,#0b5ed7,#1e88e5);box-shadow:0 6px 18px rgba(11,94,215,.35);border:0;cursor:pointer;font-family:inherit}
.pl-btn-site{background:linear-gradient(135deg,#0a1f44,#123a7a);box-shadow:0 6px 18px rgba(10,31,68,.35)}
.pl-hero{margin:0 0 18px}.pl-hero img{display:block;width:100%;height:auto;border-radius:14px}
.pl-hero-txt{border-radius:14px;padding:34px 22px;text-align:center;color:#fff}
.pl-hero-txt .rot{display:block;font-size:11px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;opacity:.85}
.pl-hero-txt .tit{display:block;font-size:clamp(24px,5vw,38px);font-weight:900;line-height:1.15;margin:6px 0}
.pl-hero-txt .sub{display:block;font-size:15px;opacity:.94}
.tema-vermelho{background:linear-gradient(100deg,#8f0d1d,#c8102e 55%,#e8a13a 130%)}
.tema-azul{background:linear-gradient(100deg,#0a1f44,#123a7a 60%,#8a6d1f 135%)}
.tema-verde{background:linear-gradient(100deg,#065f46,#059669 60%,#a3e635 140%)}
.tema-claro{background:linear-gradient(100deg,#0a1f44,#123a7a 60%,#c8102e 140%)}
.pl-beneficios{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:18px 0}
.pl-beneficio{border:1px solid #8886;border-top:4px solid #cc0000;border-radius:12px;padding:16px;font-weight:600}
.pl-arte{margin:18px auto;max-width:560px}.pl-arte img{display:block;width:100%;height:auto;border-radius:14px}.pl-foto{margin:18px 0}.pl-foto img{display:block;width:100%;height:auto;border-radius:14px}
.pl-voltar{text-align:center;margin:22px 0 4px;font-weight:700}
.pl-jingles{margin:30px 0}.pl-jingles h2{text-align:center;font-size:clamp(24px,4.5vw,34px);margin:0 0 6px;background:linear-gradient(90deg,#0a1f44,#123a7a 45%,#c9a227);-webkit-background-clip:text;background-clip:text;color:transparent}
.pl-jingles .sub{text-align:center;margin:0 0 18px;font-size:16px}
.pl-jingle{position:relative;display:flex;align-items:center;gap:16px;border-radius:18px;padding:18px;margin:14px 0;color:#fff;background:linear-gradient(115deg,#071633,#0a1f44 45%,#123a7a 80%,#1d4e9e);border:2px solid #c9a227;box-shadow:0 10px 26px rgba(10,31,68,.35),inset 0 1px 0 rgba(255,255,255,.25),inset 0 0 0 1px rgba(245,197,66,.35);overflow:hidden}
.pl-jingle::before{content:"";position:absolute;inset:0;background:radial-gradient(circle at 88% -20%,rgba(245,197,66,.35),transparent 45%);pointer-events:none}
.pl-jingle.spot{background:linear-gradient(115deg,#2b060d,#5c0a18 45%,#8f0d1d 80%,#c8102e);border-color:#f0b429}
.pl-jingle.spot .pl-play{border-color:#ffd166;background:radial-gradient(circle at 35% 30%,#fff3c4,#ffd166 55%,#e8a13a);color:#5c0a18}
.pl-jingle.spot .seg{color:#ffd166}
.pl-jingles h2.spot-tit{background:linear-gradient(90deg,#5c0a18,#c8102e 55%,#e8a13a);-webkit-background-clip:text;background-clip:text}
.pl-jingle.tocando{border-color:#f5c542;box-shadow:0 12px 32px rgba(201,162,39,.5),inset 0 0 0 1px rgba(245,197,66,.6)}
.pl-play{position:relative;flex:none;width:68px;height:68px;border-radius:50%;border:3px solid #f5c542;background:radial-gradient(circle at 35% 30%,#ffe9a8,#f5c542 55%,#c9a227);color:#0a1f44;font-size:28px;cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.4);transition:transform .15s}
.pl-play:hover{transform:scale(1.07)}.pl-play:active{transform:scale(.96)}
.pl-jingle .info{position:relative;flex:1;min-width:0}
.pl-jingle .nome{display:block;font-weight:900;font-size:19px;line-height:1.2;color:#fff}
.pl-jingle .seg{display:block;font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#f5c542;margin:3px 0 10px}
.pl-barra{display:block;height:8px;border-radius:99px;background:rgba(255,255,255,.22);cursor:pointer;overflow:hidden}
.pl-barra i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#f5c542,#ffe9a8)}
.pl-tempo{display:block;font-size:12px;font-weight:700;color:#dbe7ff;margin-top:5px}
.pl-jingle audio{display:none}
@media(max-width:560px){.pl-jingle{gap:12px;padding:14px}.pl-play{width:58px;height:58px;font-size:24px}.pl-jingle .nome{font-size:17px}}
@media(max-width:560px){.pl-beneficios{grid-template-columns:1fr}}
.pl-logo{display:block;width:min(300px,70vw);height:auto;margin:6px auto 4px;border-radius:18px}
.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:20px 0}
.pl-galeria figure{margin:0}.pl-galeria img{display:block;width:100%;height:auto;border-radius:14px;box-shadow:0 10px 26px rgba(0,0,0,.28)}
.pl-galeria figcaption{text-align:center;font-weight:800;margin-top:7px}
.pl-info{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:20px 0}
.pl-info div{border:1px solid #8886;border-top:4px solid #f5a623;border-radius:12px;padding:14px 16px}
.pl-info span{display:block;font-size:11px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;opacity:.65;margin-bottom:4px}
.pl-info strong{display:block;line-height:1.35}
.pl-acoes{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:center;margin:22px 0 6px}.pl-acoes .pl-btn{margin:0}
.pl-wpp-icone{width:64px;height:64px;padding:0;border-radius:50%}
.pl-wpp-icone svg{width:30px;height:30px}
.pl-btn-insta{background:linear-gradient(135deg,#833ab4,#fd1d1d 55%,#fcb045);box-shadow:0 6px 18px rgba(253,29,29,.35)}
@media(max-width:560px){.pl-galeria{grid-template-columns:repeat(2,1fr)}.pl-info{grid-template-columns:1fr}}
"""

def pagina(ad):
    p = ad["pagina"]
    titulo = html.escape(p["chamada"])
    desc = html.escape(ad.get("sub") or p["texto"][:150])
    url = f"https://portal.livresom.com/patrocinador/{ad['id']}.html"
    if ad.get("imagem"):
        hero_src = p.get("hero") or ad["imagem"]  # arte oficial no topo (Maikon 15/12 01:28)
        hero_set = p.get("hero_srcset") or ad.get("srcset")
        hero_dim = p.get("hero_dim") or ('width="1344" height="756"' if p.get("hero") else 'width="1493" height="300"')
        hero = (f'<figure class="pl-hero"><img src="{hero_src}"'
                + (f' srcset="{hero_set}"' if hero_set else "")
                + f' sizes="(max-width:900px) 100vw, 860px" {hero_dim} '
                  f'fetchpriority="high" alt="{html.escape(p.get("hero_alt") or ad.get("alt") or ad["titulo"])}"></figure>')
        og_ver = "v3" if p.get("hero") else "v2"  # OG arte oficial nome novo (Maikon 15/12 01:28)
        og_img = p.get("og") or f"https://portal.livresom.com/og-patrocinador-{ad['id']}-20261215-{og_ver}.jpg"
    else:
        hero = (f'<div class="pl-hero pl-hero-txt tema-{ad.get("tema","claro")}">'
                f'<span class="rot">{html.escape(ad.get("rotulo","Publicidade"))}</span>'
                f'<span class="tit">{html.escape(ad["titulo"])}</span>'
                f'<span class="sub">{html.escape(ad.get("sub",""))}</span></div>')
        og_img = f"https://portal.livresom.com/og-patrocinador-{ad['id']}-20261215-v2.jpg"
    beneficios = "".join(f'<div class="pl-beneficio">✓ {html.escape(b)}</div>'
                         for b in p.get("beneficios", []))
    modelos = p.get("modelos_jingle") or []
    jingles = ""
    if modelos:
        def item(m):
            cls = "pl-jingle spot" if m.get("tipo") == "spot" else "pl-jingle"
            return (f'<div class="{cls}"><button class="pl-play" type="button" aria-label="Ouvir {html.escape(m["nome"])}">▶</button>'
            f'<span class="info"><span class="nome">♪ {html.escape(m["nome"])}</span>'
            f'<span class="seg">{html.escape(m.get("segmento",""))}</span>'
            f'<span class="pl-barra"><i></i></span><span class="pl-tempo">0:00 / 0:00</span></span>'
            f'<audio preload="metadata" src="{m["audio"]}"></audio></div>')
        jingles_lista = [m for m in modelos if m.get("tipo") != "spot"]
        spots_lista = [m for m in modelos if m.get("tipo") == "spot"]
        secoes = ""
        if jingles_lista:
            secoes += ('<h2>Modelos de Jingle</h2>'
                       '<p class="sub">Ouça jingles que a LivreSom já gravou — o seu pode ser o próximo.</p>'
                       + "".join(item(m) for m in jingles_lista))
        if spots_lista:
            secoes += ('<h2 class="spot-tit" style="margin-top:34px">Amostras de Locução / Spot</h2>'
                       '<p class="sub">Spots comerciais gravados pela LivreSom.<br><strong>Locutor: Maikon Cristian</strong></p>'
                       + "".join(item(m) for m in spots_lista))
        jingles = ('<section class="pl-jingles">' + secoes + '</section>'
                   '<script>document.querySelectorAll(".pl-jingle").forEach(function(card){'
                   'var a=card.querySelector("audio"),b=card.querySelector(".pl-play"),'
                   'barra=card.querySelector(".pl-barra"),fill=barra.querySelector("i"),t=card.querySelector(".pl-tempo");'
                   'function fmt(s){if(!isFinite(s))return"0:00";s=Math.floor(s);return Math.floor(s/60)+":"+("0"+s%60).slice(-2)}'
                   'function upd(){t.textContent=fmt(a.currentTime)+" / "+fmt(a.duration);'
                   'fill.style.width=(a.duration?a.currentTime/a.duration*100:0)+"%"}'
                   'a.addEventListener("loadedmetadata",upd);a.addEventListener("timeupdate",upd);'
                   'a.addEventListener("ended",function(){b.textContent="▶";card.classList.remove("tocando");upd()});'
                   'b.addEventListener("click",function(){if(a.paused){'
                   'document.querySelectorAll("audio").forEach(function(o){if(o!==a&&!o.paused)o.pause()});'
                   'document.querySelectorAll(".pl-jingle").forEach(function(c){c.classList.remove("tocando");'
                   'c.querySelector(".pl-play").textContent="▶"});a.play();b.textContent="❚❚";card.classList.add("tocando")}'
                   'else{a.pause();b.textContent="▶";card.classList.remove("tocando")}});'
                   'barra.addEventListener("click",function(e){var r=barra.getBoundingClientRect();'
                   'if(a.duration)a.currentTime=(e.clientX-r.left)/r.width*a.duration})})</script>')
    # Player de narração da propaganda (Maikon 17/12/2026 17:12): logo
    # debaixo do texto publicitário, card premium do padrão da página de
    # patrocinador com play dourado bem visível no celular.
    narracao = ""
    audio_meta = ""
    if p.get("audio_narracao"):
        an = p["audio_narracao"]
        audio_meta = f'<meta name="portal:audio" content="{an["src"]}">'
        narracao = (f'<div class="pl-jingle pl-narracao" role="region" aria-label="{html.escape(an.get("titulo") or "Ouça a propaganda")}">'
                    f'<button class="pl-play" type="button" aria-label="Ouvir a propaganda de {titulo}">▶</button>'
                    f'<span class="info"><span class="nome">🎧 {html.escape(an.get("titulo") or "Ouça a propaganda")}</span>'
                    f'<span class="seg">{html.escape(an.get("subtitulo") or titulo)}</span>'
                    f'<span class="pl-barra"><i></i></span><span class="pl-tempo">0:00 / 0:00</span></span>'
                    f'<audio preload="metadata" src="{an["src"]}"></audio></div>'
                    '<script>document.querySelectorAll(".pl-narracao").forEach(function(card){'
                    'var a=card.querySelector("audio"),b=card.querySelector(".pl-play"),'
                    'barra=card.querySelector(".pl-barra"),fill=barra.querySelector("i"),t=card.querySelector(".pl-tempo");'
                    'function fmt(s){if(!isFinite(s))return"0:00";s=Math.floor(s);return Math.floor(s/60)+":"+("0"+s%60).slice(-2)}'
                    'function upd(){t.textContent=fmt(a.currentTime)+" / "+fmt(a.duration);'
                    'fill.style.width=(a.duration?a.currentTime/a.duration*100:0)+"%"}'
                    'a.addEventListener("loadedmetadata",upd);a.addEventListener("timeupdate",upd);'
                    'a.addEventListener("ended",function(){b.textContent="▶";card.classList.remove("tocando");upd()});'
                    'b.addEventListener("click",function(){if(a.paused){'
                    'document.querySelectorAll("audio").forEach(function(o){if(o!==a&&!o.paused)o.pause()});'
                    'a.play();b.textContent="❚❚";card.classList.add("tocando")}'
                    'else{a.pause();b.textContent="▶";card.classList.remove("tocando")}});'
                    'barra.addEventListener("click",function(e){var r=barra.getBoundingClientRect();'
                    'if(a.duration)a.currentTime=(e.clientX-r.left)/r.width*a.duration})})</script>')
    arte = (f'<figure class="pl-arte"><img src="{p["arte"]}" loading="lazy" alt="{html.escape(p.get("arte_alt") or titulo)}"></figure>') if p.get("arte") else ""
    foto = (f'<figure class="pl-foto"><img src="{p["foto"]}" loading="lazy" alt="{html.escape(p.get("foto_alt") or titulo)}"></figure>') if p.get("foto") else ""
    wpp = "https://wa.me/" + str(p.get("wpp_numero") or "5548999951729") + "?text=" + urllib.parse.quote(p["wpp"])
    logo = (f'<img class="pl-logo" src="{p["logo"]}" loading="lazy" alt="Logo {titulo}">') if p.get("logo") else ""
    galeria = ""
    if p.get("galeria"):
        figs = "".join(f'<figure><img src="{i["src"]}" loading="lazy" width="756" height="1344" alt="{html.escape(i.get("alt") or titulo)}"><figcaption>{html.escape(i.get("legenda") or "")}</figcaption></figure>' for i in p["galeria"])
        galeria = f'<div class="pl-galeria">{figs}</div>'
    info = ""
    if p.get("info"):
        itens = "".join(f'<div><span>{html.escape(i["rotulo"])}</span><strong>{html.escape(i["valor"])}</strong></div>' for i in p["info"])
        info = f'<div class="pl-info">{itens}</div>'
    insta = (f'<a class="pl-btn pl-btn-insta" href="{p["instagram"]}" target="_blank" rel="noopener sponsored">Ver no Instagram</a>') if p.get("instagram") else ""
    if p.get("wpp_icone"):
        botao_wpp = f'<a class="pl-btn pl-wpp-icone" href="{wpp}" target="_blank" rel="noopener sponsored" aria-label="Pedir pelo WhatsApp" title="Pedir pelo WhatsApp">{WPP_ICON}</a>'
    else:
        botao_wpp = f'<a class="pl-btn" href="{wpp}" target="_blank" rel="noopener sponsored">{WPP_ICON}{html.escape(p.get("wpp_texto") or "Falar agora")}</a>'
    acoes = f'<div class="pl-acoes">{botao_wpp}{insta}</div>' if (p.get("wpp_icone") or insta or p.get("wpp_texto")) else f'<p>{botao_wpp}</p>'
    site = (f'<p><a class="pl-btn pl-btn-site" href="{p["site"]}" target="_blank" '
            f'rel="noopener sponsored">Conhecer o site</a></p>') if p.get("site") else ""
    compartilhar = ""
    if p.get("compartilhar"):
        share_icon = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" '
                      'aria-hidden="true" style="flex:none"><path d="M18 16.1c-.8 0-1.5.3-2 .8L8.9 12.7a3.3 3.3 0 0 0 0-1.4l7-4.1a2.9 2.9 0 1 0-.9-1.6l-7 4.1a3.2 3.2 0 1 0 0 4.6l7.1 4.2a2.9 2.9 0 1 0 2.9-2.4Z"/></svg>')
        compartilhar = ('<p><button class="pl-btn pl-btn-share" type="button" id="pl-compartilhar">'
                        + share_icon + 'Compartilhar página</button></p>'
                        '<script>document.getElementById("pl-compartilhar").addEventListener("click",function(){'
                        'var b=this,url=location.href,titulo=document.title;'
                        'if(navigator.share){navigator.share({title:titulo,url:url}).catch(function(){})}'
                        'else if(navigator.clipboard&&navigator.clipboard.writeText){'
                        'navigator.clipboard.writeText(url).then(function(){var t=b.innerHTML;'
                        'b.textContent="Link copiado!";setTimeout(function(){b.innerHTML=t},2200)})'
                        '.catch(function(){window.open("https://wa.me/?text="+encodeURIComponent(titulo+" "+url),"_blank")})}'
                        'else{window.open("https://wa.me/?text="+encodeURIComponent(titulo+" "+url),"_blank")}})</script>')
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{titulo} | Portal LivreSom</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}"><meta property="og:title" content="{titulo} | Portal LivreSom"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:image" content="{og_img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:type" content="image/jpeg"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og_img}">{audio_meta}<link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/style.css?v=20261210-logo-largura"><link rel="stylesheet" href="/editorial.css?v=1"><link rel="stylesheet" href="/portal-nav.css?v=1"><style>{CSS}</style><meta name="theme-color" content="#0a0a0a"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtag/js?id=G-RJLD45385F"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-RJLD45385F');</script>
<link rel="manifest" href="/manifest.json">
<link rel="stylesheet" href="/portal-extras.css?v=20261212-extras1">
<link rel="stylesheet" href="/portal-identidade.css?v=20261214-cabecalho1"><script src="/portal-identidade.js?v=20261214-cabecalho1"></script></head><body><header class="masthead"><div class="logo-row"><a href="/" class="logo"><img src="/logo-portal.webp?v=20261210-identidade-final2" alt="Portal LivreSom" style="display:block;width:min(440px,85vw);height:auto;margin:auto"></a><p class="tagline">O jornal do sul de Santa Catarina — região da AMESC</p></div><nav class="main-nav" aria-label="Navegação"><a class="nav-link" href="/">Início</a><a class="nav-link" href="/tempo.html">Tempo</a><a class="nav-link" href="/cidades.html">Cidades</a><a class="nav-link" href="/horoscopo.html">Horóscopo</a><a class="nav-link" href="/videos.html">Vídeos</a><a class="nav-link" href="/videos.html#tv-amesc">TV AMESC</a></nav></header><main class="pl-wrap">{hero}<p class="ed-kicker" style="text-align:center">{html.escape((ad.get("rotulo") or "Publicidade").upper())} · PORTAL LIVRESOM</p><h1>{titulo}</h1>
<p>{html.escape(p["texto"])}</p>{narracao}
<div class="pl-beneficios">{beneficios}</div>{jingles}{arte}{foto}{galeria}{info}{logo}
{acoes}{compartilhar}{site}
<p class="pl-voltar"><a href="/">← Voltar para as notícias</a></p>
</main><footer class="footer"><div class="logo-row"><p class="footer-logo"><img src="/logo-rodape-portal-20261214.webp" alt="Portal LivreSom" style="display:block;width:min(100vw,1240px);max-width:none;height:auto;margin-left:calc(50% - min(50vw,620px))"></p></div></footer><script src="/portal-nav.js?v=15" defer></script><script src="/portal-extras.js?v=20261215-tempos6e7" defer></script>
</body></html>"""

def main():
    dados = json.load(open(os.path.join(BASE, "publicidade.json")))
    destino = os.path.join(BASE, "patrocinador")
    os.makedirs(destino, exist_ok=True)
    geradas = []
    for ad in dados["anuncios"]:
        if not ad.get("pagina"):
            continue
        caminho = os.path.join(destino, ad["id"] + ".html")
        with open(caminho, "w") as f:
            f.write(pagina(ad))
        geradas.append(caminho)
    print("\n".join(geradas))

if __name__ == "__main__":
    main()
