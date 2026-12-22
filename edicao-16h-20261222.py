#!/usr/bin/env python3
"""Edição 16h 22/12/2026 — item 657: Torres inaugura ginásio EMF Alcino
Pedro Rodrigues (fonte primária Prefeitura de Torres, site oficial 22/12).
Item 656 (guarda-vidas Gaivota) já publicado com os números oficiais na
reportagem especial das 14h50 na mesma URL — sem duplicar."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais/Educação)
SLUG = "torres-ginasio-poliesportivo-escola-alcino-pedro-rodrigues-23-milhoes"
CAPA_SRC = BASE / "instagram/capas-16h-20261222/media-generation-foto-jornal-stica-realista-hor-0-608424c5-b086-43e8-92b7-a69ed3339ea3.webp"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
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

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=120000):
    if destino.exists(): return
    for q in (74, 68, 62, 56, 50, 44, 38):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

src = ImageOps.exif_transpose(Image.open(CAPA_SRC)).convert("RGB")
capa_im = src.resize((1200, 675))
salvar_webp(capa_im, BASE / "images" / f"{SLUG}-20261222.webp")
og = BASE / "images" / f"{SLUG}-20261222-og.jpg"
if not og.exists():
    capa_im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
print("og", og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert SLUG not in {d["slug"] for d in dados}, "duplicidade"
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "A Escola Municipal de Ensino Fundamental Alcino Pedro Rodrigues, no bairro Getúlio Vargas, em Torres, ganhou um ginásio poliesportivo novo. A inauguração foi nesta terça-feira (22), com investimento de R$ 2,3 milhões, segundo a Prefeitura de Torres. O ginásio fica na Rua Osvaldo Aranha, nº 670, junto à escola, e passa a atender estudantes, professores e famílias da comunidade escolar.",
 "A solenidade reuniu o prefeito Delci Dimer, o vice-prefeito André Pozzi e a secretária municipal de Educação, Rosa Maria Lummertz, além de secretários municipais, diretores de escolas da rede, pais e alunos. O Legislativo também participou da entrega, representado pelo presidente da Câmara de Vereadores, Igor dos Santos Bereta, e pelos vereadores Dilson Boaventura, Cláudio Freitas e Luciano Raupp.",
 "A obra foi viabilizada pela Concorrência Eletrônica nº 198/2025 e pelo Contrato nº 305/2025, firmado em setembro de 2025 com a Precision Construtora Ltda, com valor contratado inicial de R$ 2.295.000,00 e adequações complementares ao longo da execução para a entrega do ginásio completo. A ordem de serviço é de 19 de setembro de 2025, e a etapa final de acabamentos havia sido anunciada em outubro.",
 "Na prática, o espaço garante aulas de Educação Física e atividades recreativas independentemente do clima, com estrutura para incentivar a prática esportiva e a saúde dos alunos. O ginásio também foi preparado para apresentações culturais, formaturas, reuniões e eventos que aproximam a escola das famílias do Getúlio Vargas.",
 "Serviço — onde: EMF Alcino Pedro Rodrigues, Rua Osvaldo Aranha, nº 670, bairro Getúlio Vargas, Torres. Quando: ginásio inaugurado nesta terça-feira, 22 de dezembro de 2026. Quanto custou: R$ 2,3 milhões, pela Concorrência Eletrônica nº 198/2025 e pelo Contrato nº 305/2025. Como o morador usa: o ginásio atende a comunidade escolar nas aulas e nos eventos da escola; o uso comunitário fora do horário escolar será definido pela Secretaria Municipal de Educação. O Portal LivreSom atualizará esta matéria assim que a prefeitura divulgar as regras de uso pela comunidade.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]
art = {
 "slug": SLUG,
 "titulo": "Torres inaugura ginásio poliesportivo de R$ 2,3 milhões na escola Alcino Pedro Rodrigues",
 "subtitulo": "Novo ginásio da EMF Alcino Pedro Rodrigues, na Rua Osvaldo Aranha, 670, no Getúlio Vargas, foi entregue nesta terça-feira (22) com prefeito, vice e secretária de Educação",
 "resumo": "Torres inaugurou o ginásio poliesportivo da EMF Alcino Pedro Rodrigues, no Getúlio Vargas, com investimento de R$ 2,3 milhões; obra começou com ordem de serviço em setembro de 2025",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Educação", "categoria_key": "educacao",
 "data": "2026-12-22", "hora": "16:00",
 "imagem": SLUG + "-20261222.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Ginásio poliesportivo escolar com quadra demarcada e arquibancada. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Interior de ginásio poliesportivo escolar novo, com quadra demarcada, rede de vôlei, tabelas de basquete, arquibancada e alunos ao fundo",
 "fonte_nome": "Prefeitura de Torres (22/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Educação · Torres · 22/12, 16:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": SLUG + ".mp3", "corpo": corpo,
}
audio(art["audio"], VOZ, art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🏟️ Ginásio novo em Torres — o essencial", [
 ("📍 Onde fica", "EMF Alcino Pedro Rodrigues, Rua Osvaldo Aranha, nº 670, bairro Getúlio Vargas, Torres"),
 ("💰 Quanto custou", "R$ 2,3 milhões — Concorrência nº 198/2025 e Contrato nº 305/2025"),
 ("🏗️ A obra", "Ordem de serviço em 19/09/2025; construção da Precision Construtora Ltda"),
 ("🎓 Para quem", "Alunos, professores e famílias: Educação Física, esporte, formaturas e eventos da escola"),
])
pagina = pagina.replace("<p>A Escola Municipal de Ensino Fundamental", t_cards + "<p>A Escola Municipal de Ensino Fundamental", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}-20261222.webp",
                        f"https://portal.livresom.com/images/{SLUG}-20261222-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-22T16:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 "      <news:keywords>Torres, Educação</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    (BASE / "sitemap-news.xml").write_text(sn[:idx] + entrada + sn[idx:], encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])
