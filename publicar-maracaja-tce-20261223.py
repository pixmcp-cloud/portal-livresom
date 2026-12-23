#!/usr/bin/env python3
"""Publica TCE contas Maracajá 2025 (23/12/2026) sobre catálogo já com Arroio+Lira."""
import html as H, importlib.util, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "tools"))
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
exec(open(BASE / "publicar-arroio-lira-20261223.py").read().split("dados = json.loads")[0].split("ARTS = []")[0].split('spec = importlib')[0].replace("#!/usr/bin/env python3","").split('"""')[2] if False else "")
# helpers copiados do padrão
ML = Path.home() / "workspace/user/media_library"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"
def audio(mp3nome, texto):
    mp3 = BASE / "audios" / mp3nome
    if mp3.exists(): print("audio existe"); return
    bruto = mp3.with_name(".bruto-" + mp3nome)
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:120]); assert x.returncode == 0 and bruto.exists(), x.stderr[:300]
    assert VOZ in x.stdout
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink(); print("audio", mp3.stat().st_size)
CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#064e3b,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,78,59,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b,s in itens: c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'
def travas(p):
    for m in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","/leitor-noticias.","/portal-player-editorial."):
        assert m not in p, m
    assert "/portal-leitor-compacto.css?v=4" in p and p.count('name="portal:audio"') == 1

S = "maracaja-tce-recomenda-aprovacao-contas-2025-parecer-previo-220-2026"
dados = json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"].startswith("telemensagem-alpha")
assert not any(d["slug"]==S for d in dados), "duplicidade"
src = ImageOps.exif_transpose(Image.open(ML/"image/71/71c641c26df80c6bac896bf8c293852dc45eeb38d561e16669538b0b718e7e7a.jpg")).convert("RGB")
w,h = src.size; alvo=int(w*9/16); topo=max(0,min(h-alvo,int((h-alvo)*0.4))) if h>alvo else 0
im = src.crop((0,topo,w,topo+alvo)).resize((1200,675))
dest = BASE/"images"/f"{S}-20261223.webp"
if not dest.exists():
    for q in (80,74,68,62,56,50,44,38):
        im.save(dest,"WEBP",quality=q,method=6)
        if dest.stat().st_size<=140000: break
og = BASE/"images"/f"{S}-20261223-og.jpg"
if not og.exists(): im.resize((1200,630)).save(og,"JPEG",quality=85,optimize=True)
print("capa",dest.stat().st_size,"og",og.stat().st_size)

reg0=json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
sc=None
for k,v in reg0.get("links",{}).items():
    if v.get("materia")==S: sc=k
if not sc:
    sc=subprocess.run(["python3",str(BASE/"tools/fonte_curta.py"),"proximo","CONTASMARACAJA2026"],capture_output=True,text=True).stdout.strip()
    r=subprocess.run(["python3",str(BASE/"tools/fonte_curta.py"),"registrar",sc,"TCE/SC — Tribunal de Contas de Santa Catarina","https://www.tcesc.tc.br",S],capture_output=True,text=True)
    print(r.stdout,r.stderr); assert r.returncode==0
print("fonte",sc)

corpo=[
 "O Tribunal de Contas de Santa Catarina, o T C E barra S C, recomendou à Câmara de Vereadores a aprovação das contas de 2025 da Prefeitura de Maracajá. A recomendação consta do Parecer Prévio número 220 de 2026, do Tribunal Pleno.",
 "As contas são do primeiro ano de gestão do prefeito Anibal Brambila e do vice-prefeito Rudi Dassoler. Com o parecer prévio, o julgamento final das contas cabe à Câmara de Vereadores.",
 "O secretário municipal Vladimir Bitencourt agradeceu à equipe de Contabilidade pelo trabalho na prestação de contas.",
 "Redação Portal LivreSom, com informações da Prefeitura de Maracajá. Narração: repórter do Portal LivreSom."]
# corpo escrito sem grafia de TTS
corpo_txt=[corpo[0].replace("Tribunal de Contas de Santa Catarina, o T C E barra S C,","Tribunal de Contas de Santa Catarina (TCE/SC)")] + corpo[1:]
art={
 "slug":S,"data":"2026-12-23","hora":"16:55",
 "titulo":"Maracajá: TCE/SC recomenda aprovação das contas de 2025 da Prefeitura",
 "subtitulo":"Parecer Prévio 220/2026, do Tribunal Pleno, trata do primeiro ano do prefeito Anibal Brambila e do vice Rudi Dassoler",
 "resumo":"TCE/SC recomendou à Câmara a aprovação das contas de 2025 de Maracajá, no Parecer Prévio 220/2026 do Tribunal Pleno",
 "cidade":"Maracajá","cidade_key":"maracaja","cidades_keys":["maracaja"],
 "categoria":"Política","categoria_key":"politica",
 "imagem":S+"-20261223.webp","img_w":1200,"img_h":675,
 "imagem_credito":"Foto: Prefeitura de Maracajá/divulgação","imagem_tipo":"foto",
 "img_alt":"Registro da Prefeitura de Maracajá relacionado às contas de 2025",
 "fonte_nome":"Prefeitura de Maracajá",
 "fontes":[{"titulo":"TCE/SC — Tribunal de Contas de Santa Catarina","slug_curto":sc}],
 "fonte_url":"","destaque":False,"secao":"grid","data_cat":"","data_city":"",
 "label":"Política · Maracajá · 23/12, 16:55",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":S+".mp3","corpo":corpo_txt,"ordem":max(d.get("ordem",0) for d in dados)+1}
audio(art["audio"], art["titulo"]+". "+" ".join(corpo))
dados[1:1]=[art]
pagina=gp.render_artigo(art,dados)
ancora="<p>O Tribunal de Contas"
assert ancora in pagina
t=cards("🧾 Contas de 2025 de Maracajá — o que decidiu o TCE/SC",[
 ("✅ Recomendação","Aprovação das contas de 2025 da Prefeitura"),
 ("📄 Parecer Prévio 220/2026","Decisão do Tribunal Pleno do TCE/SC"),
 ("🏛️ Próxima etapa","Julgamento final cabe à Câmara de Vereadores"),
 ("👥 Gestão avaliada","1º ano do prefeito Anibal Brambila e do vice Rudi Dassoler")])
pagina=pagina.replace(ancora,t+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{S}-20261223.webp",f"https://portal.livresom.com/images/{S}-20261223-og.jpg")
travas(pagina)
(BASE/"noticias"/f"{S}.html").write_text(pagina,encoding="utf-8")
print("pagina",len(pagina))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{S}.html"
if u not in sm: sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>",1)
if u not in sn:
    e=("  <url>\n"f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n"
       f"      <news:publication_date>2026-12-23T16:55:00-03:00</news:publication_date>\n      <news:title>{H.escape(art['titulo'])}</news:title>\n      <news:keywords>Maracajá, Política</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>"); sn=sn[:idx]+e+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8"); (BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias.json",len(dados),[d["slug"] for d in dados[:5]])
