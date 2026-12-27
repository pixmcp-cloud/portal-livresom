#!/usr/bin/env python3
"""Atualização 27/12/2026 10:30 — limpeza orla Morro dos Conventos:
release Prefeitura Araranguá enviado por Maikon (Sandro Ramos/Odilon
Pietch, desde 6h) + 4 fotos reais timbradas. Mesma URL do vendaval."""
import json, re, subprocess
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
BASE = Path(__file__).resolve().parent
ML = BASE.parent / "user/media_library/image"
slug = "ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
audio = slug + "-v4.mp3"
logo = Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")

def timbra(im):
    w,h = im.size; lw = int(w*0.34); lh = int(logo.height*lw/logo.width)
    lg = logo.resize((lw,lh))
    pill = Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d = ImageDraw.Draw(pill); d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill); im.paste(lg,(30,26),lg)
    return im

fotos = [("f7/f7b551aacf760cb8f0368699e37baa3d6dfa73f0b73ddf43807ff9a5b3bf6394.jpg","caminhao"),
         ("9e/9ed26feeb6df31ad957079fb4fe0caea939c5f77f513b01c29137cb4b452e0a5.jpg","equipe-sacos"),
         ("ec/ec47c4d170627ca96cc488289f457a03ccb9bb0795d8883482897e08e537baa0.jpg","passarela"),
         ("05/057ad854ee8de79ff969b16be8e6ad46e45070bd8779d9beb12940badfd8d31e.jpg","equipe-caminhao")]
galeria = []
for rel,nome in fotos:
    src = Image.open(ML/rel).convert("RGB")
    # galeria: vertical inteira + blur preenchendo 4:5
    W,H = 1080,1350
    bg = src.resize((W,int(W*src.height/src.width))).filter(ImageFilter.GaussianBlur(40))
    bg = bg.crop((0,(bg.height-H)//2,W,(bg.height-H)//2+H))
    fg = src.resize((int(H*src.width/src.height),H))
    bg.paste(fg,((W-fg.width)//2,0))
    out = f"ararangua-limpeza-orla-morro-conventos-{nome}-20261227-limpo.webp"
    timbra(bg).save(BASE/"images"/out,quality=82)
    galeria.append(out); print(out)
# capa 16:9: foto equipe-caminhao, faixa da praia (parte inferior)
src = Image.open(ML/fotos[3][0]).convert("RGB")
capa = src.crop((0,src.height-int(src.width*9/16)-40,src.width,src.height-40)).resize((1200,675))
capa_nome = "ararangua-limpeza-orla-morro-conventos-equipes-20261227-limpo.webp"
timbra(capa).save(BASE/"images"/capa_nome,quality=85)
og_nome = capa_nome.replace("-limpo.webp","-og-limpo.jpg")
capa.crop((0,22,1200,652)).save(BASE/"images"/og_nome,quality=88)
print(capa_nome, og_nome)

# ---- áudio v4 só desfecho
mp3 = BASE/"audios"/audio
if not mp3.exists():
    texto = ("Araranguá: limpeza emergencial da orla do Morro dos Conventos neste domingo. "
      "Atualização das dez e meia: sob a coordenação do chefe de gabinete Sandro Ramos e do secretário de Obras, "
      "Odilon Pietch, a Secretaria de Obras de Araranguá iniciou na manhã deste domingo, vinte e sete de dezembro, "
      "a limpeza da orla do Morro dos Conventos, removendo os efeitos do vendaval que atingiu o município no sábado. "
      "O trabalho emergencial começou por volta das seis horas da manhã, com equipes mobilizadas na faixa de areia, "
      "para restabelecer as condições de segurança e apoiar a recuperação da orla. "
      "O vendaval de sábado provocou seis destelhamentos e três quedas de árvores, segundo a Defesa Civil. "
      "Emergências: Defesa Civil um nove nove, Corpo de Bombeiros um nove três. "
      "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Araranguá. "
      "Narração: repórter do Portal LivreSom.")
    bruto = mp3.with_name(".bruto-"+mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice","avocado_v2:vdc_5723"],
                       input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:200]); assert x.returncode==0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout
    y = subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0, y.stderr[:400]; bruto.unlink()
print("audio",audio,mp3.stat().st_size)

# ---- catálogo
dados = json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"]==slug)
assert "10:30" not in art["label"], "já atualizada"
art.update({
 "subtitulo":"Equipes de Obras começaram a limpeza da orla por volta das 6h deste domingo (27), sob coordenação do chefe de gabinete Sandro Ramos e do secretário Odilon Pietch, segundo a Prefeitura; vendaval de sábado (26) destelhou 6 casas e derrubou 3 árvores, segundo a Defesa Civil",
 "resumo":"A limpeza emergencial da orla do Morro dos Conventos, em Araranguá, começou por volta das 6h deste domingo (27) após o vendaval de sábado, sob coordenação de Sandro Ramos e Odilon Pietch, segundo a Prefeitura",
 "imagem":capa_nome,"img_w":1200,"img_h":675,
 "imagem_credito":"Foto: Prefeitura de Araranguá/divulgação",
 "img_alt":"Equipes da Secretaria de Obras de Araranguá recolhendo resíduos na orla do Morro dos Conventos após o vendaval, com caminhão na faixa de areia",
 "fonte_nome":"Prefeitura de Araranguá, 27/12/2026; Jornal Volta Grande e 4oito, 27/12/2026; Defesa Civil de Araranguá, 26/12/2026; Portal Agora, 26/12/2026 às 19h45",
 "label":"🌬️ Araranguá · 26/12, 20:05 · atualizado 27/12, 10:30",
 "audio":audio})
art["fontes"] = [{"titulo":"Prefeitura de Araranguá: Secretaria de Obras inicia limpeza na orla do Morro dos Conventos após vendaval, 27/12/2026",
                  "slug_curto":"VENTO2026-19"}] + art["fontes"]
novo = [
 "Atualização — 27/12/2026, 10:30: sob a coordenação do chefe de gabinete Sandro Ramos e do secretário de Obras, Odilon Pietch, a Secretaria de Obras de Araranguá iniciou na manhã deste domingo (27) a limpeza da orla do Morro dos Conventos. A ação remove os efeitos do vendaval que atingiu o município no sábado (26), segundo a Prefeitura de Araranguá.",
 "O trabalho tem caráter emergencial e começou por volta das 6h da manhã, com equipes mobilizadas na faixa de areia recolhendo resíduos e objetos arrastados pelo vento. A iniciativa busca restabelecer as condições de segurança e apoiar a recuperação da orla, ainda segundo a Prefeitura.",
 "Serviço — onde: orla do Morro dos Conventos, Araranguá (SC); quando: limpeza iniciada por volta das 6h deste domingo (27), após o vendaval de sábado (26); emergência e risco de queda de árvore ou poste: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Não se aproxime de fio caído ou poste inclinado."]
art["corpo"] = novo + art["corpo"]
art["corpo"][-1] = "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Araranguá, da Defesa Civil de Araranguá, do Portal Agora, do Jornal Volta Grande e do 4oito. Narração: repórter do Portal LivreSom."
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# ---- página: edição direta preservando blocos
p = (BASE/"noticias"/f"{slug}.html").read_text(encoding="utf-8")
p = p.replace("atualizado 27/12, 09:33","atualizado 27/12, 10:30")
p = p.replace('"dateModified": "2026-12-27T09:33:00-03:00"','"dateModified": "2026-12-27T10:30:00-03:00"')
p = re.sub(r'(<meta name="portal:audio" content=")[^"]+"',r'\g<1>/audios/'+audio+'"',p)
p = p.replace("ararangua-vendaval-arvore-casa-defesa-civil-20261226-limpo.webp",capa_nome)
p = p.replace("ararangua-vendaval-arvore-casa-defesa-civil-20261226-og-limpo.jpg",og_nome)
p = p.replace("Foto: Defesa Civil de Araranguá/divulgação","Foto: Prefeitura de Araranguá/divulgação",1)
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:16px 0}'
 '.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
 '.pl-galeria figcaption{font-size:.85rem;opacity:.85;margin-top:6px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
cards = CSS + '<h2 class="pl-servico-titulo">🧹 Limpeza da orla — atualização das 10:30</h2><div class="pl-servico-cards">'
for b,s in [("🕕 Domingo (27), desde 6h","Limpeza emergencial da orla do Morro dos Conventos, segundo a Prefeitura"),
            ("👥 Coordenação","Chefe de gabinete Sandro Ramos e secretário de Obras Odilon Pietch"),
            ("🚜 Equipes na areia","Recolhimento de resíduos e objetos arrastados pelo vendaval de sábado (26)"),
            ("☎️ Emergências","Defesa Civil 199 · Corpo de Bombeiros 193")]:
    cards += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
cards += '</div>'
gal = '<div class="pl-galeria">'
alts = ["Caminhão da Secretaria de Obras na faixa de areia do Morro dos Conventos durante a limpeza após o vendaval",
        "Trabalhador recolhendo resíduos com sacos na orla do Morro dos Conventos, em Araranguá",
        "Equipe de limpeza junto à passarela de acesso à praia do Morro dos Conventos",
        "Equipes da Secretaria de Obras recolhendo resíduos na orla do Morro dos Conventos, com caminhão ao fundo"]
for g,alt in zip(galeria,alts):
    gal += (f'<figure><img src="/images/{g}" alt="{alt}" loading="lazy" width="1080" height="1350">'
            f'<figcaption>{alt}. Foto: Prefeitura de Araranguá/divulgação</figcaption></figure>')
gal += '</div>'
bloco = cards + "".join(f"<p>{t}</p>" for t in novo) + gal
ancora = '<h2 class="pl-servico-titulo">🧹 Limpeza no Morro dos Conventos — domingo (27)</h2>'
assert ancora in p
# insere antes do <style> que precede os cards das 09:33
i = p.index(ancora); j = p.rfind("<style>",0,i)
p = p[:j] + bloco + p[j:]
# Fontes: VENTO2026-19 no topo da lista
p = p.replace('<ul class="pl-fontes-lista">',
  '<ul class="pl-fontes-lista"><li><span class="pl-fonte-titulo">Prefeitura de Araranguá: Secretaria de Obras inicia limpeza na orla do Morro dos Conventos após vendaval, 27/12/2026</span><br>'
  '<a href="https://fonte.livresom.com/VENTO2026-19" target="_blank" rel="nofollow noopener">fonte.livresom.com/VENTO2026-19</a></li>',1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2"):
    assert marca not in p, marca
assert p.count('name="portal:audio"')==1 and audio in p and "VENTO2026-19" in p
assert "Sandro Ramos" in p and "Odilon Pietch" in p and capa_nome in p
(BASE/"noticias"/f"{slug}.html").write_text(p,encoding="utf-8")
print("pagina ok",len(p))

fl = json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
fl.setdefault("links",{}).setdefault("VENTO2026-19",{
  "titulo":"Prefeitura de Araranguá: Secretaria de Obras inicia limpeza na orla do Morro dos Conventos após vendaval, 27/12/2026",
  "url":"https://ararangua.sc.gov.br/","materia":slug,"criado":"2026-12-27"})
(BASE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha = json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
            capture_output=True,text=True).stdout.strip())
ha[slug] = {"seconds":round(dur,3),"src":f"/audios/{audio}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug])
subprocess.run(["python3","tools/gerar-feed.py","--limite","50"],cwd=BASE,check=True)
subprocess.run(["python3","tools/editorial_municipal.py"],cwd=BASE,check=True)
print("feed+editorial ok")
