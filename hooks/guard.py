#!/usr/bin/env python3
"""Hook PreToolUse da mm-sentinela. Sai com 2 para bloquear. Qualquer falha interna também bloqueia."""
import json
import sys


def decide(event):
    from rules import command_reason, file_reason

    tool = event["tool_name"]
    data = event["tool_input"]
    if tool in ("Bash", "PowerShell"):
        return command_reason(data["command"])
    path = data.get("file_path") or data.get("notebook_path")
    if not path:
        return None
    pieces = [data.get("content"), data.get("new_string"), data.get("new_source")]
    pieces += [edit.get("new_string") for edit in data.get("edits", [])]
    return file_reason(tool, path, "\n".join(p for p in pieces if p))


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
