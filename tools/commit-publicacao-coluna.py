#!/usr/bin/env python3
"""Make a fast-forwardable commit in a detached QA clone; never push by itself."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout.strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_read(root, p, missing=False):
    rel = PurePosixPath(p)
    require(rel.as_posix() == p and not rel.is_absolute() and '..' not in rel.parts, "Caminho inválido")
    for i in range(len(rel.parts)):
        require(not root.joinpath(*rel.parts[:i+1]).is_symlink(), "Link simbólico recusado")
    path = root / p
    return None if missing and not path.exists() else path.read_bytes()


def criar_commit(repo, bundle, base):
    repo, bundle = repo.resolve(strict=True), bundle.resolve(strict=True)
    require(not bundle.is_relative_to(repo), "Pacote deve ficar fora do checkout")
    require(re.fullmatch(r"[a-f0-9]{40}", base), "Use o SHA completo verificado")
    require(Path(git(repo, "rev-parse", "--show-toplevel")).resolve() == repo, "Use a raiz do checkout")
    require(git(repo, "rev-parse", "HEAD") == base, "A base do checkout mudou")
    symbolic = subprocess.run(["git","-C",str(repo),"symbolic-ref","-q","HEAD"],
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    require(symbolic.returncode == 1, "Use um clone descartável com HEAD destacado")
    require(not git(repo, "status", "--porcelain=v1", "--untracked-files=all"), "Checkout contém alterações")
    m = json.loads(safe_read(bundle,"manifesto.json"))
    require(m.get("schema")==1 and m.get("status")=="staged", "Manifesto inválido")
    author, ident = m["author"], m["id"]
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}", author) and re.fullmatch(r"[a-f0-9]{32}",ident),
            "Identificação inválida")
    registro = json.loads(safe_read(repo,"colunas.json"))
    profile = registro["colunistas"][author]["pagina"]
    require(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}\.html",profile) and profile!="colunistas.html",
            "Perfil inválido")
    article = f"{author}/coluna-{ident}.html"
    require(m["url"] == "https://portal.livresom.com/"+article, "URL divergente")
    paths = m["files"]
    cover = [p for p in paths if re.fullmatch(rf"images/{author}-coluna-{ident}\.(jpg|png|webp)",p)]
    require(len(cover)==1 and set(paths)=={article, cover[0], profile, "colunas.json","colunistas.html"},
            "O lote contém caminhos fora da coluna")
    body = {}
    for p, hashes in paths.items():
        old = safe_read(repo,p,missing=True)
        require((None if old is None else sha(old))==hashes["base_sha256"],
                "A base editorial mudou; gere um novo pacote a partir do HEAD publicado")
        require((old is None)==(p in (article,cover[0])), "Alteração inesperada de arquivo existente")
        body[p]=safe_read(bundle,p)
        require(sha(body[p])==hashes["new_sha256"], "O pacote foi alterado")
    # Starting here, only the caller's disposable checkout can be changed.
    for p, data in body.items():
        (repo/p).parent.mkdir(parents=True,exist_ok=True)
        (repo/p).write_bytes(data)
    git(repo,"add","--",*paths)
    require(set(git(repo,"diff","--cached","--name-only").splitlines())==set(paths), "Diff não corresponde ao lote")
    git(repo,"commit","-m",f"Colunas: publicar artigo de {author}")
    require(git(repo,"rev-parse","HEAD^")==base, "O commit perdeu sua base")
    return git(repo,"rev-parse","HEAD")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkout", type=Path, required=True)
    p.add_argument("--pacote", type=Path, required=True)
    p.add_argument("--base", required=True)
    a=p.parse_args()
    try:
        print(criar_commit(a.checkout,a.pacote,a.base))
    except (ValueError,TypeError,KeyError,OSError,subprocess.CalledProcessError):
        p.exit(1, "Commit não preparado. Preserve a versão no ar e descarte somente o checkout de QA.\n")


if __name__ == "__main__":
    main()
