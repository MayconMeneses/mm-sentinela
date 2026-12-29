#!/usr/bin/env python3
"""Hook PreToolUse da mm-sentinela. Sai com 2 para bloquear. Qualquer falha interna também bloqueia."""
import json
import os
import sys


def decide(event):
    from isolamento import carregar_config, e_credencial, motivo_isolamento, motivo_web, pode_gravar
    from rules import command_reason, file_reason, find_secrets, is_protected_config

    tool = event["tool_name"]
    data = event["tool_input"]
    raiz = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd")
    base = event.get("cwd") or raiz
    config = carregar_config(raiz)
    if tool in ("Bash", "PowerShell"):
        command = data["command"]
        return command_reason(command) or motivo_isolamento(command, base, raiz, config, is_protected_config)
    if tool == "WebFetch":
        url = data["url"]
        return "o endereço contém um segredo" if find_secrets(url) else motivo_web(url, config)
    path = data.get("file_path") or data.get("notebook_path")
    if not path:
        return None
    if e_credencial(path):
        return "arquivo de credenciais não é lido nem alterado pelo agente"
    pieces = [data.get("content"), data.get("new_string"), data.get("new_source")]
    pieces += [edit.get("new_string") for edit in data.get("edits", [])]
    reason = file_reason(tool, path, "\n".join(p for p in pieces if p))
    if reason:
        return reason
    if tool != "Read" and not pode_gravar(path, base, raiz, config):
        return "gravar fora da pasta do projeto"
    return None


def main():
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        reason = decide(event)
    except BaseException as error:  # falha fechada de propósito
        reason = "a verificação de segurança falhou (%s)" % type(error).__name__
    if reason:
        sys.stderr.buffer.write(("mm-sentinela bloqueou: %s\n" % reason).encode("utf-8"))
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
