import json, html, subprocess, urllib.parse, re, sys
from pathlib import Path
from PIL import Image
BASE=Path.home()/"workspace/portal-livresom"; TMP=BASE/".tmp-bm-2000-20261228"
sys.path.insert(0,str(BASE))
from tools.portal_player_noticia import compact_news_player
from arts import ARTS

for a in ARTS:
    im=Image.open(TMP/a["src"]).convert("RGB")
    if a.get("crop_bottom"): im=im.crop((0,0,im.size[0],int(im.size[1]*(1-a["crop_bottom"]))))
    w,h=im.size; tw=min(w,int(h*1.5)); th=int(tw/1.5); x=(w-tw)//2; y=0 if a.get("crop_top") else (h-th)//2
    im=im.crop((x,y,x+tw,y+th)).resize((1200,800))
    dest=BASE/"images"/a["img"]
    if dest.exists(): print("img existe",dest.name); continue
    for q in (82,76,70,64,58):
        im.save(dest,quality=q,method=6)
        if dest.stat().st_size<=120_000: break
    print(a["img"],dest.stat().st_size,"q",q)

def make_audio(slug,fala):
    raw=TMP/(slug+"-raw.mp3")
    r=subprocess.run(["/opt/hatch/bin/tts","--text",fala,"--voice","avocado_v2:vd2_suave_cello","--language","pt","--speed","115","--output",str(raw)],capture_output=True,text=True,timeout=300)
    print(slug,"tts",r.returncode,r.stdout[-300:],r.stderr[-200:])
    assert r.returncode==0 and raw.stat().st_size>10000
    out=BASE/"audios"/(slug+".mp3"); assert not out.exists(), out
    subprocess.run(["ffmpeg","-y","-i",str(BASE/".tmp-bm-0435-20261220/sino.mp3"),"-i",str(raw),"-filter_complex","[0:a][1:a]concat=n=2:v=0:a=1[a]","-map","[a]","-codec:a","libmp3lame","-b:a","96k",str(out)],check=True,capture_output=True)
    print(" audio",out.name,out.stat().st_size)

for a in ARTS:
    if (BASE/"audios"/(a["slug"]+".mp3")).exists(): print("audio existe",a["slug"])
    else: make_audio(a["slug"],a["fala"])

d0=json.load(open(BASE/"brasil-mundo.json"))[0]
tpl=(BASE/"brasil-e-mundo"/(d0["slug"]+".html")).read_text()
old_slug,old_tit,old_sub=d0["slug"],d0["titulo"],d0["subtitulo"]
old_img=d0["imagem"].split("/")[-1]
old_alt=re.search(r'<img src="/images/'+re.escape(old_img)+r'" alt="([^"]*)"',tpl).group(1)
for a in ARTS:
    p=tpl.replace(old_slug,a["slug"]).replace(html.escape(old_tit),html.escape(a["titulo"])).replace(old_tit,a["titulo"])
    p=p.replace(html.escape(old_sub),html.escape(a["subtitulo"])).replace(old_sub,a["subtitulo"])
    p=p.replace(old_img,a["img"]).replace(old_alt,html.escape(a["alt"]))
    p=re.sub(r"<figcaption>[^<]*</figcaption>",f"<figcaption>{html.escape(a['credito'])}</figcaption>",p,count=1)
    p=p.replace(d0["data"],"2026-12-28T20:00:00-03:00")
    p=re.sub(r'<span class="section-label">[^<]*</span>',f'<span class="section-label">{a["catlabel"]} · 28/12, 20:00</span>',p)
    pass
    p=re.sub(r'<meta property="article:section" content="[^"]*">',f'<meta property="article:section" content="{a["catlabel"]}">',p)
    p=re.sub(r'"articleSection": "[^"]*"',f'"articleSection": "{a["catlabel"]}"',p)
    p=re.sub(r'(/ Brasil e Mundo</a> / )[^<\n]*',lambda mm: mm.group(1)+a['catlabel'],p)
    inner="".join(f'<div class="pl-servico-card"><b>{html.escape(b)}</b><span>{html.escape(t)}</span></div>' for b,t in a["cards"])
    cards_html=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style><div class="pl-servico-cards">'+inner+'</div>\n')
    blocos=[subprocess.run(["python3","tools/fonte_curta.py","bloco",fc],cwd=BASE,capture_output=True,text=True,check=True).stdout.strip() for fc in a["fonte_curta"]]
    bloco=blocos[0]
    for extra in blocos[1:]:
        li=re.search(r"<li>.*?</li>",extra,re.S).group(0)
        bloco=bloco.replace("</ul></section>",li+"</ul></section>",1)
    corpo=cards_html+"\n".join(f"        <p>{html.escape(x)}</p>" for x in a["paras"])+'\n        '+bloco+'\n        <p>Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.</p>'
    p2=re.sub(r'(<div class="artigo-corpo">).*?(</div>\s*<p class="source)',lambda mm: mm.group(1)+"\n"+corpo+"\n    "+mm.group(2),p,flags=re.S)
    assert p2!=p; p=p2
    p=re.sub(r'<p class="source fonte-box">Fonte: [^<]*</p>',f'<p class="source fonte-box">Fonte: {html.escape(a["fonte"])}</p>',p)
    wa=urllib.parse.quote(f'{a["titulo"]} — Portal LivreSom https://portal.livresom.com/brasil-e-mundo/{a["slug"]}.html',safe='')
    p=re.sub(r'https://wa\.me/\?text=[^"]+',f'https://wa.me/?text={wa}',p)
    rel=""
    for o in ARTS:
        if o is a: continue
        rel+=f'''        <article class="bm-card" data-cat="{o['cat']}">
          <span class="bm-selo">🌎 {o['catlabel']} · 28/12, 20:00</span>
          <h3><a href="/brasil-e-mundo/{o['slug']}.html">{html.escape(o['titulo'])}</a></h3>
        </article>
'''
    p2=re.sub(r'(<section class="relacionadas">.*?<h2 class="section-title"><span>Mais de Brasil e Mundo</span></h2>).*?(</section>)',lambda mm: mm.group(1)+"\n"+rel+"  "+mm.group(2),p,flags=re.S)
    assert p2!=p; p=p2
    assert old_slug not in p and "FINANCEIRO2026" not in p, a["slug"]
    for marker in ["Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2"]:
        assert marker not in p, (a["slug"],marker)
    destino=BASE/"brasil-e-mundo"/f"{a['slug']}.html"
    assert not destino.exists(), destino
    destino.write_text(compact_news_player(p),encoding="utf-8")
    print("pagina",destino.name,len(p))

d=json.load(open(BASE/"brasil-mundo.json"))
assert not any(i["slug"] in [a["slug"] for a in ARTS] for i in d)
new=[dict(slug=a["slug"],categoria=a["cat"],titulo=a["titulo"],subtitulo=a["subtitulo"],imagem="/images/"+a["img"],url=f"/brasil-e-mundo/{a['slug']}.html",audio=f"/audios/{a['slug']}.mp3",data="2026-12-28T20:00:00-03:00",fonte=a["fonte"],fonte_url=a["fonte_url"]) for a in ARTS]
json.dump(new+d,open(BASE/"brasil-mundo.json","w"),ensure_ascii=False,indent=1)
print("json",len(new+d))

area=(BASE/"brasil-e-mundo.html").read_text()
cards=""
for a in ARTS:
    cards+=f'''      <article class="bm-card" data-cat="{a['cat']}" data-dia="2026-12-28" data-slug="{a['slug']}">
        <a href="/brasil-e-mundo/{a['slug']}.html"><img src="/images/{a['img']}" alt="{html.escape(a['alt'])}" loading="lazy"></a>
        <p class="img-caption">{html.escape(a['credito'])}</p>
        <span class="bm-selo">🌎 {a['catlabel']} · 28/12, 20:00</span>
        <h3><a href="/brasil-e-mundo/{a['slug']}.html">{html.escape(a['titulo'])}</a></h3>
        <p>{html.escape(a['subtitulo'])}</p>
        <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
      </article>
'''
anchor='  <section class="bm-lista" aria-label="Notícias de Brasil e Mundo">\n'
assert anchor in area and ARTS[0]["slug"] not in area
area=area.replace(anchor,anchor+cards,1)
(BASE/"brasil-e-mundo.html").write_text(area)
print("area ok")

sm=(BASE/"sitemap.xml").read_text()
entries="".join(f'''  <url>
    <loc>https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html</loc>
    <lastmod>2026-12-28</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.8</priority>
  </url>
''' for a in ARTS)
assert ARTS[0]["slug"] not in sm
sm=sm.replace("  <url>\n",entries+"  <url>\n",1)
(BASE/"sitemap.xml").write_text(sm)
print("sitemap ok")

print("build ok")
