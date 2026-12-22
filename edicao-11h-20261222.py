#!/usr/bin/env python3
"""Edição das 11h de terça, 22/12/2026 — coleta 10:21:
628 Meleiro coleta de lixo na véspera de Natal (24/12) a partir das 10h
(nova, serviço, fonte primária Prefeitura de Meleiro);
627 atualização da matéria do calendário de verão do Arroio na mesma URL:
show Ruan Machado 29/12 19h30 + IRA! 21h30, áudio -v6.
Segurados: 629/630/631 (Criciúma, cota 10%, apurar PM).
Guarda-vidas Gaivota sem desfecho localizado — retorno ~11h30 mantido.
Balneabilidade IMA segue relatório nº 3, de 18/12, já publicado."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
DEFAULT = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais/serviço/cultura)

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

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

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug

def capa(slug, src):
    im = Image.open(src).convert("RGB").resize((1200, 675))
    webp = BASE / "images" / f"{slug}-20261222.webp"
    og = BASE / "images" / f"{slug}-20261222-og.jpg"
    if not webp.exists():
        for q in (72, 66, 60, 54, 48, 42, 36):
            im.save(webp, "WEBP", quality=q, method=6)
            if webp.stat().st_size <= 120000: break
    if not og.exists():
        im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("capa", slug, webp.stat().st_size, og.stat().st_size)
    assert webp.stat().st_size <= 122880

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
IMG = Path.home() / "workspace/imagine_media"

# ---- matéria nova: Meleiro coleta de lixo (item 628) ----
slug = "meleiro-coleta-lixo-vespera-natal-24-dezembro-10h"
assert slug not in {d["slug"] for d in dados}
capa(slug, IMG / "media-generation-photo-realistic-news-photograp-0-328dfde6-2886-46e1-97fb-dd368904147b.webp")
corpo = [
 "⏳ Validade deste serviço: quinta-feira, 24/12/2026, véspera de Natal, a partir das 10h (Prefeitura de Meleiro). Depois disso, considere encerrado e confira a atualização mais recente.",
 "A coleta de lixo em Meleiro na véspera de Natal, quinta-feira (24), será realizada a partir das 10h da manhã. O aviso foi divulgado pela Prefeitura de Meleiro nesta terça-feira (22), para que os moradores se programem e deixem o lixo disponível para a coleta nesse horário.",
 "Quem costuma colocar o lixo para fora mais cedo deve ficar atento à mudança: na quinta-feira (24), o recolhimento começa às 10h. A orientação da Prefeitura é deixar o material disponível antes desse horário, no local de costume, para não perder a passagem do caminhão.",
 "Serviço — onde: Meleiro, nas rotas habituais da coleta de lixo do município. Quando: quinta-feira, 24 de dezembro de 2026, véspera de Natal, a partir das 10h. Como o morador usa: deixar o lixo disponível para a coleta antes das 10h, no ponto de costume. O Portal LivreSom atualizará esta matéria se a Prefeitura divulgar horário especial também para a véspera de Ano Novo, em 31 de dezembro.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom."]
art = {
 "slug": slug,
 "titulo": "Coleta de lixo em Meleiro na véspera de Natal será a partir das 10h; veja o horário",
 "subtitulo": "Prefeitura avisou nesta terça (22) que o recolhimento de quinta-feira (24) começa às 10h; morador deve deixar o lixo disponível antes desse horário",
 "resumo": "Coleta de lixo em Meleiro na quinta-feira (24), véspera de Natal, será a partir das 10h, segundo a Prefeitura; deixe o lixo disponível antes desse horário",
 "cidade": "Meleiro", "cidade_key": "meleiro", "cidades_keys": ["meleiro"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-22", "hora": "11:00",
 "imagem": slug + "-20261222.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Caminhão de coleta de lixo com dois coletores uniformizados recolhendo sacos de lixo em rua residencial de cidade pequena pela manhã",
 "fonte_nome": "Prefeitura de Meleiro (22/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Meleiro · 22/12, 11:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], DEFAULT, art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🗑️ Coleta de lixo em Meleiro — véspera de Natal", [
 ("📅 Quinta-feira (24)", "Véspera de Natal, coleta de lixo em Meleiro"),
 ("🕙 A partir das 10h", "Horário de início do recolhimento divulgado pela Prefeitura"),
 ("🏠 Deixe o lixo pronto", "Material disponível antes das 10h, no ponto de costume"),
 ("📍 Rotas habituais", "Aviso vale para a coleta do município; confira a atualização mais recente"),
])
pagina = pagina.replace("<p>A coleta de lixo em Meleiro", t_cards + "<p>A coleta de lixo em Meleiro", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}-20261222.webp",
                        f"https://portal.livresom.com/images/{slug}-20261222-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-22T11:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]

# ---- atualização calendário de verão do Arroio (item 627, mesma URL) ----
aslug = "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos"
a = next(d for d in dados if d["slug"] == aslug)
a["subtitulo"] = "Noite de aniversário em 29 de dezembro terá Ruan Machado às 19h30 e show nacional do IRA! às 21h30; calendário oficial prevê solenidade dos 31 anos às 20h30, no Palco Central"
a["resumo"] = "Prefeitura do Arroio divulgou show de Ruan Machado às 19h30 de 29 de dezembro, antes do IRA! às 21h30, na noite dos 31 anos do município; calendário de verão segue até o Carnarroio"
atualizacao = ("Atualização — 22/12/2026 hr11:00: a noite de aniversário de Balneário Arroio do Silva ganhou mais um show. A Prefeitura divulgou nesta terça-feira (22) que, na terça-feira, 29 de dezembro, a programação da Temporada de Verão 2027 terá show com Ruan Machado a partir das 19h30 e, depois, o show nacional da banda IRA!, às 21h30. O calendário oficial de verão já trazia para a mesma noite a solenidade em comemoração aos 31 anos do município, às 20h30, no Palco Central, seguida do IRA! no mesmo palco. Serviço — onde: Balneário Arroio do Silva, com a solenidade dos 31 anos e o IRA! no Palco Central, conforme o calendário oficial. Quando: terça-feira, 29 de dezembro de 2026, Ruan Machado às 19h30 e IRA! às 21h30. Como o morador participa: a noite faz parte da programação oficial da Temporada de Verão 2027 do município; o Portal LivreSom atualizará esta matéria assim que a Prefeitura confirmar as informações sobre a entrada e a estrutura da noite.")
if not a["corpo"][1].startswith("Atualização — 22/12/2026 hr11:00"):
    a["corpo"].insert(1, atualizacao)
a["fonte_nome"] = "Prefeitura de Balneário Arroio do Silva (22/12/2026) e calendário oficial do verão"
a["audio"] = aslug + "-v6.mp3"
audio(a["audio"], DEFAULT, a["titulo"] + ". " + a["corpo"][0] + " " + atualizacao +
      " Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.")
pagina = gp.render_artigo(a, dados)
a_cards = cards("🎂 Aniversário do Arroio — terça-feira, 29 de dezembro", [
 ("🎤 Ruan Machado às 19h30", "Show divulgado pela Prefeitura nesta terça (22)"),
 ("🎸 IRA! às 21h30", "Show nacional na noite dos 31 anos do município"),
 ("🏛️ Solenidade às 20h30", "Comemoração dos 31 anos no Palco Central, pelo calendário oficial"),
 ("📅 Temporada de Verão 2027", "Programação de dezembro a fevereiro, até o Carnarroio"),
])
pagina = pagina.replace("<p>Atualização — 22/12/2026 hr11:00", a_cards + "<p>Atualização — 22/12/2026 hr11:00", 1)
travas(pagina, aslug)
(BASE / "noticias" / f"{aslug}.html").write_text(pagina, encoding="utf-8")
print("pagina arroio atualizada", len(pagina))

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
