# mm-sentinela

Skill de defesa para Claude Code: checklists, revisor de segurança, travas automáticas e varredura de segredos.
MM System Creator.

## Instalar (Windows, Git Bash)

Precisa de Python 3 e Git. Abra o **Git Bash** e copie uma linha de cada vez, apertando Enter.

1. Baixar a Skill:
   ```
   git clone https://github.com/MayconMeneses/mm-sentinela.git
   ```
2. Entrar na pasta:
   ```
   cd mm-sentinela
   ```
3. Instalar no seu projeto (troque pelo caminho do projeto, entre aspas, com barras `/`):
   ```
   python install.py "C:/Users/SEU_USUARIO/projetos/meu-projeto"
   ```
4. Feche e abra o Claude Code dentro do projeto. Digite `/hooks` para conferir a trava.
5. Peça: `use a mm-sentinela para revisar este projeto`.

Para atualizar, repita o passo 3 depois de `git pull`. A instalação é por computador: o `settings.local.json`
guarda o caminho do seu Python.

## O que é bloqueado

Push forçado, `reset --hard`, `clean -f`, `--no-verify`, apagar pastas, `DROP`/`TRUNCATE`/`DELETE` sem `WHERE`,
baixar script e executar, socket do Docker, apagar volumes, `chmod 777`, ler ou editar `.env`, gravar segredo no
código, trocar código por comentário "resto do código" e alterar as próprias travas.

## Limites

As travas usam padrões de texto. Comando ofuscado, script que faz o mesmo ou ferramenta MCP podem passar.
Use junto com permissões do Claude Code, proteção de push do GitHub, CI e backup. Nada garante sistema sem falhas.

## CI no GitHub (opcional)

Copie `templates/seguranca-ci.yml` para `.github/workflows/seguranca.yml` e suba também a pasta
`.claude/skills/mm-sentinela` do projeto.

## Testes

```
python -m unittest discover -s tests -v
```
