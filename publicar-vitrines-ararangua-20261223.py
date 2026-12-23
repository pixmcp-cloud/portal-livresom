#!/usr/bin/env python3
"""Edição 18h 23/12/2026: Concurso de Vitrines de Natal da CDL Araranguá (coleta item 729)."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "tools"))
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
S = "ararangua-cdl-concurso-vitrines-natal-vencedores-casa-nena-primeiro"
HORA = "18:00"
CAPA_SRC = BASE / ".tmp-edicao-1800-20261223/media-generation-foto-jornal-stica-foto-realist-0-c84308fb-8aac-4ffb-85d2-5152b3ccea6f.webp"

def audio(mp3nome, voz, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#b45309);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(127,29,29,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=120000):
    if destino.exists(): return
    for q in (82, 76, 70, 64, 58, 52, 46, 40):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

src = ImageOps.exif_transpose(Image.open(CAPA_SRC)).convert("RGB")
im = src.resize((1200, 675))
salvar_webp(im, BASE / "images" / f"{S}-20261223.webp")
og = BASE / "images" / f"{S}-20261223-og.jpg"
if not og.exists(): im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
print("og", og.stat().st_size)

slug_curto = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "proximo", "VITRINES2026"],
                            capture_output=True, text=True).stdout.strip()
reg = subprocess.run(["python3", str(BASE / "tools/fonte_curta.py"), "registrar", slug_curto,
                      "Portal Litoral Sul — CDL Araranguá entrega premiação do Concurso de Vitrines de Natal (22/12/2026)",
                      "https://portallitoralsul.com.br/noticia/60036/cdl-ararangua-entrega-premiacao-aos-vencedores-da-primeira-edicao-do-concurso-de-vitrines", S],
                     capture_output=True, text=True)
print(reg.stdout, reg.stderr); assert reg.returncode == 0
print("fonte curta", slug_curto)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == S for d in dados), "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "A Casa Nena Decorações venceu a primeira edição do Concurso de Vitrines de Natal da Câmara de Dirigentes Lojistas (CDL) de Araranguá. A entrega dos prêmios foi na manhã de terça-feira, 22 de dezembro, durante o programa Estúdio 95, da Rádio Araranguá FM, transmitido do Palquinho do Calçadão, no Centro da cidade.",
 "Em segundo lugar ficou a La Rue Moda e, em terceiro, a Lookcam Energia Solar e Segurança Eletrônica. Os prêmios foram de R$ 3 mil para a vencedora, R$ 2 mil para a segunda colocada e R$ 1 mil para a terceira, além de troféu e certificado para as três empresas.",
 "As vitrines foram avaliadas por uma comissão julgadora independente, formada por profissionais com conhecimento técnico e sem vínculo com a CDL Araranguá. A iniciativa foi criada para incentivar a criatividade dos lojistas, valorizar o comércio local e deixar a cidade mais bonita e acolhedora no período natalino.",
 "A presidente da CDL Araranguá, Rejane Silva de Araújo, afirmou que a entidade reconheceu o empenho de empresários e equipes que dedicaram tempo e criatividade para oferecer uma experiência especial aos consumidores, e que a primeira edição pode se consolidar como tradição no município.",
 "Serviço — o Natal Premiado da CDL Araranguá segue até 29 de dezembro: a cada R$ 100 em compras nas lojas participantes, o consumidor recebe um cupom, limitado a três por compra. O sorteio será no dia 30 de dezembro, às 16h, na sede da CDL, com transmissão ao vivo pelo Instagram da entidade. São 15 scooters elétricas e 10 bicicletas elétricas para os consumidores.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul e da CDL Araranguá. Narração: repórter do Portal LivreSom."]
art = {
 "slug": S, "data": "2026-12-23", "hora": HORA,
 "titulo": "Araranguá: Casa Nena vence o Concurso de Vitrines de Natal da CDL; veja os premiados",
 "subtitulo": "La Rue Moda ficou em segundo e a Lookcam em terceiro; prêmios de R$ 3 mil, R$ 2 mil e R$ 1 mil foram entregues no Calçadão",
 "resumo": "CDL Araranguá entregou os prêmios da primeira edição do Concurso de Vitrines de Natal: Casa Nena Decorações em primeiro, La Rue Moda em segundo e Lookcam em terceiro",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "cidades_keys": ["ararangua"],
 "categoria": "Comércio", "categoria_key": "comercio",
 "imagem": S + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Vitrine natalina de loja de decorações em rua comercial ao entardecer. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Vitrine de loja de decorações com árvore de Natal, guirlandas e luzes douradas em rua comercial ao entardecer, com pedestres na calçada",
 "fonte_nome": "Portal Litoral Sul, com informações da CDL Araranguá (22/12/2026)",
 "fontes": [{"titulo": "Portal Litoral Sul — CDL Araranguá entrega premiação do Concurso de Vitrines de Natal (22/12/2026)", "slug_curto": slug_curto}],
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": f"Comércio · Araranguá · 23/12, {HORA}",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": S + ".mp3", "corpo": corpo, "ordem": ordem_max + 1,
}
texto_tts = (art["titulo"] + ". " + " ".join(corpo)).replace("(CDL)", "(C D L)").replace("CDL Araranguá", "C D L Araranguá").replace("da CDL,", "da C D L,").replace("sede da CDL", "sede da C D L")
audio(art["audio"], "avocado_v2:vdc_5723_pt_br_2324b424", texto_tts)
dados[1:1] = [art]
t_cards = cards("🎄 Concurso de Vitrines de Natal — premiados", [
 ("🥇 1º Casa Nena Decorações", "R$ 3.000, troféu e certificado"),
 ("🥈 2º La Rue Moda", "R$ 2.000, troféu e certificado"),
 ("🥉 3º Lookcam", "Energia Solar e Segurança Eletrônica — R$ 1.000, troféu e certificado"),
 ("📍 Entrega no Calçadão", "Manhã de terça-feira, 22/12, no Palquinho do Calçadão de Araranguá"),
])
pagina = gp.render_artigo(art, dados)
ancora = "<p>A Casa Nena Decorações venceu"
assert ancora in pagina
pagina = pagina.replace(ancora, t_cards + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{S}-20261223.webp",
                        f"https://portal.livresom.com/images/{S}-20261223-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{S}.html").write_text(pagina, encoding="utf-8")
print("pagina", S, len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{S}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>", 1)
if u not in sn:
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n"
     f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     "      <news:keywords>Araranguá, Comércio</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
