#!/usr/bin/env python3
"""Procura segredos e arquivos .env no repositório Git.

Uso:  python scan.py            (arquivos rastreados)
      python scan.py --staged   (o que vai entrar no próximo commit)
Sai com 1 se achar algo e com 2 se não conseguir verificar.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
sys.path.insert(0, HERE)
from rules import exposed_ports, find_secrets, is_env_file  # noqa: E402

MAX_BYTES = 2_000_000


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def main():
    staged = "--staged" in sys.argv[1:]
    try:
        root = git("rev-parse", "--show-toplevel").decode("utf-8").strip()
        os.chdir(root)
        if staged:
            listing = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
        else:
            listing = git("ls-files", "-z")
    except (OSError, subprocess.CalledProcessError):
        print("Não foi possível consultar o Git. Nada foi verificado.")
        return 2

    problems, skipped = [], []
    for path in filter(None, listing.decode("utf-8", "surrogateescape").split("\0")):
        if is_env_file(path):
            problems.append("%s: arquivo .env não deve ir para o Git" % path)
            continue
        try:
            if staged:
                raw = git("show", ":" + path)
            else:
                with open(path, "rb") as handle:
                    raw = handle.read(MAX_BYTES + 1)
        except (OSError, subprocess.CalledProcessError):
            skipped.append(path)
            continue
        if len(raw) > MAX_BYTES or b"\0" in raw[:4096]:
            skipped.append(path)
            continue
        text = raw.decode("utf-8", "replace")
        for line, rule in find_secrets(text) + exposed_ports(path, text):
            problems.append("%s:%d: %s" % (path, line, rule))

    for item in problems:
        print(item)
    if skipped:
        print("Não verificados (binários, grandes ou ilegíveis): %d" % len(skipped))
    print("%d problema(s) encontrado(s)." % len(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
