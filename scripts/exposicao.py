#!/usr/bin/env python3
"""Pergunta ao SEU sistema se arquivos internos estão publicados.

Uso:  python exposicao.py http://localhost:3000
Só aceita localhost ou site que esteja em .claude/mm-sentinela.json.
Sai com 1 se achar algo e com 2 se não conseguir verificar.
"""
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
from isolamento import SITES_PADRAO, carregar_config, site_permitido  # noqa: E402

CAMINHOS = {
    "/.env": "=", "/.env.production": "=", "/.git/config": "[core]", "/.git/HEAD": "ref:",
    "/backup.sql": "CREATE ", "/dump.sql": "CREATE ", "/docker-compose.yml": "services:",
}
PUBLICOS = set(SITES_PADRAO) - {"localhost", "127.0.0.1", "::1"}


class SemRedirecionar(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main(argv):
    if len(argv) != 2 or urllib.parse.urlsplit(argv[1]).scheme not in ("http", "https"):
        print("Uso: python exposicao.py http://localhost:3000")
        return 2
    base = argv[1].rstrip("/")
    host = urllib.parse.urlsplit(base).hostname or ""
    if host in PUBLICOS or not site_permitido(host, carregar_config(os.getcwd())):
        print("Recusado: teste só o seu sistema. Acrescente o domínio em .claude/mm-sentinela.json.")
        return 2
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), SemRedirecionar)
    achados, falhas = [], 0
    for caminho, sinal in CAMINHOS.items():
        try:
            with opener.open(base + caminho, timeout=10) as resposta:
                corpo = resposta.read(4000).decode("utf-8", "replace")
            if sinal in corpo and "<html" not in corpo.lower():
                achados.append(caminho)
        except urllib.error.HTTPError:
            pass
        except OSError:
            falhas += 1
    for caminho in achados:
        print("EXPOSTO: %s" % caminho)
    if falhas:
        print("Sem resposta em %d endereço(s). Verificação incompleta." % falhas)
    print("%d arquivo(s) exposto(s) em %d testados." % (len(achados), len(CAMINHOS) - falhas))
    return 1 if achados else 2 if falhas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
