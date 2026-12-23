#!/usr/bin/env python3
"""Publica matéria exclusiva do Franco: enxurrada de 1995, Timbé do Sul,
31 anos. Ordem Maikon 23/12/2026 11:53 publicar direto, capa foto
restaurada de Nova Veneza (arquivo Sergio Ghislandi/acervo Carlos Savi)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
ML = Path.home() / "workspace/user/media_library/image"
S = "timbe-do-sul-enxurrada-1995-31-anos-memoria-figueira-bordignon-exclusivo-franco"

def audio(mp3nome, voz, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe", mp3nome); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:160]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#3f2d20,#7f1d1d);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(80,40,20,.25)}'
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
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, marca
    assert "/portal-leitor-compacto.css?v=4" in pagina
    assert "/portal-leitor-compacto.js?v=4" in pagina
    assert pagina.count('name="portal:audio"') == 1

def salvar_webp(im, destino, teto=140000):
    if destino.exists(): return
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

# capa restaurada Nova Veneza, recorte 16:9 sem esticar, crédito na lateral preservado
src = ImageOps.exif_transpose(Image.open(ML / "e8/e89b70f7903af78d6b6dab3000e6883946d566e78b8ca40ad31886b7fe47d7ac.jpg")).convert("RGB")
w, h = src.size; alvo = int(w * 9 / 16); topo = max(0, int((h - alvo) * 0.45))
capa_im = src.crop((0, topo, w, topo + alvo)).resize((1200, 675), Image.LANCZOS)
salvar_webp(capa_im, BASE / "images" / f"{S}-20261223.webp", 120000)
og = BASE / "images" / f"{S}-20261223-og.jpg"
if not og.exists():
    capa_im.resize((1200, 630)).save(og, "JPEG", quality=85, optimize=True)
print("og", og.stat().st_size)

GALERIA = [
 ("99/9908bf9e6c3688a8c9ce861cbc189f1dd6fd72e3e6cbc90a995beca5c49ff4ab.jpg",
  "Vista aérea do vale devastado pela enxurrada de 23 de dezembro de 1995", "Arquivo/Divulgação"),
 ("f8/f8fff1f2aa4adadd7efdf1fc289b9ce5f067cb96411fe6b17c6ea0a5c84ee91d.jpg",
  "Leito de pedras do rio na comunidade atingida pela enxurrada", "Arquivo/Divulgação"),
 ("e2/e2489f02aefcff35de17adf6239ebf04599caeb674cfa721fb6e9f6a0df8ae44.jpg",
  "Casa atingida pela enxurrada, com a parede de troncos trazidos pela água", "Arquivo/Divulgação"),
 ("1e/1e79f7c71c1c710826b2ab7aa58c2026c90a7d6185a232ec5e8f609900db8563.jpg",
  "Ruína da escola da comunidade, entre eucaliptos, décadas depois da tragédia", "Arquivo/Divulgação"),
 ("2e/2e3d05897a21a8a9ead04c828582f778c56ec448900569b6b6a0e51d6f3a5875.jpg",
  "Memorial em Figueira Bordignon com os nomes das 16 vítimas e a inscrição “A água levou… a lembrança ficou”", "Arquivo/Divulgação"),
]
figs = []
for i, (rel, legenda, credito) in enumerate(GALERIA, start=2):
    im = ImageOps.exif_transpose(Image.open(ML / rel)).convert("RGB")
    im.thumbnail((1000, 1000))
    nome = f"{S}-20261223-{i}.webp"
    salvar_webp(im, BASE / "images" / nome)
    figs.append(f'<figure class="artigo-foto"><img src="../images/{nome}" alt="{H.escape(legenda)}" loading="lazy">'
                f'<figcaption>{H.escape(legenda)}. Foto: {credito}</figcaption></figure>')
galeria_html = '<h2 class="pl-servico-titulo">📸 Registros da tragédia e do memorial</h2>' + "".join(figs)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert not any(d["slug"] == S for d in dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
nomes = ("Ademir da Silva de Oliveira, Angelina Pelizzari, Arlindo da Silva, "
 "Eraides Rodrigues da Silva, Franciele Donadel, Ivan Donadel, Jair Turossi Boeira, "
 "Gessica Quirino Donadel, João Miranda, Leonel Faustino de Oliveira, Liege Mota da Silva, "
 "Maria Glória Mota da Silva, Selma Macedo da Silva, Terezinha Waterkemper Donadel, "
 "Vanoir da Silva Lopes e Vandro Sergio Lopes")
corpo = [
 "EXCLUSIVO — Trinta e um anos depois, a enxurrada de 23 de dezembro de 1995 segue marcada na memória de Timbé do Sul. Na véspera daquele Natal, a chuva intensa provocou deslizamentos que represaram o Rio Figueira; quando as barreiras naturais se romperam, uma onda de água e lama desceu sobre a comunidade de Figueira Bordignon, a cerca de 9 quilômetros do Centro, destruindo casas, plantações e a escola local. Dezesseis pessoas morreram, e dois corpos nunca foram localizados.",
 "Quem viveu aquele dia guarda cenas que o tempo não apaga. Entre os relatos mais lembrados na comunidade está o de Dionísio Bordignon, já falecido, que escapou com a família refugiado numa goiabeira enquanto a água passava. Histórias como a dele ajudam a entender por que, mais de três décadas depois, o assunto ainda emociona quem conversa sobre a tragédia em Timbé do Sul.",
 "A enxurrada não atingiu só Timbé do Sul: os efeitos daquela chuva também foram sentidos em Jacinto Machado, Forquilhinha e Siderópolis. Em Nova Veneza, o registro da época mostra moradores reunidos na rua molhada sob a faixa de Feliz Natal e Feliz 1996 — o retrato de um fim de ano que, para toda a região, ficou marcado pela tragédia vizinha.",
 "Na comunidade de Figueira Bordignon, um memorial preserva os nomes das 16 vítimas: " + nomes + ". Na placa, a inscrição resume o sentimento de quem ficou: “A água levou… a lembrança ficou”.",
 "De lá para cá, o monitoramento e a atuação da Defesa Civil evoluíram, com mais prevenção e acompanhamento das áreas de risco. Mas, para as famílias e para a comunidade, cada 23 de dezembro segue sendo um dia de lembrar — e de respeitar a força da natureza que, em 1995, mudou para sempre a história de Timbé do Sul.",
 "Por Franco Vasconcellos e Souza — Portal LivreSom, em reportagem exclusiva com a comunidade de Figueira Bordignon. Narração: repórter do Portal LivreSom."]
art = {
 "slug": S, "data": "2026-12-23", "hora": "12:10",
 "titulo": "EXCLUSIVO: Enxurrada de 1995 completa 31 anos e segue marcada na memória de Timbé do Sul",
 "subtitulo": "Tragédia de 23 de dezembro de 1995 matou 16 pessoas em Figueira Bordignon, dois corpos nunca foram localizados e o memorial guarda os nomes: “A água levou… a lembrança ficou”",
 "resumo": "Exclusivo: 31 anos da enxurrada de 1995 em Timbé do Sul, com 16 mortos em Figueira Bordignon, memorial com os nomes das vítimas e relatos de quem viveu a tragédia",
 "cidade": "Timbé do Sul", "cidade_key": "timbe-do-sul", "cidades_keys": ["timbe-do-sul"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem": S + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Moradores de Nova Veneza reunidos na rua após a enxurrada de dezembro de 1995, sob faixa de Feliz Natal e Feliz 1996. Foto: Arquivo Sergio Ghislandi, acervo pessoal de Carlos Savi",
 "imagem_tipo": "foto",
 "img_alt": "Moradores de Nova Veneza na rua molhada em dezembro de 1995, sob faixa desejando Feliz Natal e Feliz 1996, registro da época da enxurrada",
 "fonte_nome": "Franco Vasconcellos e Souza, no local (Portal LivreSom)",
 "fonte_url": "", "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "label": "EXCLUSIVO · Cidade · Timbé do Sul · 23/12, 12:10",
 "autor": "Franco Vasconcellos e Souza", "autor_url": "/franco.html",
 "autor_foto": "/franco-vasconcellos-colunista-20261215-480.webp",
 "audio": S + ".mp3", "corpo": corpo, "ordem": ordem_max + 1,
}
audio(art["audio"], "avocado_v2:vdc_5723_pt_br_2324b424", art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🕯️ A enxurrada de 1995 — o essencial", [
 ("📅 Quando", "23 de dezembro de 1995, véspera de Natal — 31 anos hoje"),
 ("📍 Onde", "Figueira Bordignon, a cerca de 9 km do Centro de Timbé do Sul"),
 ("🕯️ Vítimas", "16 mortos; dois corpos nunca foram localizados"),
 ("🌊 O que aconteceu", "Deslizamentos represaram o Rio Figueira e a onda de água e lama destruiu a comunidade"),
 ("🪦 Memorial", "Guarda os 16 nomes: “A água levou… a lembrança ficou”"),
])
ancora = "<p>EXCLUSIVO — Trinta e um anos"
assert ancora in pagina
pagina = pagina.replace(ancora, t_cards + ancora, 1)
pagina = pagina.replace("<p>Por Franco Vasconcellos", galeria_html + "<p>Por Franco Vasconcellos", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{S}-20261223.webp",
                        f"https://portal.livresom.com/images/{S}-20261223-og.jpg")
travas(pagina)
(BASE / "noticias" / f"{S}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

u = f"https://portal.livresom.com/noticias/{S}.html"
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>")
    (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
if u not in sn:
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n"
     "      <news:publication_date>2026-12-23T12:10:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     "      <news:keywords>Timbé do Sul, Cidade</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    (BASE / "sitemap-news.xml").write_text(sn[:idx] + entrada + sn[idx:], encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])
