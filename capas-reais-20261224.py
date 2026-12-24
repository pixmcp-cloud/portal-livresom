#!/usr/bin/env python3
"""Auditoria 24/12/2026 17h18 (ordem do Maikon: prioridade absoluta imagem REAL).
Troca as 12 capas ilustrativas/geradas das matérias regionais de hoje por foto
real de fonte oficial/licenciada, mesma URL, arquivo novo -real-v2, OG novo,
legenda com crédito (sem 'imagem ilustrativa')."""
import json, re, html
from pathlib import Path
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
SRC = BASE / "capas-reais-20261224"

# slug: (arquivo fonte, legenda com crédito, alt, viés vertical do corte 0=topo..1=base)
CAPAS = {
 "torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios": (
  "torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios-real.jpg",
  "Praia da Guarita, em Torres, em foto de arquivo de 3 de maio de 2014. Foto: Skyfoto-Marcos Alexandre / Wikimedia Commons, CC BY-SA 3.0",
  "Praia da Guarita, em Torres, com paredões basálticos, mar e pedras em primeiro plano", 0.45),
 "saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos": (
  "saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos-real.jpg",
  "Guarita e muro de penitenciária brasileira, em foto de arquivo da Penitenciária de Piracicaba (SP), de julho de 2016; a imagem não mostra unidade de Santa Catarina. Foto: Alexandre Carvalho/Governo do Estado de São Paulo / Wikimedia Commons, CC BY",
  "Guarita de vigilância, muro e alambrados de penitenciária brasileira sob céu azul", 0.4),
 "balneario-arroio-silva-loteamento-morro-conventos-zona-nobre-praia-meta-deferido": (
  "balneario-arroio-silva-loteamento-morro-conventos-zona-nobre-praia-meta-deferido-real.jpg",
  "Plataforma de Pesca Entremares, na Praia da Meta, em Balneário Arroio do Silva, em foto de arquivo de 3 de março de 2024; a imagem não mostra a área do loteamento. Foto: Stanglavine / Wikimedia Commons, CC BY-SA 4.0",
  "Deck da Plataforma de Pesca Entremares avançando sobre a areia da Praia da Meta, em Balneário Arroio do Silva", 0.45),
 "santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas": (
  "santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas-real.jpg",
  "Presidenta do SJSC, Janine Koneski de Abreu, e o vice Celso Vicenzi na posse da diretoria do sindicato, em setembro de 2026. Foto: Sergio Vignes / Divulgação SJSC",
  "Presidenta e vice do Sindicato dos Jornalistas de Santa Catarina assinando documentos em mesa", 0.25),
 "ceia-natal-sombrio-gaivota-anvisa-nao-lavar-peru-sobra-duas-horas": (
  "ceia-natal-sombrio-gaivota-anvisa-nao-lavar-peru-sobra-duas-horas-real.jpg",
  "Peru assado de Natal. Foto: M. Rehemtulla / Wikimedia Commons, CC BY 2.0",
  "Peru de Natal assado e dourado sobre tábua de madeira, soltando vapor", 0.45),
 "pedagio-br-101-sul-sc-fila-cancela-abre-sem-cobranca-procon": (
  "pedagio-br-101-sul-sc-fila-cancela-abre-sem-cobranca-procon-real.jpg",
  "Fila de veículos em praça de pedágio da BR-101 Sul, com viatura do Procon/SC. Foto: Divulgação/Arquivo/SecomGOVSC",
  "Fila de carros nas cabines de pedágio da BR-101 Sul, com viatura do Procon/SC em primeiro plano", 0.45),
 "fogos-estampido-proibidos-sombrio-gaivota-sc-natal-reveillon-lei-19764": (
  "fogos-estampido-proibidos-sombrio-gaivota-sc-natal-reveillon-lei-19764-real.jpg",
  "Queima de fogos visuais no Réveillon de Torres (RS), em foto de arquivo. Foto: Divulgação/Prefeitura de Torres",
  "Fogos de artifício coloridos sobre a praia e a orla iluminada de Torres à noite", 0.4),
 "meleiro-apae-servicos-mantidos-2027-aditivo": (
  "meleiro-apae-servicos-mantidos-2027-aditivo-real.jpg",
  "Faixa dos serviços da APAE de Meleiro em desfile cívico. Foto: Divulgação/Prefeitura de Meleiro",
  "Mulheres segurando faixa dos serviços oferecidos pela APAE de Meleiro em desfile de rua", 0.35),
 "ermo-lei-637-cisamrec-saude-digital-telemedicina": (
  "ermo-lei-637-cisamrec-saude-digital-telemedicina-real.jpeg",
  "Teleatendimento médico do CIS-AMREC em demonstração oficial. Foto: Altair Magagnin Jr/Parla Conteúdo — Divulgação/CIS-AMREC",
  "Reunião oficial com telão mostrando videochamada de teleatendimento médico do CIS-AMREC", 0.3),
 "sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds": (
  "sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds-real.jpg",
  "Sala de cinema, em foto de arquivo. Foto: Ecdoerin / Wikimedia Commons, CC0",
  "Fileiras de poltronas azuis e roxas vazias em sala de cinema", 0.45),
 "morro-grande-concurso-decoracao-natalina-resultado-premios-3-1-mil": (
  "morro-grande-concurso-decoracao-natalina-resultado-premios-3-1-mil-real.jpg",
  "Casa decorada do Concurso de Decoração Natalina de Morro Grande. Foto: Divulgação/Prefeitura de Morro Grande",
  "Casa de Morro Grande decorada com arcos de luz, renas iluminadas e Papai Noel inflável à noite", 0.45),
 "ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro": (
  "ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro-real.jpg",
  "Atendimento por telemedicina. Foto: Divulgação/Prefeitura de Araranguá",
  "Profissional de saúde com fone em videochamada de telemedicina com paciente no notebook", 0.4),
}

def crop_ratio(im, ratio, bias):
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio); x = (w - nw) // 2
        return im.crop((x, 0, x + nw, h))
    nh = int(w / ratio); y = int((h - nh) * bias)
    return im.crop((0, y, w, y + nh))

def save_webp(im, path, max_kb=120):
    for q in (82, 76, 70, 64, 58, 52):
        im.save(path, "WEBP", quality=q, method=6)
        if path.stat().st_size <= max_kb * 1024:
            return q
    return q

dados = json.loads((BASE / "noticias.json").read_text())
items = dados if isinstance(dados, list) else dados.get("noticias", [])
por_slug = {i.get("slug"): i for i in items}
alterados = []
legendas_velhas = {}
for slug, (fonte, legenda, alt, bias) in CAPAS.items():
    it = por_slug[slug]
    assert it.get("data") == "2026-12-24", slug
    velha = it["imagem"]                      # ex.: <slug>-20261224.webp
    legendas_velhas[it.get("imagem_credito", "")] = legenda
    base_velha = velha.rsplit(".", 1)[0]
    nova = f"{slug}-20261224-real-v2.webp"
    og_nova = f"{slug}-20261224-real-v2-og.jpg"
    im = ImageOps.exif_transpose(Image.open(SRC / fonte)).convert("RGB")
    capa = crop_ratio(im, 16 / 9, bias)
    if capa.width > 1200:
        capa = capa.resize((1200, round(1200 * capa.height / capa.width)), Image.LANCZOS)
    q = save_webp(capa, BASE / "images" / nova)
    og = crop_ratio(im, 1200 / 630, bias).resize((1200, 630), Image.LANCZOS)
    og.save(BASE / "images" / og_nova, "JPEG", quality=84, optimize=True)
    # HTML da matéria (mesma URL)
    hp = BASE / "noticias" / f"{slug}.html"
    t = hp.read_text()
    assert base_velha in t, slug
    t = t.replace(f"{base_velha}-og.jpg", og_nova).replace(velha, nova)
    # legenda (figcaption) e alt da capa
    t, n = re.subn(r"(<figcaption[^>]*>).*?(</figcaption>)",
                   lambda m: m.group(1) + html.escape(legenda) + m.group(2), t, count=1, flags=re.S)
    assert n == 1, slug
    t = re.sub(r'(<img[^>]*src="\.\./images/' + re.escape(nova) + r'"[^>]*alt=")[^"]*(")',
               lambda m: m.group(1) + html.escape(alt, quote=True) + m.group(2), t, count=1)
    # travas mecânicas
    for marcador in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                     "&lt;style", "&lt;div", "&lt;h2"):
        assert marcador not in t, (slug, marcador)
    hp.write_text(t)
    it["imagem"] = nova
    it["img_w"], it["img_h"] = capa.size
    it["imagem_credito"] = legenda
    it["imagem_tipo"] = "foto"
    it["img_alt"] = alt
    alterados += [f"noticias/{slug}.html", f"images/{nova}", f"images/{og_nova}"]
    print(slug, capa.size, f"webp q{q}", (BASE / "images" / nova).stat().st_size // 1024, "KB")

# segunda passada: cards de relacionadas em outras páginas citam imagem/legenda antigas
velhas = {}
for slug, (fonte, legenda, alt, bias) in CAPAS.items():
    velhas[f"{slug}-20261224.webp"] = f"{slug}-20261224-real-v2.webp"
for hp in (BASE / "noticias").glob("*.html"):
    t = hp.read_text(); orig = t
    for velha, nova in velhas.items():
        t = t.replace(velha, nova)
    for cap_velha, cap_nova in legendas_velhas.items():
        if cap_velha:
            t = t.replace(html.escape(cap_velha), html.escape(cap_nova)).replace(cap_velha, cap_nova)
    if t != orig:
        hp.write_text(t)
        rel = f"noticias/{hp.name}"
        if rel not in alterados:
            alterados.append(rel)
        print("relacionada atualizada:", rel)

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n")
Path("/tmp/capas-reais-alterados.json").write_text(json.dumps(alterados))
print("OK", len(CAPAS), "capas reais")
