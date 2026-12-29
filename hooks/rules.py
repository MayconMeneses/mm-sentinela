"""Regras de bloqueio da mm-sentinela, usadas pelo hook e pelo scanner."""
import re
import shlex

SECRET_PATTERNS = [
    ("Chave de acesso AWS", r"\bAKIA[0-9A-Z]{16}\b"),
    ("Token do GitHub", r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})"),
    ("Chave privada", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY"),
    ("Chave de API de IA", r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}"),
    ("Chave do Google", r"\bAIza[0-9A-Za-z_\-]{35}"),
    ("Token do Slack", r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    ("Chave de pagamento em produção", r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}"),
    ("Banco de dados com senha na URL",
     r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:/@'\"]+:(?!\$|\{|<|\*)[^\s@'\"]{3,}@"),
]

GENERIC_SECRET = re.compile(
    r"(?i)(?:password|passwd|senha|secret|api_?key|access_?token|auth_?token)[\"']?\s*[:=]\s*[\"']([^\"'\s]{8,})[\"']")
PLACEHOLDER_VALUE = re.compile(r"(?i)^(?:\$|\{|<|\*{3}|x{4}|your|sua|seu|change|troque|example|exemplo|dummy|fake|test)")

LAZY_COMMENT = re.compile(
    r"(?im)^\s*(?://|#|/\*|\{/\*|<!--|--)\s*(?:\.\.\.|…)?\s*"
    r"(?:(?:the )?rest of (?:the )?(?:code|file)|remaining (?:code|implementation)|existing code|"
    r"(?:o )?resto do (?:código|codigo|arquivo)|(?:código|codigo) (?:existente|restante|anterior)|"
    r"mant(?:é|e)m (?:o )?resto)\b")

DOC_EXTENSIONS = (".md", ".txt", ".rst")


def find_secrets(text):
    """Devolve (linha, nome da regra). Nunca devolve o valor do segredo."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        for name, pattern in SECRET_PATTERNS:
            if re.search(pattern, line):
                found.append((number, name))
        match = GENERIC_SECRET.search(line)
        if match and not PLACEHOLDER_VALUE.search(match.group(1)):
            found.append((number, "Senha ou chave escrita no código"))
    return found


PUBLISHED_PORT = re.compile(
    r"^\s*-\s*[\"']?(?:0\.0\.0\.0:)?(?:\d+:)?(3306|5432|6379|9200|11211|27017)(?:/tcp)?[\"']?\s*(?:#.*)?$")


def exposed_ports(path, text):
    """Portas de banco publicadas para a rede em arquivos do Docker Compose."""
    name = path.replace("\\", "/").split("/")[-1].lower()
    if not re.match(r"(?:docker-)?compose[\w.\-]*\.ya?ml$", name):
        return []
    return [(number, "porta de banco %s aberta para a rede; use 127.0.0.1" % match.group(1))
            for number, line in enumerate(text.splitlines(), 1)
            for match in [PUBLISHED_PORT.match(line)] if match]


def is_env_file(path):
    name = path.replace("\\", "/").rstrip("/").split("/")[-1].lower()
    if name in (".env.example", ".env.sample", ".env.template"):
        return False
    return name == ".env" or name.startswith(".env.")


PROTECTED = re.compile(
    r"/(?:claude\.md|claude\.local\.md|agents\.md|\.mcp\.json|\.gitconfig)$"
    r"|/(?:\.vscode|\.idea|\.husky)(?:/|$)"
    r"|/\.git/(?:hooks(?:/|$)|config$)"
    r"|/\.claude/(?:hooks|agents|commands|skills/mm-[^/]*)(?:/|$)"
    r"|/\.claude/(?:settings(?:\.local)?|mm-sentinela)\.json$")


def is_protected_config(path):
    normalized = "/" + path.replace("\\", "/").lower()
    normalized = re.sub(r"/(?:\./)+", "/", normalized)
    return PROTECTED.search(normalized) is not None


DANGEROUS_COMMANDS = [
    ("push forçado apaga histórico", r"\bgit\b[^;&|]*\bpush\b[^;&|]*(?:\s--force(?!-with-lease)\b|\s-f\b|\s\+\S+)"),
    ("git reset --hard descarta trabalho", r"\bgit\b[^;&|]*\breset\b[^;&|]*--hard"),
    ("git clean -f apaga arquivos", r"\bgit\b[^;&|]*\bclean\b[^;&|]*\s-\w*f"),
    ("--no-verify pula as verificações", r"\bgit\b[^;&|]*\s--no-verify\b"),
    ("DROP apaga estrutura do banco", r"(?i)\bdrop\s+(?:table|database|schema)\b"),
    ("TRUNCATE apaga todos os dados", r"(?i)\btruncate\s+table\b"),
    ("DELETE sem WHERE apaga a tabela inteira", r"(?i)\bdelete\s+from\s+[\w.\"`]+\s*(?:;|[\"']|$)"),
    ("baixar script e executar direto", r"\b(?:curl|wget)\b[^;&]*\|\s*(?:sudo\s+)?(?:ba|z|da)?sh\b"),
    ("baixar script e executar direto", r"(?i)\b(?:irm|iwr|invoke-webrequest|invoke-restmethod)\b[^;]*\|\s*(?:iex|invoke-expression)\b"),
    ("expõe o socket do Docker", r"(?:-v|--volume|--mount)[^;&|]*docker\.sock"),
    ("apaga volumes do Docker", r"\bdocker[ -]compose\b[^;&|]*\bdown\b[^;&|]*(?:\s-v\b|--volumes)"),
    ("apaga volumes do Docker", r"\bdocker\s+(?:volume\s+(?:rm|prune)|system\s+prune[^;&|]*--volumes)"),
    ("permissão 777 libera tudo para todos", r"\bchmod\b[^;&|]*\b777\b"),
    ("formata ou sobrescreve disco", r"\bmkfs(?:\.\w+)?\b|\bdd\b[^;&|]*\bof=/dev/"),
]

SAFE_TO_DELETE = {"node_modules", "dist", "build", ".next", "__pycache__", ".pytest_cache", "coverage", ".venv"}


def _recursive_delete_reason(command):
    for part in re.split(r"[;&|\n]+", command):
        try:
            words = shlex.split(part, posix=True)
        except ValueError:
            words = part.split()
        for index, word in enumerate(words):
            if word.split("/")[-1] != "rm":
                continue
            args = words[index + 1:]
            flags = [a for a in args if a.startswith("-")]
            recursive = any(a == "--recursive" or (not a.startswith("--") and "r" in a.lower()) for a in flags)
            if not recursive:
                continue
            targets = [a.rstrip("/") for a in args if not a.startswith("-")]
            safe = targets and all(
                t.split("/")[-1] in SAFE_TO_DELETE and not t.startswith(("/", "~", "$")) and ".." not in t
                for t in targets)
            if not safe:
                return "apagar pastas inteiras exige que você mesmo faça"
    if re.search(r"(?i)\bremove-item\b[^;&|]*-recurse", command):
        return "apagar pastas inteiras exige que você mesmo faça"
    return None


def command_reason(command):
    """Motivo para bloquear o comando, ou None."""
    for reason, pattern in DANGEROUS_COMMANDS:
        if re.search(pattern, command):
            return reason
    reason = _recursive_delete_reason(command)
    if reason:
        return reason
    normalized = command.replace("\\", "/")
    for token in re.findall(r"[\w./~$-]*\.env(?:\.[\w-]+)?(?![\w-])", normalized):
        # "process.env" e "import.meta.env" são código, não arquivos
        if token in ("process.env", "import.meta.env"):
            continue
        if is_env_file(token):
            return "o arquivo .env guarda segredos e não deve ser lido nem alterado pelo agente"
    touches_guard = re.search(r"\.claude/(?:hooks|skills/mm-|agents|mm-sentinela\.json|settings(?:\.local)?\.json)", normalized)
    writes = re.search(r">|\b(?:rm|mv|cp|tee|truncate|chmod|install)\b|\bsed\b[^;&|]*\s-i", normalized)
    if touches_guard and writes:
        return "o agente não pode alterar as próprias travas de segurança"
    if find_secrets(command):
        return "o comando contém um segredo"
    return None


def file_reason(tool, path, new_text):
    """Motivo para bloquear leitura ou escrita de arquivo, ou None."""
    if is_env_file(path):
        return "o arquivo .env guarda segredos; edite você mesmo"
    if tool == "Read":
        return None
    if is_protected_config(path):
        return "o agente não pode alterar arquivos de configuração e das travas"
    secrets = find_secrets(new_text)
    if secrets:
        return "segredo no conteúdo (%s); use variável de ambiente" % secrets[0][1]
    if not path.lower().endswith(DOC_EXTENSIONS) and LAZY_COMMENT.search(new_text):
        return "comentário no lugar de código real; escreva o trecho completo"
    return None
