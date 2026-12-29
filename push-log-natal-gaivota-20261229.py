import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x: return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200, (f, st)
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-29 10:35 (Brasília) — Natal Sombrio/Gaivota: atas dos enfeites publicadas, ainda sem empenho (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Retorno da pendência da matéria noticias/natal-sombrio-gaivota-contratos-decoracao-shows-brusque-capivara.html (mesma URL preservada). Apuração em fontes oficiais em 29/12/2026: DOM/SC publicou em 23/12/2026 (Edição 5088) os extratos das Atas de Registro de Preços 37/2026 (Firenze Artes, R$ 448.103,50, ato 9174188), 38/2026 (BMH Materiais, R$ 1.152,00, ato 9174250) e 39/2026 (Daniel Kim, R$ 5.424,40, ato 9174279), assinadas em 15/12/2026, vigência 12 meses — soma igual ao homologado do Pregão 17/2026 (R$ 454.679,90). Transparência da Gaivota (despesas atualizadas em 28/12 às 22h43; atas em 29/12 às 00h30): nenhum empenho, liquidação ou pagamento do pregão/fornecedores; ata da Firenze com Empenhos 0 e Despesas 0 (lista exibe Valor Final R$ 0,00, divergindo do extrato do DOM/SC — vale o ato publicado). PNCP sem ata/contrato registrado.
- Natal Dunas Encantadas: empenhos 4757/2026 (som/iluminação, R$ 20.793,58) e 4758/2026 (brinquedos, R$ 3.370,00) seguem liquidado/pago R$ 0,00; 4759/2026 (banda, R$ 2.000,00) sem valor de liquidação/pagamento exibido; achados novos na mesma consulta: 4769/2026 tendas/estrutura R$ 13.378,00 liquidado e pago R$ 0,00 e 4778/2026 adesivo R$ 336,00 sem valor de pagamento exibido — todos incluídos na atualização da matéria, sem afirmar gasto pago.
- Sombrio: site/transparência fora do ar (503) em todas as tentativas na manhã de 29/12 — saldo de R$ 7.619,50 do Pregão 104/2026 e liquidação dos empenhos Helinho Machado/alaminuta/tendas NÃO conferidos nesta rodada; matéria mantém o último valor publicado (22/12) e diz que a página estava fora do ar. DOM/SC 23–29/12 nas duas cidades: nenhum contrato novo de show/estrutura de Natal (Gaivota só aditivo de educação; Sombrio nenhum contrato).
- Publicação: commit bb2f67b1f5ee sobre a main sincronizada 7aac8ee1e23c (sem force push, sem restaurar local velho): bloco de atualização datado 29/12 hr10:35, cards premium atualizados, dateModified, sitemap lastmod 2026-12-29, noticias.json (corpo/fonte/áudio), home-audio.json e áudio novo -v3 só do fato novo (sino 3s + narração 1.15x, voz avocado_v2:vdc_5723_pt_br_2324b424, 76,0s, volumedetect mean -22,2 dB/max -2,5 dB). Validações saída zero: tools/portal_identity.py --check PASS (1.907 páginas), tools/editorial_municipal.py --check PASS (0 regressões) e tools/verify_portal.py PASS. Conferência ao vivo com cache furado e user-agent mobile: página 200 text/html MD5 igual ao local com atualização presente e MP3 200 audio/mpeg MD5 igual.
- Pendência segue aberta: empenho/pagamento dos enfeites da Gaivota, liquidação/pagamento do Natal Dunas e conferência de Sombrio quando a transparência voltar. Novo retorno agendado em 7 dias (05/01/2027), repetindo as regras, até aparecer o dado oficial ou 15/01/2027.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-natal-gaivota-20261229.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "10:35 29/12/2026: log Natal Sombrio/Gaivota atas publicadas sem empenho", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
