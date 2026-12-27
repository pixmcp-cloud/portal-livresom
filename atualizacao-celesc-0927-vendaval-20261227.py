#!/usr/bin/env python3
"""Atualização 27/12/2026 09h27/09h33 — a pedido de Maikon por e-mail.
1) CELESC mesma URL: Regional Criciúma 447 (08h27) -> 234 (-47,7%),
todas acidentais; Sombrio 199, Arroio do Silva 33, Gaivota 1,
Criciúma 1 (eram 75); Araranguá e Forquilhinha não constam na tabela
(isso não confirma normalização total); SC 3.900 (3.638 acidentais,
262 programadas). Sem causa nem previsão individual; só concessão
Celesc, sem cooperativas. Infográfico anexo original Portal LivreSom.
2) Vendaval Araranguá mesma URL: limpeza emergencial da orla do Morro
dos Conventos iniciada por volta das 6h de domingo (27) por equipes
de Obras, segundo Jornal Volta Grande e 4oito, ambos atribuindo à
Prefeitura; publicação oficial não localizada diretamente na busca,
sem afirmar conclusão e sem reproduzir foto do 4oito.
Histórico/galerias preservados por edição cirúrgica do HTML."""
import html as H, json, re, subprocess, urllib.parse
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent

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
def paras(textos):
    return ''.join(f'<p>{H.escape(t)}</p>' for t in textos)
def audio_novo(audio, texto, voz):
    mp3 = BASE / "audios" / audio
    if not mp3.exists():
        bruto = mp3.with_name(".bruto-" + mp3.name)
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        print("tts", audio, x.stdout[:300])
        assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
        assert "vdc_5723" in x.stdout, x.stdout[:300]
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:400]
        bruto.unlink()
    print("audio", audio, mp3.stat().st_size)
    return mp3
def falado_num(texto):
    def f(m):
        inteiro, resto = m.group(1), m.group(2)
        return f"{inteiro} mil {int(resto)}" if int(resto) else f"{inteiro} mil"
    texto = re.sub(r"\b(\d{1,3})\.(\d{3})\b", f, texto)
    return texto.replace("%", " por cento").replace("Maikon", "Máikon")
def atualizar_pagina(slug, art, titulo_antigo, subtitulo_antigo, label_antigo,
                     date_modified, bloco_html, ancora_insercao, fontes_novas_html):
    p = BASE / "noticias" / f"{slug}.html"
    pagina = p.read_text(encoding="utf-8")
    assert art["titulo"] not in pagina, slug
    pagina = pagina.replace(titulo_antigo, art["titulo"])
    pagina = pagina.replace(subtitulo_antigo, art["subtitulo"])
    resumo_meta = art["resumo"][:137].rstrip() + "…" if len(art["resumo"]) > 140 else art["resumo"]
    for meta in ('<meta name="description" content="', '<meta property="og:description" content="',
                 '<meta name="twitter:description" content="'):
        i = pagina.find(meta)
        if i >= 0:
            j = pagina.index('"', i + len(meta))
            pagina = pagina[:i + len(meta)] + H.escape(resumo_meta, quote=True) + pagina[j:]
    assert label_antigo in pagina, (slug, label_antigo)
    pagina = pagina.replace(label_antigo, art["label"], 1)
    pagina = re.sub(r'"dateModified": "[^"]+"', f'"dateModified": "{date_modified}"', pagina, count=1)
    assert f'"dateModified": "{date_modified}"' in pagina
    pagina = re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',
                    lambda m: m.group(1) + "/audios/" + art["audio"] + m.group(2), pagina, count=1)
    url = f"https://portal.livresom.com/noticias/{slug}.html"
    share = urllib.parse.quote(f'{art["titulo"]} — Portal LivreSom {url}')
    pagina = re.sub(r'https://wa\.me/\?text=[^"]+', "https://wa.me/?text=" + share, pagina, count=1)
    # fontes novas no topo do bloco Fontes
    ancora_fontes = '<ul class="pl-fontes-lista">'
    assert ancora_fontes in pagina
    pagina = pagina.replace(ancora_fontes, ancora_fontes + fontes_novas_html, 1)
    # bloco novo antes da âncora indicada
    i = pagina.index(ancora_insercao)
    pagina = pagina[:i] + bloco_html + pagina[i:]
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1
    assert art["audio"] in pagina and art["titulo"] in pagina
    p.write_text(pagina, encoding="utf-8")
    print("pagina", slug, len(pagina.encode()))
    return pagina

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(dados) == 576 and dados[0]["slug"].startswith("telemensagem-alpha")

# ================= CELESC 09h27 =================
slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-regional-criciuma-234-sombrio-199-20261227-0927.webp"
og = "energia-amesc-celesc-regional-criciuma-234-sombrio-199-20261227-0927-og.jpg"
audio = slug + "-v15.mp3"
src = Path.home() / "workspace/muse-mail/attachments/celesc_regional_0927.png"
arte = Image.open(src).convert("RGB")
assert arte.size == (1200, 675), arte.size
webp = BASE / "images" / img
if not webp.exists():
    for q in (82, 76, 70, 64, 58):
        arte.save(webp, "WEBP", quality=q, method=6)
        if webp.stat().st_size <= 140000:
            break
    print("capa", img, webp.stat().st_size)
og_path = BASE / "images" / og
if not og_path.exists():
    fundo = Image.new("RGB", (1200, 630), (7, 26, 52))
    fundo.paste(arte.resize((1120, 630), Image.LANCZOS), (40, 0))
    fundo.save(og_path, "JPEG", quality=86, optimize=True)
    print("og", og, og_path.stat().st_size)

art = next(d for d in dados if d["slug"] == slug)
assert "09h27" not in json.dumps(art, ensure_ascii=False), "já atualizada"
titulo_antigo, subtitulo_antigo, label_antigo = art["titulo"], art["subtitulo"], art["label"]
img_antiga, alt_antigo, credito_antigo = art["imagem"], art["img_alt"], art["imagem_credito"]
corpo_anterior = list(art["corpo"]); fontes_anteriores = list(art["fontes"])
assert len(corpo_anterior) == 80 and fontes_anteriores[0]["slug_curto"] == "CELESC2026-16"

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste domingo, 27/12/2026, atualizado às 09h27. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 27/12/2026, às 09h27: a Regional Criciúma recuou para 234 unidades consumidoras sem energia, uma queda de 213 unidades em relação ao painel das 08h27, quando eram 447 — uma redução de 47,7% em uma hora. Todos os 234 registros das 09h27 são de desligamentos acidentais.",
 "Sombrio concentra a maior parte dos registros: são 199 unidades consumidoras sem energia no município, o mesmo total das 08h27, o equivalente a 85% de toda a Regional Criciúma. O Balneário Arroio do Silva segue com 33 unidades sem fornecimento e Balneário Gaivota, com apenas 1, também sem alteração em relação ao painel anterior.",
 "Criciúma foi o município com a maior queda no intervalo: recuou de 75 unidades consumidoras sem energia às 08h27 para apenas 1 às 09h27. Somados os registros de Sombrio, Arroio do Silva, Gaivota e Criciúma, fecham-se as 234 unidades da regional. Araranguá e Forquilhinha, que tinham 124 e 15 unidades, respectivamente, às 08h27, não constam na tabela das 09h27 — a ausência na tabela, por si só, não confirma a normalização total do fornecimento nesses municípios.",
 "Em toda Santa Catarina, o painel das 09h27 mostrava 3.900 unidades consumidoras sem energia, sendo 3.638 por desligamentos acidentais e 262 programados — total estadual bem abaixo das 6.046 unidades registradas às 08h27.",
 "A comparação é entre retratos do painel, o das 08h27 e o das 09h27: ela mostra a mudança dos registros, mas não confirma a normalização total do fornecimento — ainda há 199 unidades sem energia em Sombrio e 234 na regional — nem informa a causa das interrupções, a duração de cada uma ou o horário individual de restabelecimento de cada unidade. A Celesc não informou, no painel, previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas.",
 "Serviço — onde: Sombrio, Balneário Arroio do Silva, Balneário Gaivota e Criciúma; quando: balanço deste domingo (27), atualizado às 09h27; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo WhatsApp oficial (48) 99860-0067, pelo aplicativo da companhia ou por SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]
corpo = atualizacao + [
 "Balanços anteriores — painéis das 08h27 e das 06h57 deste domingo, atualização das 06h00 e painéis de sábado, preservados abaixo:",
] + corpo_anterior[1:]
assert len(corpo) == 87, len(corpo)

art.update({
 "titulo": "Sombrio concentra 199 das 234 unidades sem energia da Regional Criciúma neste domingo (27), diz Celesc",
 "subtitulo": "Painel Informa Celesc das 09h27 mostra a Regional Criciúma recuando de 447 para 234 unidades consumidoras sem energia, queda de 47,7% em uma hora, todas acidentais; Sombrio segue com 199, Arroio do Silva com 33, Gaivota e Criciúma com 1 cada, e Araranguá e Forquilhinha não constam na tabela. Causa e previsão de retorno não foram informadas",
 "resumo": "A Regional Criciúma recuou de 447 para 234 unidades consumidoras sem energia às 09h27 deste domingo (27), queda de 47,7% em uma hora; Sombrio concentra 199 dos registros, segundo o painel Informa Celesc",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Regional Criciúma recua de 447 para 234 unidades sem energia às 09h27, 27/12/2026 — Portal LivreSom, fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 09h27 de 27/12/2026: Regional Criciúma recua de 447 para 234 unidades sem energia, queda de 47,7% desde as 08h27; Sombrio 199, Balneário Arroio do Silva 33, Balneário Gaivota 1 e Criciúma 1; Araranguá e Forquilhinha não constam na tabela atual",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 09h27 de 27/12/2026 (comparação com as 08h27 e balanços anteriores das 06h57, das 06h27, das 21h57, das 20h57, das 20h27, das 19h57, das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 de 26/12/2026)",
 "fontes": [{"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 09h27",
             "slug_curto": "CELESC2026-17"}] + fontes_anteriores,
 "label": "Serviço · Sombrio · 26/12, 12:00 · atualizado 27/12, 09:27",
 "audio": audio, "corpo": corpo,
})
texto_audio = falado_num(art["titulo"] + ". " + " ".join(atualizacao[1:]) +
    " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
mp3_celesc = audio_novo(audio, texto_audio, "avocado_v2:vdc_5723_pt_br_2324b424")

bloco = (
 cards("⚡ Regional recua para 234 — 09h27", [
  ("Regional Criciúma: 234", "Eram 447 às 08h27; queda de 213 unidades, 47,7% em uma hora, todas acidentais"),
  ("Sombrio: 199", "Mesmo total das 08h27; 85% de todos os registros da regional"),
  ("Criciúma: 75 → 1", "Maior queda do intervalo entre os painéis das 08h27 e das 09h27"),
  ("Arroio do Silva: 33 · Gaivota: 1", "Sem alteração em relação ao painel das 08h27"),
 ]) +
 cards("📍 Santa Catarina e serviço — 09h27", [
  ("SC: 3.900 unidades", "3.638 acidentais e 262 programadas em todo o estado; eram 6.046 às 08h27"),
  ("Araranguá e Forquilhinha", "Não constam na tabela das 09h27; ausência não confirma normalização total"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou WhatsApp (48) 99860-0067"),
  ("⚠️ Emergência", "Fio caído ou rompido: não se aproxime. Bombeiros 193 · Defesa Civil 199"),
 ]) + paras(atualizacao))
fonte_html = ('<li><span class="pl-fonte-titulo">Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 09h27</span><br>'
 '<a href="https://fonte.livresom.com/CELESC2026-17" target="_blank" rel="nofollow noopener">fonte.livresom.com/CELESC2026-17</a></li>')
pagina = atualizar_pagina(slug, art, titulo_antigo, subtitulo_antigo, label_antigo,
    "2026-12-27T09:27:00-03:00", bloco, "<p>⏳ Validade deste balanço:", fonte_html)
# capa nova
p = BASE / "noticias" / f"{slug}.html"
pagina = p.read_text(encoding="utf-8")
pagina = pagina.replace(f"../images/{img_antiga}", f"../images/{img}")
pagina = pagina.replace(H.escape(alt_antigo, quote=True), H.escape(art["img_alt"], quote=True))
pagina = pagina.replace(credito_antigo, art["imagem_credito"])
pagina = re.sub(r'https://portal\.livresom\.com/images/energia-amesc-celesc-[^"]+-og\.jpg',
                f"https://portal.livresom.com/images/{og}", pagina)
assert img in pagina and og in pagina and "CELESC2026-17" in pagina
assert all(f"CELESC2026-{n:02d}" in pagina for n in range(3, 18))
assert "234" in pagina and "47,7%" in pagina and "3.900" in pagina
p.write_text(pagina, encoding="utf-8")
print("capa celesc ok")

# ================= VENDAVAL ARARANGUÁ — limpeza Morro dos Conventos =================
slug2 = "ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
audio2 = slug2 + "-v3.mp3"
art2 = next(d for d in dados if d["slug"] == slug2)
assert "Volta Grande" not in json.dumps(art2, ensure_ascii=False), "já atualizada"
titulo2_antigo, subtitulo2_antigo = art2["titulo"], art2["subtitulo"]
label2_antigo = "🌬️ Araranguá · 26/12, 20:05 · atualizado às 22:19"
corpo2_anterior = list(art2["corpo"]); fontes2_anteriores = list(art2["fontes"])
assert len(corpo2_anterior) == 11 and fontes2_anteriores[0]["slug_curto"] == "VENTO2026-16"

atualizacao2 = [
 "Atualização — 27/12/2026, domingo: a limpeza emergencial da orla do Morro dos Conventos, em Araranguá, começou por volta das 6h deste domingo (27), com equipes da Secretaria de Obras, depois dos estragos do vendaval de sábado (26). A informação foi noticiada pelo Jornal Volta Grande e pelo portal 4oito, ambos atribuindo os dados à Prefeitura de Araranguá.",
 "O vendaval de sábado provocou seis destelhamentos e três quedas de árvores no município, conforme o balanço da Defesa Civil municipal, com ocorrências no Morro dos Conventos, na Sanga da Areia, na Sanga da Toca e na Coloninha, além da decoração de Natal atingida e da família do Morro dos Conventos que recebeu doação de telhas e R$ 200, conforme as atualizações preservadas abaixo.",
 "Os trabalhos de limpeza na orla começaram na manhã deste domingo; o andamento e a conclusão do serviço serão atualizados nesta mesma página quando houver novo balanço. Moradores e visitantes devem redobrar o cuidado com galhos, estruturas danificadas e fios caídos na região da praia.",
 "Serviço — onde: orla do Morro dos Conventos, Araranguá (SC); quando: limpeza iniciada por volta das 6h deste domingo (27), após o vendaval de sábado (26); emergência e risco de queda de árvore ou poste: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Não se aproxime de fio caído ou poste inclinado.",
]
corpo2 = atualizacao2 + [
 "Atualizações de sábado (26) e matéria original das 20h05, preservadas abaixo:",
] + corpo2_anterior[:-1] + [
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Araranguá, do Portal Agora, do Jornal Volta Grande e do 4oito. Narração: repórter do Portal LivreSom.",
]
art2.update({
 "titulo": "Araranguá: limpeza emergencial da orla do Morro dos Conventos começa neste domingo (27) após vendaval",
 "subtitulo": "Equipes de Obras iniciaram a limpeza da orla por volta das 6h deste domingo (27), segundo o Jornal Volta Grande e o 4oito, com informações da Prefeitura; o vendaval de sábado (26) destelhou 6 casas, derrubou 3 árvores e atingiu a decoração de Natal, segundo a Defesa Civil",
 "resumo": "A limpeza emergencial da orla do Morro dos Conventos, em Araranguá, começou por volta das 6h deste domingo (27) após o vendaval de sábado, segundo o Jornal Volta Grande e o 4oito, com informações da Prefeitura",
 "fonte_nome": "Jornal Volta Grande e 4oito, 27/12/2026, com informações da Prefeitura de Araranguá; Defesa Civil de Araranguá, 26/12/2026; Portal Agora, 26/12/2026 às 19h45",
 "fontes": [
   {"titulo": "Jornal Volta Grande: Secretaria de Obras inicia limpeza na orla do Morro dos Conventos após vendaval, 27/12/2026",
    "slug_curto": "VENTO2026-17"},
   {"titulo": "4oito: vendaval deixa estragos e orla de praia de SC passa por limpeza emergencial, 27/12/2026",
    "slug_curto": "VENTO2026-18"},
 ] + fontes2_anteriores,
 "label": "🌬️ Araranguá · 26/12, 20:05 · atualizado 27/12, 09:33",
 "audio": audio2, "corpo": corpo2,
})
texto2 = falado_num(art2["titulo"] + ". " + " ".join(atualizacao2) +
    " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
texto2 = texto2.replace("199", "um nove nove").replace("193", "um nove três").replace("R$ 200", "duzentos reais")
mp3_vendaval = audio_novo(audio2, texto2, "avocado_v2:vdc_5723")

bloco2 = (
 cards("🧹 Limpeza no Morro dos Conventos — domingo (27)", [
  ("🕕 Início por volta das 6h", "Limpeza emergencial da orla neste domingo (27), segundo Jornal Volta Grande e 4oito"),
  ("🚜 Equipes de Obras", "Trabalho atribuído à Secretaria de Obras da Prefeitura de Araranguá pelos dois veículos"),
  ("🌬️ Vendaval de sábado (26)", "6 destelhamentos e 3 árvores caídas, segundo a Defesa Civil municipal"),
  ("☎️ Emergências", "Defesa Civil 199 · Corpo de Bombeiros 193"),
 ]) + paras(atualizacao2))
fontes2_html = (
 '<li><span class="pl-fonte-titulo">Jornal Volta Grande: Secretaria de Obras inicia limpeza na orla do Morro dos Conventos após vendaval, 27/12/2026</span><br>'
 '<a href="https://fonte.livresom.com/VENTO2026-17" target="_blank" rel="nofollow noopener">fonte.livresom.com/VENTO2026-17</a></li>'
 '<li><span class="pl-fonte-titulo">4oito: vendaval deixa estragos e orla de praia de SC passa por limpeza emergencial, 27/12/2026</span><br>'
 '<a href="https://fonte.livresom.com/VENTO2026-18" target="_blank" rel="nofollow noopener">fonte.livresom.com/VENTO2026-18</a></li>')
# inserir antes dos cards das 21h (style que precede o título de solidariedade)
pagina2_atual = (BASE / "noticias" / f"{slug2}.html").read_text(encoding="utf-8")
i = pagina2_atual.index("🤝 Solidariedade no Morro dos Conventos")
ancora2 = pagina2_atual[pagina2_atual.rfind("<style>", 0, i):i + len("🤝 Solidariedade no Morro dos Conventos")]
pagina2 = atualizar_pagina(slug2, art2, titulo2_antigo, subtitulo2_antigo, label2_antigo,
    "2026-12-27T09:33:00-03:00", bloco2, ancora2, fontes2_html)
assert "VENTO2026-17" in pagina2 and "VENTO2026-18" in pagina2
assert "Decoração de Natal também foi atingida" in pagina2  # galeria 22h19 preservada
assert "voltagrandeonline" not in pagina2 and "4oito.com.br" not in pagina2  # sem link de saída no corpo

# ================= catálogos =================
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
for chave, titulo_f, url_f, materia in [
  ("CELESC2026-17", "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 09h27",
   "https://celgeoweb.celesc.com.br/desktop.html", slug),
  ("VENTO2026-17", "Jornal Volta Grande: Secretaria de Obras inicia limpeza na orla do Morro dos Conventos após vendaval, 27/12/2026",
   "https://voltagrandeonline.com.br/m/noticias/cidades/14775-secretaria-de-obras-inicia-limpeza-na-orla-do-morro-dos-conventos-apos-vendaval/", slug2),
  ("VENTO2026-18", "4oito: vendaval deixa estragos e orla de praia de SC passa por limpeza emergencial, 27/12/2026",
   "https://www.4oito.com.br/noticia/vendaval-deixa-estragos-orla-de-praia-de-sc-passa-por-limpeza-emergencial-90678", slug2)]:
    assert chave not in links, chave
    links[chave] = {"titulo": titulo_f, "url": url_f, "materia": materia, "criado": "2026-12-27"}
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links ok")

sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for s, a in [(slug, art), (slug2, art2)]:
    sn = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(s) +
                r"\.html</loc>.*?<news:title>).*?(</news:title>)",
                lambda m, t=a["titulo"]: m.group(1) + H.escape(t) + m.group(2),
                sn, count=1, flags=re.S)
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemap-news ok")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for s, a, mp3 in [(slug, art, mp3_celesc), (slug2, art2, mp3_vendaval)]:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[s] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{a['audio']}"}
    print("home-audio", s, ha[s])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

subprocess.run(["python3", "tools/gerar-feed.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
