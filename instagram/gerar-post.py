#!/usr/bin/env python3
"""Gera o carrossel (feed) + story do Instagram @portal.livresom.

Fonte: noticias.json do Portal LivreSom (sincronizado com o GitHub).
- Carrossel 4:5 (1080x1350): até 5 matérias mais recentes ainda não postadas.
  Cada slide é um resumo/teaser: foto da matéria + manchete + cidade/categoria
  + chamada para a matéria completa no site.
- Story 9:16 (1080x1920): a matéria principal (primeira do carrossel).
- Tudo desenhado por código (PIL), sem imagem gerada por IA, para não
  carregar etiqueta "Feito com IA".
- Log em instagram/log.json evita repetir a mesma matéria em rodadas seguidas.
- TRAVA DE CAPA INÉDITA (ordem do Maikon, reforço 13/12/2026): capa/slide
  nunca repete foto — nem com crop, texto ou nome de arquivo diferente.
  A imagem PRÓPRIA da matéria no site (foto real ou foto-realista
  "ilustrativa") sempre vence; foto temática/genérica de cidade
  (monumento da Gaivota, réveillon) é só último recurso, quando a matéria
  não tem imagem própria utilizável, e só se NUNCA foi usada antes.
  Registro de uso em instagram/fotos-usadas.json (sha256 + hash perceptual
  dHash, que reconhece a mesma foto em outro formato/crop leve).
  Matéria cuja única imagem é repetida ou desenho/vetor/cartoon é PULADA
  com alerta alto (stderr + instagram/alertas-capa.log + campo "alertas"
  do JSON) e trocada pela próxima — nunca gera capa repetida em silêncio.

Uso: python3 gerar-post.py [--n 5] [--dry-run] [--out-dir PASTA]
     [--slugs slug1,slug2]  (força matérias específicas; teste/republicação)
Saída: imprime os caminhos gerados + o JSON das matérias escolhidas.
--dry-run: gera os slides (em --out-dir ou pasta temporária) sem marcar
log.json nem fotos-usadas.json.
"""
import argparse, functools, hashlib, json, sys, tempfile, textwrap
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "instagram"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "log.json"
FOTOS_USADAS = OUT / "fotos-usadas.json"
ALERTAS = OUT / "alertas-capa.log"
NOTICIAS = BASE / "noticias.json"
# Distância máxima de dHash (de 64 bits) para considerar "a mesma foto":
# pega reencode jpg<->webp, crop leve e texto por cima; foto diferente do
# mesmo local (ex.: portal de entrada de dia x monumento à noite) fica >20.
DHASH_MAX = 8
TIPOS_DESENHO = {"desenho", "vetor", "cartoon", "ilustracao-desenho"}
SITE = "https://portal.livresom.com"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Cores do Portal LivreSom (cabeçalho preto, vermelho institucional)
PRETO = (10, 10, 12)
VERMELHO = (214, 40, 40)
BRANCO = (255, 255, 255)
CINZA = (190, 190, 195)
VERDE = (37, 211, 102)  # WhatsApp / chamada


def font(path, size):
    return ImageFont.truetype(path, size)


def carregar_noticias():
    dados = json.loads(NOTICIAS.read_text(encoding="utf-8"))
    return dados if isinstance(dados, list) else dados.get("noticias", [])


# Fotos temáticas/genéricas (biblioteca instagram/fotos-reais/). ATENÇÃO —
# causa raiz da capa repetida de 13/12/2026: antes, TODA matéria de
# Balneário Gaivota com imagem "ilustrativa" era trocada automaticamente
# pela mesma monumento-gaivota.jpg (3 capas + 8 slides internos), mesmo
# com imagem própria do assunto no site. Agora foto temática é só ÚLTIMO
# recurso (matéria sem imagem própria utilizável) e só se inédita no
# registro fotos-usadas.json. As duas abaixo já foram usadas várias vezes
# (auditoria da grade 13/12/2026), então estão semeadas como usadas e
# ficam bloqueadas até entrarem fotos temáticas novas e inéditas.
FOTOS_REAIS = {
    # Réveillon (qualquer cidade): foto real de praia com fogos (réveillon 2015/2016)
    "reveillon": (OUT / "fotos-reais" / "reveillon-praia-fogos.jpg",
                  "Foto real: Clube Candeias"),
    # Balneário Gaivota: portal/monumento da gaivota na beira-mar
    "gaivota": (OUT / "fotos-reais" / "monumento-gaivota.jpg",
                "Foto real: Gaivota Loteamentos"),
}


def foto_tematica_para(rec):
    """Foto genérica que combina com a cidade/tema, ou None.
    Só pode ser usada como último recurso e se inédita (ver resolver_imagem)."""
    titulo = (rec.get("titulo", "") or "").lower()
    cidade = (rec.get("cidade", "") or "").lower()
    if "veillon" in titulo or "virada" in titulo:
        return FOTOS_REAIS["reveillon"]
    if "gaivota" in cidade:
        return FOTOS_REAIS["gaivota"]
    return None


def imagem_propria(rec):
    nome = rec.get("imagem") or ""
    if not nome:
        return None
    cands = [BASE / "images" / nome, BASE / nome]
    return next((c for c in cands if c.is_file()), None)


def eh_desenho(rec):
    """Desenho/vetor/cartoon proibido (ordem 13/12/2026). Detectável pelo
    imagem_tipo ou por crédito/alt explícitos. "ilustrativa" NÃO é desenho:
    no padrão atual do site é foto-realista do assunto e deve ser usada."""
    if (rec.get("imagem_tipo") or "").lower() in TIPOS_DESENHO:
        return True
    texto = f"{rec.get('imagem_credito','')} {rec.get('img_alt','')}".lower()
    return any(p in texto for p in ("desenho", "vetor", "cartoon"))


@functools.lru_cache(maxsize=None)
def hashes(caminho):
    """(sha256, dhash_hex) do arquivo; dhash reconhece a mesma foto mesmo
    reencodada (jpg<->webp), com crop leve ou texto por cima."""
    caminho = str(caminho)
    sha = hashlib.sha256(Path(caminho).read_bytes()).hexdigest()
    try:
        im = Image.open(caminho)
        im.draft("L", (72, 64))  # decodifica reduzido quando o formato permite
        im = im.convert("L").resize((9, 8))
        px = list(im.getdata())
        bits = 0
        for r in range(8):
            for c in range(8):
                bits = (bits << 1) | (1 if px[r * 9 + c] > px[r * 9 + c + 1] else 0)
        dh = format(bits, "016x")
    except Exception:
        dh = None
    return sha, dh


def _dist_dhash(a, b):
    if not a or not b:
        return 99
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def ja_usada(caminho, usadas):
    """Devolve o registro anterior se esta foto já foi capa/slide, senão None."""
    sha, dh = hashes(caminho)
    for u in usadas:
        if u.get("sha256") == sha or _dist_dhash(u.get("dhash"), dh) <= DHASH_MAX:
            return u
    return None


def ler_fotos_usadas():
    if FOTOS_USADAS.exists():
        try:
            dados = json.loads(FOTOS_USADAS.read_text(encoding="utf-8"))
            return dados.get("usadas", []) if isinstance(dados, dict) else dados
        except Exception as e:
            print(f"ALERTA CAPA: fotos-usadas.json ilegível ({e}); "
                  "tratando como vazio — conferir antes de publicar!",
                  file=sys.stderr)
    return []


def salvar_fotos_usadas(usadas):
    FOTOS_USADAS.write_text(json.dumps(
        {"versao": 1, "usadas": usadas}, ensure_ascii=False, indent=2),
        encoding="utf-8")


def _imagem_historica(rec):
    """Imagem que a lógica ANTIGA teria usado para um slug já no log.json.
    Serve para semear o registro sem marcar como usada a imagem própria
    que na época foi trocada pela temática (ex.: enfermeiras/pavimentação
    de Gaivota: usada foi o monumento, a própria segue inédita)."""
    propria = imagem_propria(rec)
    if (rec.get("imagem_tipo") in ("original", "foto")) and propria:
        return propria
    tematica = foto_tematica_para(rec)
    if tematica and tematica[0].exists():
        return tematica[0]
    return propria


def usadas_historicas(artigos, log):
    """Registro derivado: fotos-usadas.json + imagem efetivamente usada em
    cada slug já gerado (log.json), pela lógica antiga. As temáticas
    entram mesmo sem slug correspondente: já repetiram na grade
    (auditoria 13/12/2026) e nunca mais podem ser padrão."""
    usadas = list(ler_fotos_usadas())
    vistos = {u.get("sha256") for u in usadas}
    # Slug/arquivo já no registro persistente não precisa re-hashear o
    # histórico inteiro a cada rodada (o registro semeado é a fonte).
    slugs_registrados = {u.get("slug") for u in usadas if u.get("slug")}
    arquivos_registrados = {u.get("arquivo") for u in usadas}
    por_slug = {a.get("slug"): a for a in artigos}

    def acrescentar(caminho, slug, origem, nota):
        if not caminho or not Path(caminho).is_file():
            return
        sha, dh = hashes(caminho)
        if sha in vistos:
            return
        vistos.add(sha)
        usadas.append({"arquivo": str(caminho), "sha256": sha, "dhash": dh,
                       "slug": slug, "origem": origem, "nota": nota})

    for slug in log:
        rec = por_slug.get(slug)
        if rec and slug not in slugs_registrados:
            acrescentar(_imagem_historica(rec), slug, "historico-log",
                        "slug já gerado antes do registro fotos-usadas.json")
    for tema, (caminho, _credito) in FOTOS_REAIS.items():
        if str(caminho) in arquivos_registrados:
            continue
        acrescentar(caminho, None, "tematica-historica",
                    f"foto temática '{tema}' já usada/repetida na grade "
                    "(auditoria 13/12/2026) — bloqueada para reuso")
    return usadas


def resolver_imagem(rec, usadas, alertas):
    """Escolhe a imagem do slide/story respeitando a trava de capa inédita.
    Prioridade: 1) imagem própria do site (foto real ou foto-realista do
    assunto, qualquer imagem_tipo que não seja desenho); 2) foto temática
    genérica, só como último recurso e só se inédita.
    Devolve dict {caminho, credito, origem} ou None (matéria deve ser
    pulada/trocada) — e registra o motivo em `alertas` + stderr."""
    slug = rec.get("slug")
    propria = imagem_propria(rec)
    if propria and not eh_desenho(rec):
        anterior = ja_usada(propria, usadas)
        if not anterior:
            return {"caminho": propria, "credito": None, "origem": "propria"}
        motivo = (f"imagem própria {propria.name} já foi capa/slide "
                  f"(slug anterior: {anterior.get('slug') or anterior.get('arquivo')})")
    elif propria and eh_desenho(rec):
        motivo = f"imagem própria {propria.name} é desenho/vetor/cartoon (proibido)"
    else:
        motivo = "matéria sem imagem própria no site"
    # Último recurso: temática genérica, só se nunca usada.
    tematica = foto_tematica_para(rec)
    if tematica and tematica[0].exists() and not ja_usada(tematica[0], usadas):
        alerta = (f"ALERTA CAPA [{slug}]: {motivo}; usando foto temática "
                  f"inédita {tematica[0].name} como último recurso.")
        alertas.append(alerta)
        print(alerta, file=sys.stderr)
        return {"caminho": tematica[0], "credito": tematica[1],
                "origem": "tematica"}
    alerta = (f"ALERTA CAPA [{slug}]: PULADA — {motivo} e foto temática "
              + (f"{tematica[0].name} já usada (repetir é proibido)"
                 if tematica else "inexistente para o tema")
              + ". Gerar foto-realista inédita do assunto ou trocar a pauta.")
    alertas.append(alerta)
    print(alerta, file=sys.stderr)
    return None


def ordenar_recentes(artigos):
    def chave(a):
        return (a.get("data", ""), a.get("ordem", 0))
    return sorted(artigos, key=chave, reverse=True)


def ler_log():
    if LOG.exists():
        try:
            return json.loads(LOG.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def salvar_log(log):
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")


def escolher(artigos, n, log, usadas, alertas, slugs=None):
    """Mais recentes ainda não postadas, pulando/trocando matéria sem
    imagem inédita utilizável (trava de capa). Nunca completa com matéria
    já postada nem repete foto dentro do mesmo carrossel: se faltar
    matéria válida, gera menos slides e alerta — não repete em silêncio.
    Devolve lista de (rec, imagem_resolvida)."""
    if slugs:
        por_slug = {a.get("slug"): a for a in artigos}
        candidatas = []
        for slug in slugs:
            if slug in por_slug:
                candidatas.append(por_slug[slug])
            else:
                alerta = f"ALERTA CAPA [{slug}]: slug não encontrado em noticias.json — pulado."
                alertas.append(alerta)
                print(alerta, file=sys.stderr)
    else:
        candidatas = [a for a in ordenar_recentes(artigos)
                      if a.get("slug") not in log]
    escolhidas, reservadas = [], list(usadas)
    for rec in candidatas:
        if len(escolhidas) >= n:
            break
        imagem = resolver_imagem(rec, reservadas, alertas)
        if imagem is None:
            continue  # pulada com alerta; tenta a próxima matéria
        sha, dh = hashes(imagem["caminho"])
        reservadas.append({"arquivo": str(imagem["caminho"]), "sha256": sha,
                           "dhash": dh, "slug": rec.get("slug"),
                           "origem": imagem["origem"]})
        escolhidas.append((rec, imagem))
    if 0 < len(escolhidas) < n:
        alerta = (f"ALERTA CAPA: só {len(escolhidas)} de {n} matérias com "
                  "imagem inédita utilizável; gerando carrossel menor em "
                  "vez de repetir capa/matéria.")
        alertas.append(alerta)
        print(alerta, file=sys.stderr)
    return escolhidas


def encaixar(img, w, h):
    """Encaixa a imagem INTEIRA em w x h, sem cortar nada (ordem Maikon
    13/12/2026: story cortava imagem e texto nas laterais).
    Fundo = a própria imagem ampliada e desfocada; frente = imagem
    completa (contain), centralizada."""
    fundo = img.copy()
    escala = max(w / fundo.width, h / fundo.height)
    fundo = fundo.resize((int(fundo.width * escala) + 1,
                          int(fundo.height * escala) + 1), Image.LANCZOS)
    x = (fundo.width - w) // 2
    y = (fundo.height - h) // 2
    fundo = fundo.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(40))
    frente = img.copy()
    frente.thumbnail((w, h), Image.LANCZOS)
    fundo.paste(frente, ((w - frente.width) // 2, (h - frente.height) // 2))
    return fundo


def fundo_desfocado(img, w, h):
    """Só o fundo borrado (sem a foto nítida), pra preencher sobras."""
    escala = max(w / img.width, h / img.height)
    fundo = img.resize((int(img.width * escala) + 1,
                        int(img.height * escala) + 1), Image.LANCZOS)
    x = (fundo.width - w) // 2
    y = (fundo.height - h) // 2
    return fundo.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(40))


def quebrar(texto, fonte, largura_px, draw):
    """Quebra o texto em linhas que caibam em largura_px."""
    palavras = []
    for palavra in texto.split():
        while draw.textlength(palavra, font=fonte) > largura_px and len(palavra) > 4:
            corte = len(palavra) - 1
            while corte > 4 and draw.textlength(palavra[:corte], font=fonte) > largura_px:
                corte -= 1
            palavras.append(palavra[:corte])
            palavra = palavra[corte:]
        palavras.append(palavra)
    linhas, atual = [], ""
    for p in palavras:
        teste = (atual + " " + p).strip()
        if draw.textlength(teste, font=fonte) <= largura_px:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def texto_ajustado(draw, texto, caminho_fonte, tamanho, largura, max_linhas,
                   tamanho_min=30, altura_max=None):
    """Reduz a fonte até o texto caber em max_linhas sem cortar palavra.
    Devolve (fonte, linhas). Só trunca com … no tamanho mínimo."""
    tamanho_atual = tamanho
    while tamanho_atual > tamanho_min:
        fonte = font(caminho_fonte, tamanho_atual)
        linhas = quebrar(texto, fonte, largura, draw)
        if len(linhas) <= max_linhas and (altura_max is None or len(linhas) * tamanho_atual * 1.2 <= altura_max):
            return fonte, linhas, tamanho_atual
        tamanho_atual -= 4
    fonte = font(caminho_fonte, tamanho_min)
    linhas = quebrar(texto, fonte, largura, draw)
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]
        while linhas[-1] and draw.textlength(linhas[-1] + "…", font=fonte) > largura:
            linhas[-1] = linhas[-1].rsplit(" ", 1)[0]
        linhas[-1] += "…"
    return fonte, linhas, tamanho_min


def rotulo_ajustado(draw, rec, largura, tamanho=34):
    texto = f"{rec.get('categoria', '').upper()}  •  {rec.get('cidade', '')}"
    fonte, linhas, _ = texto_ajustado(draw, texto, FONT_BOLD, tamanho,
                                      largura, 1, tamanho_min=24)
    return fonte, linhas[0] if linhas else texto



def slide_carrossel(rec, idx, total, imagem):
    """Slide 1080x1350: foto INTEIRA (sem corte) + faixa escura.
    Margem segura lateral de 72px; manchete encolhe até caber."""
    W, H = 1080, 1350
    MARGEM = 72
    img = Image.new("RGB", (W, H), PRETO)
    draw = ImageDraw.Draw(img)

    caminho = imagem["caminho"]
    if caminho:
        try:
            foto = Image.open(caminho).convert("RGB")
            img.paste(encaixar(foto, W, 810), (0, 0))
        except Exception as e:
            print(f"aviso: não consegui abrir {caminho}: {e}", file=sys.stderr)
    draw.rectangle([0, 810, W, H], fill=PRETO)
    draw.rectangle([0, 810, W, 818], fill=VERMELHO)

    x = MARGEM
    largura = W - 2 * MARGEM
    y = 845
    f_rot, rotulo = rotulo_ajustado(draw, rec, largura - 110, 34)
    draw.text((x, y), rotulo, font=f_rot, fill=VERMELHO)
    f_cont = font(FONT_REG, 30)
    contador = f"{idx + 1}/{total}"
    draw.text((W - MARGEM - draw.textlength(contador, font=f_cont), y),
              contador, font=f_cont, fill=CINZA)
    y += 58
    f_tit, linhas, tam = texto_ajustado(draw, rec.get("titulo", ""),
                                        FONT_BOLD, 60, largura, 4,
                                        altura_max=300)
    for lin in linhas:
        draw.text((x, y), lin, font=f_tit, fill=BRANCO)
        y += int(tam * 1.2)
    y = H - 140
    f_ch = font(FONT_BOLD, 36)
    draw.text((x, y), "Matéria completa no site →", font=f_ch, fill=VERDE)
    y += 52
    draw.text((x, y), "portal.livresom.com", font=font(FONT_REG, 32), fill=CINZA)
    return img


def story_principal(rec, imagem):
    """Story 1080x1920: foto INTEIRA sem corte e texto na área segura.
    Safe area (ordem Maikon 13/12/2026): nada importante nos 280px do
    topo (nome do perfil/UI do Instagram) nem nos 300px de baixo
    (campo de resposta); margem lateral de 90px; fonte encolhe até
    caber — manchete nunca cortada nas laterais nem truncada."""
    W, H = 1080, 1920
    MARGEM = 90
    TOPO_SEGURO = 280
    FUNDO_SEGURO = H - 300
    img = Image.new("RGB", (W, H), PRETO)
    draw = ImageDraw.Draw(img)

    # Foto inteira dentro da caixa segura, fundo desfocado nas sobras
    foto_y0, foto_y1 = TOPO_SEGURO, 900
    caminho = imagem["caminho"]
    if caminho:
        try:
            foto = Image.open(caminho).convert("RGB")
            # fundo desfocado preenche o topo (zona da UI), foto inteira
            # só dentro da caixa segura, sem corte
            img.paste(fundo_desfocado(foto, W, foto_y1), (0, 0))
            caixa = encaixar(foto, W, foto_y1 - foto_y0)
            img.paste(caixa, (0, foto_y0))
        except Exception as e:
            print(f"aviso: não consegui abrir {caminho}: {e}", file=sys.stderr)
    draw.rectangle([0, foto_y1, W, H], fill=PRETO)
    draw.rectangle([0, foto_y1, W, foto_y1 + 8], fill=VERMELHO)

    x = MARGEM
    largura = W - 2 * MARGEM
    y = foto_y1 + 40
    f_rot, rotulo = rotulo_ajustado(draw, rec, largura, 36)
    draw.text((x, y), rotulo, font=f_rot, fill=VERMELHO)
    y += 64
    f_tit, linhas, tam = texto_ajustado(draw, rec.get("titulo", ""),
                                        FONT_BOLD, 64, largura, 5,
                                        altura_max=400)
    for lin in linhas:
        draw.text((x, y), lin, font=f_tit, fill=BRANCO)
        y += int(tam * 1.2)
    resumo = (rec.get("resumo") or "").strip()
    if resumo and y < FUNDO_SEGURO - 260:
        y += 16
        f_res, linhas_r, tam_r = texto_ajustado(draw, resumo, FONT_REG, 38,
                                                largura, 3, tamanho_min=30)
        for lin in linhas_r:
            if y + int(tam_r * 1.3) > FUNDO_SEGURO - 190:
                break
            draw.text((x, y), lin, font=f_res, fill=CINZA)
            y += int(tam_r * 1.3)
    y = FUNDO_SEGURO - 180
    draw.text((x, y), "Leia a matéria completa →",
              font=font(FONT_BOLD, 42), fill=VERDE)
    y += 60
    draw.text((x, y), "portal.livresom.com",
              font=font(FONT_BOLD, 42), fill=BRANCO)
    y += 60
    draw.text((x, y), "Link na bio do @portallivresom",
              font=font(FONT_REG, 32), fill=CINZA)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5, help="nº de matérias no carrossel")
    ap.add_argument("--dry-run", action="store_true",
                    help="gera sem marcar log.json/fotos-usadas.json")
    ap.add_argument("--out-dir", default=None,
                    help="pasta de saída dos slides/story (padrão: instagram/)")
    ap.add_argument("--slugs", default=None,
                    help="slugs separados por vírgula, na ordem (teste/republicação)")
    args = ap.parse_args()

    artigos = carregar_noticias()
    log = ler_log()
    usadas = usadas_historicas(artigos, log)
    alertas = []
    slugs = [s.strip() for s in args.slugs.split(",") if s.strip()] \
        if args.slugs else None
    escolhidas = escolher(artigos, args.n, log, usadas, alertas, slugs=slugs)
    if not escolhidas:
        alerta = ("ALERTA CAPA: nenhuma matéria com imagem inédita "
                  "utilizável — nada gerado, nada marcado no log. "
                  "Gerar foto-realista inédita ou aguardar matéria nova.")
        alertas.append(alerta)
        print(alerta, file=sys.stderr)
        if not args.dry_run:
            with ALERTAS.open("a", encoding="utf-8") as f:
                for a in alertas:
                    f.write(f"{datetime.now().isoformat(timespec='seconds')} {a}\n")
        print(json.dumps({"slides": [], "story": None, "materias": [],
                          "alertas": alertas}, ensure_ascii=False, indent=2))
        sys.exit(2)

    out = Path(args.out_dir) if args.out_dir else (
        Path(tempfile.mkdtemp(prefix="portal-livresom-dry-run-"))
        if args.dry_run else OUT)
    out.mkdir(parents=True, exist_ok=True)

    carimbo = datetime.now().strftime("%Y%m%d-%H%M")
    slides = []
    for i, (rec, imagem) in enumerate(escolhidas):
        slide = slide_carrossel(rec, i, len(escolhidas), imagem)
        caminho = out / f"carrossel-{carimbo}-{i + 1}.jpg"
        slide.save(caminho, "JPEG", quality=92)
        slides.append(str(caminho))

    # Story usa a mesma foto da capa (mesmo post, não é repetição entre posts)
    story = story_principal(escolhidas[0][0], escolhidas[0][1])
    caminho_story = out / f"story-{carimbo}.jpg"
    story.save(caminho_story, "JPEG", quality=92)

    agora = datetime.now().isoformat(timespec="seconds")
    if not args.dry_run:
        for rec, imagem in escolhidas:
            log[rec.get("slug")] = agora
            sha, dh = hashes(imagem["caminho"])
            usadas.append({"arquivo": str(imagem["caminho"]), "sha256": sha,
                           "dhash": dh, "slug": rec.get("slug"),
                           "origem": imagem["origem"], "usado_em": agora})
        salvar_log(log)
        salvar_fotos_usadas(usadas)
        if alertas:
            with ALERTAS.open("a", encoding="utf-8") as f:
                for a in alertas:
                    f.write(f"{agora} {a}\n")

    saida = {
        "carimbo": carimbo,
        "dry_run": args.dry_run,
        "slides": slides,
        "story": str(caminho_story),
        "alertas": alertas,
        "materias": [
            {
                "slug": r.get("slug"),
                "titulo": r.get("titulo"),
                "cidade": r.get("cidade"),
                "categoria": r.get("categoria"),
                "url": f"{SITE}/noticias/{r.get('slug')}.html"
                if not r.get("pagina_raiz")
                else f"{SITE}/{r.get('slug')}.html",
                "resumo": r.get("resumo", ""),
                "foto_credito": imagem["credito"],
                "imagem_usada": str(imagem["caminho"]),
                "imagem_origem": imagem["origem"],
            }
            for r, imagem in escolhidas
        ],
    }
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
