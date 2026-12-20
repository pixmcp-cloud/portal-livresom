#!/usr/bin/env python3
"""Publica Brasil e Mundo 16:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 16:35 20/12: 7 matérias novas (Lula fixa meta de investimento de 20% a 21% do PIB com Trabuco na Fazenda, Justiça nega maioria das liminares contra retenção de 10% sobre dividendos, El Niño acende alerta para coração e rins nas ondas de calor, Cuba promete inferno na Terra a invasor, Guterres denuncia impunidade contagiosa na ONU, ataque dos EUA no Caribe mata quatro, China ameaça medidas após sanções a empresas de painéis solares ligadas a Cuba)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1635-20261220.py', 'artigos-1635-20261220-dados.py', 'push-brasil-e-mundo-1635-20261220.py', 'brasil-e-mundo/lula-meta-investimento-21-pib-trabuco-fazenda-surpresa-extraordinaria.html', 'images/brasil-mundo-lula-live-estudio-bandeira-brasil-20261220-1635.webp', 'audios/lula-meta-investimento-21-pib-trabuco-fazenda-surpresa-extraordinaria.mp3', 'brasil-e-mundo/dividendos-retencao-10-por-cento-justica-nega-maioria-liminares-lei-15270.html', 'images/brasil-mundo-mesa-contabilidade-calculadora-planilhas-20261220-1635.webp', 'audios/dividendos-retencao-10-por-cento-justica-nega-maioria-liminares-lei-15270.mp3', 'brasil-e-mundo/el-nino-ondas-calor-alerta-coracao-rins-idosos-criancas-verao.html', 'images/brasil-mundo-idosa-agua-sombra-arvore-sol-forte-20261220-1635.webp', 'audios/el-nino-ondas-calor-alerta-coracao-rins-idosos-criancas-verao.mp3', 'brasil-e-mundo/cuba-diaz-canel-promete-inferno-terra-invasor-eua-trump.html', 'images/brasil-mundo-malecon-havana-onda-carros-antigos-20261220-1635.webp', 'audios/cuba-diaz-canel-promete-inferno-terra-invasor-eua-trump.mp3', 'brasil-e-mundo/guterres-ultima-coletiva-onu-impunidade-contagiosa-grandes-potencias.html', 'images/brasil-mundo-sala-coletiva-onu-microfones-bandeiras-20261220-1635.webp', 'audios/guterres-ultima-coletiva-onu-impunidade-contagiosa-grandes-potencias.mp3', 'brasil-e-mundo/eua-ataque-embarcacao-caribe-quatro-mortos-total-257-campanha.html', 'images/brasil-mundo-lancha-mar-caribe-navio-militar-horizonte-20261220-1635.webp', 'audios/eua-ataque-embarcacao-caribe-quatro-mortos-total-257-campanha.mp3', 'brasil-e-mundo/china-ameaca-medidas-sancoes-eua-empresas-paineis-solares-cuba.html', 'images/brasil-mundo-paineis-solares-campo-casas-palmeiras-20261220-1635.webp', 'audios/china-ameaca-medidas-sancoes-eua-empresas-paineis-solares-cuba.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-1635-20261220/base-sha.txt").read_text().strip()


def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data:
        r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try:
            return e.code, read_json_response(e)
        except Exception:
            return e.code, {}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
if atual != BASE_SHA:
    print("MAIN ANDOU desde a sincronização — parar e reconciliar"); sys.exit(2)
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

entries = []
for rel in ARQUIVOS:
    p = BASE / rel
    assert p.exists(), f"faltando {rel}"
    data = p.read_bytes()
    if gitsha(data) == remote.get(rel):
        print("sem mudança:", rel); continue
    status, blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                       {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert status == 201, (rel, status, blob)
    entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob ok:", rel, len(data))
assert entries, "nada para publicar"
status, nova_tree = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                        {"base_tree": tree_atual, "tree": entries})
assert status == 201, nova_tree
status, novo = api("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                   {"message": MSG, "tree": nova_tree["sha"], "parents": [atual]})
assert status == 201, novo
status, _ = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}",
                {"sha": novo["sha"]})
assert status == 200, status
print("main atualizada para", novo["sha"])
