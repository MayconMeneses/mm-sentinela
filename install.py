#!/usr/bin/env python3
"""Instala a mm-sentinela em um projeto.

Uso:  python install.py "C:/caminho/do/projeto" [--sandbox]
--sandbox liga também o sandbox do Claude Code (macOS, Linux ou WSL2).
Não apaga configurações existentes. Faz cópia do settings.local.json antes de mudar.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
MARKER = "mm-sentinela/guard.py"
MATCHER = "Bash|PowerShell|Read|Write|Edit|MultiEdit|NotebookEdit|WebFetch"
CONFIG = {"sites_permitidos": [], "restringir_web": False, "escrita_extra": []}
PRE_COMMIT = '#!/bin/sh\nexec "%s" .claude/skills/mm-sentinela/scripts/scan.py --staged\n'


def main(argv):
    sandbox = "--sandbox" in argv
    argv = [a for a in argv if a != "--sandbox"]
    if len(argv) != 2 or not Path(argv[1]).is_dir():
        print('Uso: python install.py "caminho/do/projeto" [--sandbox]')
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

    before = json.dumps(settings, sort_keys=True)
    entries = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
    ours = [entry for entry in entries if MARKER in json.dumps(entry)]
    if ours:
        ours[0]["matcher"] = MATCHER
    else:
        entries.append({
            "matcher": MATCHER,
            "hooks": [{
                "type": "command",
                "command": Path(sys.executable).as_posix(),
                "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/" + MARKER],
                "timeout": 30,
                "onFailure": "block",
            }],
        })
    if sandbox:
        sys.path.insert(0, str(SOURCE / "hooks"))
        from isolamento import SITES_PADRAO
        box = settings.setdefault("sandbox", {})
        box["enabled"] = True
        box["allowUnsandboxedCommands"] = False
        network = box.setdefault("network", {})
        network["strictAllowlist"] = True
        domains = network.setdefault("allowedDomains", [])
        domains += [site for site in SITES_PADRAO if site != "::1" and site not in domains]
        settings.setdefault("permissions", {})["blockReadsOutsideWorkingDirectories"] = True
    if json.dumps(settings, sort_keys=True) != before:
        if settings_file.exists():
            shutil.copy2(settings_file, settings_file.with_suffix(".json.bak"))
        settings_file.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    config_file = claude / "mm-sentinela.json"
    if not config_file.exists():
        config_file.write_text(json.dumps(CONFIG, indent=2) + "\n", encoding="utf-8")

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
    if sandbox:
        print("Sandbox ligado nas configurações. Ele não funciona no Windows fora do WSL2.")
        print("Teste no Claude Code: touch ~/sandbox-probe  e  curl https://example.com  (os dois devem falhar).")
    print("Feche e abra o Claude Code e confira com /hooks.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
