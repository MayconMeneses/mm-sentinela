#!/usr/bin/env python3
"""Instala a mm-sentinela em um projeto.

Uso:  python install.py "C:/caminho/do/projeto"
Não apaga configurações existentes. Faz cópia do settings.local.json antes de mudar.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
MARKER = "mm-sentinela/guard.py"
PRE_COMMIT = '#!/bin/sh\nexec "%s" .claude/skills/mm-sentinela/scripts/scan.py --staged\n'


def main(argv):
    if len(argv) != 2 or not Path(argv[1]).is_dir():
        print('Uso: python install.py "caminho/do/projeto"')
        return 2
    project = Path(argv[1]).resolve()
    claude = project / ".claude"
    settings_file = claude / "settings.local.json"

    # ler antes de copiar: se o arquivo estiver quebrado, nada é alterado
    settings = {}
    if settings_file.exists():
        try:
            settings = json.loads(settings_file.read_text(encoding="utf-8"))
        except ValueError:
            print("settings.local.json inválido. Corrija antes. Nada foi alterado.")
            return 1

    skill = claude / "skills" / "mm-sentinela"
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    skill.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SOURCE / "SKILL.md", skill / "SKILL.md")
    for folder in ("references", "templates", "scripts", "hooks"):
        shutil.copytree(SOURCE / folder, skill / folder, dirs_exist_ok=True, ignore=ignore)
    shutil.copytree(SOURCE / "hooks", claude / "hooks" / "mm-sentinela", dirs_exist_ok=True, ignore=ignore)
    shutil.copytree(SOURCE / "agents", claude / "agents", dirs_exist_ok=True)

    entries = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    if MARKER not in json.dumps(entries):
        entries.append({
            "matcher": "Bash|PowerShell|Read|Write|Edit|MultiEdit|NotebookEdit",
            "hooks": [{
                "type": "command",
                "command": Path(sys.executable).as_posix(),
                "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/" + MARKER],
                "timeout": 30,
                "onFailure": "block",
            }],
        })
        if settings_file.exists():
            shutil.copy2(settings_file, settings_file.with_suffix(".json.bak"))
        settings_file.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    inside_git = subprocess.run(["git", "-C", str(project), "rev-parse", "--git-path", "hooks/pre-commit"],
                                capture_output=True, text=True)
    if inside_git.returncode == 0:
        pre_commit = project / inside_git.stdout.strip()
        if pre_commit.exists():
            print("Já existe um pre-commit; não foi alterado. Acrescente nele: scan.py --staged")
        else:
            pre_commit.parent.mkdir(parents=True, exist_ok=True)
            pre_commit.write_text(PRE_COMMIT % Path(sys.executable).as_posix(), encoding="utf-8", newline="\n")
            pre_commit.chmod(0o755)
    else:
        print("A pasta não é um repositório Git; o pre-commit não foi instalado.")

    print("mm-sentinela instalada em %s" % project)
    print("Feche e abra o Claude Code e confira com /hooks.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
