"""Isolamento: onde o agente pode gravar, o que pode ler e para onde pode se conectar.

É uma análise de texto do comando. Não vê o que um script faz por dentro; para isso use o sandbox.
"""
import json
import os
import re
import shlex
import tempfile

SITES_PADRAO = [
    "localhost", "127.0.0.1", "::1",
    "github.com", "api.github.com", "objects.githubusercontent.com", "raw.githubusercontent.com",
    "codeload.github.com", "registry.npmjs.org", "pypi.org", "files.pythonhosted.org",
]
METADADOS = {"169.254.169.254", "metadata.google.internal", "100.100.100.200"}
CREDENCIAIS = re.compile(
    r"(?i)(?:^|/)(?:\.ssh/(?!known_hosts$|[^/]*\.pub$)[^/]+|\.aws/|\.gnupg/|\.azure/|\.config/gcloud/"
    r"|\.netrc$|\.git-credentials$|\.claude/\.credentials\.json$)")
SEPARADORES = {";", "&&", "||", "|", "&", "|&", "(", ")", ";;"}
PREFIXOS = {"sudo", "nohup", "command", "time", "exec", "timeout", "xargs", "if", "then", "elif", "else",
            "while", "until", "do", "{", "!"}
SHELLS = {"bash", "sh", "zsh", "dash", "powershell", "pwsh", "cmd"}
GRAVA_TODOS = {"tee", "touch", "mkdir", "rm", "rmdir", "unlink", "truncate", "mv", "chmod", "chown",
               "set-content", "add-content", "out-file", "new-item", "remove-item", "move-item"}
GRAVA_ULTIMO = {"cp", "install", "ln", "rsync", "copy-item"}
REDE = {"curl", "wget", "ssh", "scp", "sftp", "rsync", "nc", "ncat", "telnet", "ftp",
        "iwr", "irm", "invoke-webrequest", "invoke-restmethod"}
CURL_COM_VALOR = {"-H", "--header", "-d", "--data", "--data-raw", "--data-binary", "--data-urlencode",
                  "-o", "--output", "-X", "--request", "-u", "--user", "-A", "--user-agent", "-e",
                  "--referer", "-F", "--form", "-m", "--max-time", "-w", "--write-out", "-b", "--cookie",
                  "-c", "--cookie-jar", "-i", "-p", "-P", "-l", "-O"}


def carregar_config(raiz):
    """Configuração do usuário. Arquivo quebrado gera erro, e o hook bloqueia."""
    caminho = os.path.join(raiz or "", ".claude", "mm-sentinela.json")
    config = {}
    if raiz and os.path.exists(caminho):
        with open(caminho, encoding="utf-8-sig") as arquivo:
            config = json.load(arquivo)
    return {
        "escrita_extra": list(config.get("escrita_extra", [])),
        "sites": SITES_PADRAO + list(config.get("sites_permitidos", [])),
        "restringir_web": bool(config.get("restringir_web", False)),
    }


def _real(caminho, base):
    caminho = os.path.expandvars(os.path.expanduser(caminho))
    if os.name == "nt":  # Git Bash: /c/Users -> c:/Users
        caminho = re.sub(r"^/([a-zA-Z])(?=/|$)", r"\1:", caminho)
    if not os.path.isabs(caminho):
        caminho = os.path.join(base, caminho)
    return os.path.normcase(os.path.realpath(caminho))


def _dentro(alvo, pasta):
    return alvo == pasta or alvo.startswith(pasta.rstrip(os.sep) + os.sep)


def pode_gravar(caminho, base, raiz, config):
    if caminho in ("/dev/null", "/dev/stdout", "/dev/stderr") or caminho.lower() == "nul":
        return True
    if not raiz or os.path.expandvars(caminho).startswith(("$", "`", "%")):
        return False  # sem saber o destino, nega
    if os.name != "nt" and re.match(r"^[a-zA-Z]:[/\\]", caminho):
        return False  # caminho de disco do Windows fora do Windows
    alvo = _real(caminho, base or raiz)
    claude = _real("~/.claude", raiz)
    if _dentro(alvo, claude):  # memória e planos do próprio Claude Code
        return _dentro(alvo, os.path.join(claude, "plans")) or (
            _dentro(alvo, os.path.join(claude, "projects")) and os.sep + "memory" + os.sep in alvo)
    permitidas = [raiz, tempfile.gettempdir(), "/tmp"] + config["escrita_extra"]
    return any(_dentro(alvo, _real(p, raiz)) for p in permitidas)


def e_credencial(caminho):
    return CREDENCIAIS.search(caminho.replace("\\", "/")) is not None


def site_permitido(host, config):
    host = host.lower().strip("[]").rstrip(".")
    for site in config["sites"]:
        site = site.lower()
        if host == site or (site.startswith("*.") and host.endswith(site[1:])):
            return True
    return False


def _host(texto):
    achado = re.match(r"(?i)^(?:[a-z][a-z0-9+.\-]*://)?(?:[^/@\s]*@)?(\[[^\]]+\]|[^/:?#\s]+)", texto)
    return achado.group(1) if achado else ""


def motivo_web(url, config):
    host = _host(url).lower().strip("[]")
    if host in METADADOS:
        return "endereço de metadados da nuvem entrega credenciais"
    if config["restringir_web"] and not site_permitido(host, config):
        return "site fora da lista permitida (%s)" % host
    return None


def _sem_heredoc(comando):
    return re.sub(r"<<-?\s*([\"']?)(\w+)\1([^\n]*)\n.*?\n\s*\2(?=\n|$)", r"\3", comando, flags=re.S)


def _quebras(comando):
    """Troca quebra de linha fora de aspas por ';'."""
    saida, aspas = [], None
    for letra in comando:
        if aspas:
            aspas = None if letra == aspas else aspas
        elif letra in "\"'":
            aspas = letra
        elif letra == "\n":
            letra = ";"
        saida.append(letra)
    return "".join(saida)


def partes(comando):
    """Divide o comando em (palavras, destinos de redirecionamento)."""
    texto = _quebras(_sem_heredoc(comando.replace("\\\n", " ").replace("\\", "/")))
    leitor = shlex.shlex(texto, posix=True, punctuation_chars=True)
    leitor.whitespace_split = True
    try:
        fichas = list(leitor)
    except ValueError:
        fichas = re.findall(r"&&|\|\||>>|[;|&<>]|[^\s;|&<>]+", texto)
    palavras, destinos, redirecionando = [], [], False
    for ficha in fichas:
        if redirecionando:
            if not (ficha.isdigit() or ficha == "-"):
                destinos.append(ficha)
            redirecionando = False
        elif ">" in ficha and not ficha.strip("<>&|"):
            redirecionando = True
            if palavras and palavras[-1].isdigit():
                palavras.pop()
        elif ficha in SEPARADORES:
            yield palavras, destinos
            palavras, destinos = [], []
        else:
            palavras.append(ficha)
    yield palavras, destinos


def _programa(palavras):
    prefixado = False
    for indice, palavra in enumerate(palavras):
        if re.match(r"^\w+=", palavra) or palavra in PREFIXOS or palavra == "env" and len(palavras) > indice + 1:
            prefixado = prefixado or palavra in PREFIXOS
            continue
        if prefixado and (palavra.startswith("-") or re.match(r"^\d+[smhd]?$|^\{\}$", palavra)):
            continue  # opções do prefixo, como "timeout 5" e "xargs -n 1"
        nome = palavra.split("/")[-1].lower()
        return (nome[:-4] if nome.endswith(".exe") else nome), palavras[indice + 1:]
    return "", []


def _internos(comando):
    """Comandos escondidos em crases ou em $( ), inclusive dentro de aspas duplas."""
    return re.findall(r"`([^`]+)`", comando) + re.findall(r"\$\(((?:[^()]|\([^()]*\))+)\)", comando)


def _subshell(programa, args):
    """Comando passado como texto para outro interpretador de comandos."""
    if programa == "eval":
        return " ".join(args)
    if programa in SHELLS:
        for indice, arg in enumerate(args[:-1]):
            if re.match(r"(?i)^(-[a-z]*c|-command|/c)$", arg):
                return " ".join(args[indice + 1:])
    return None


def _valor(args, curta, longas):
    """Valores de uma opção, nas formas "-o x", "-sSLo x", "--output x" e "--output=x"."""
    for indice, arg in enumerate(args):
        nome, igual, valor = arg.partition("=")
        if nome in longas and igual:
            yield valor
        elif indice + 1 < len(args) and (arg in longas or (
                curta and re.match(r"^-[a-zA-Z]*%s$" % curta, arg))):
            yield args[indice + 1]


def _alvos_de_escrita(programa, args):
    livres = [a for a in args if not a.startswith("-")]
    if programa in GRAVA_TODOS:
        return livres
    if programa in GRAVA_ULTIMO:
        destino = list(_valor(args, "t", ("--target-directory", "-Destination")))
        return destino or (livres[-1:] if len(livres) > 1 else [])
    if programa == "sed" and any(a.startswith(("-i", "--in-place")) for a in args):
        return livres if "-e" in args else livres[1:]
    if programa == "dd":
        return [a[3:] for a in args if a.startswith("of=")]
    if programa == "curl":
        return [v for v in _valor(args, "o", ("--output", "--output-dir")) if v != "-"]
    if programa == "wget":
        saidas = list(_valor(args, "O", ("--output-document",))) + list(_valor(args, "P", ("--directory-prefix",)))
        return [v for v in saidas if v != "-"]
    if programa == "tar" and args and ("--extract" in args or "x" in args[0]):
        return list(_valor(args, "C", ("--directory",)))
    if programa == "unzip":
        return list(_valor(args, "d", ()))
    if programa == "git" and "clone" in args:
        depois = [a for a in args[args.index("clone") + 1:] if not a.startswith("-")]
        return depois[1:2]
    return []


def _hosts(programa, args):
    """Hosts que o comando contata. None quando não dá para saber."""
    if all(a.startswith("-") for a in args):
        return []
    if programa in ("scp", "sftp", "rsync"):
        remotos = [a for a in args if re.match(r"^(?![a-zA-Z]:)[^/\s]+:|^\w+://", a)]
        if programa == "sftp" and not remotos:
            remotos = [a for a in args if not a.startswith("-")][-1:]
        return [_host(a) for a in remotos]
    if programa in ("ssh", "nc", "ncat", "telnet", "ftp"):
        livres = [a for i, a in enumerate(args) if not a.startswith("-")
                  and (i == 0 or args[i - 1] not in ("-p", "-i", "-l", "-o", "-L", "-R", "-J"))]
        return [_host(livres[0])] if livres else None
    achados, pular = [], False
    for arg in args:
        if pular:
            pular = False
        elif arg in CURL_COM_VALOR:
            pular = True
        elif "://" in arg:
            achados.append(_host(arg))
        elif not arg.startswith("-") and re.match(r"^(localhost|[\w-]+(\.[\w-]+)+)(:\d+)?(/|$)", arg):
            achados.append(_host(arg))
        elif arg.startswith("$"):
            return None
    return achados or None


def motivo_isolamento(comando, base, raiz, config, protegido, nivel=0):
    """Motivo para bloquear o comando, ou None. `protegido` reconhece arquivo de configuração."""
    if nivel > 3:
        return "comando com camadas demais para verificar"
    for interno in _internos(comando):
        motivo = motivo_isolamento(interno, base, raiz, config, protegido, nivel + 1)
        if motivo:
            return motivo
    atual = base or raiz
    for palavras, destinos in partes(comando):
        programa, args = _programa(palavras)
        livres = [a for a in args if not a.startswith("-")]
        interno = _subshell(programa, args)
        if interno is not None:
            motivo = motivo_isolamento(interno, atual, raiz, config, protegido, nivel + 1)
            if motivo:
                return motivo
        if programa == "printenv" or (programa == "env" and not args) or (
                programa in ("get-childitem", "gci", "ls", "dir") and any(a.lower().startswith("env:") for a in args)):
            return "listar variáveis de ambiente expõe segredos"
        if any(e_credencial(p) for p in args + destinos):
            return "o comando mexe em arquivo de credenciais"
        for alvo in destinos + _alvos_de_escrita(programa, args):
            if protegido(alvo):
                return "o agente não pode alterar arquivos de configuração e das travas (%s)" % alvo
            if not pode_gravar(alvo, atual, raiz, config):
                return "gravar fora da pasta do projeto (%s)" % alvo
        if programa in ("cd", "pushd", "set-location") and livres and atual:
            atual = _real(livres[0], atual)
        if programa == "git":
            if "config" in args and any(a.lower().startswith("core.hookspath") for a in args):
                return "mudar core.hooksPath desliga as verificações do Git"
            urls = [a for a in args if re.match(r"^(\w+://|[\w.-]+@[\w.-]+:)", a)]
            if urls and not all(site_permitido(_host(u), config) for u in urls):
                return "repositório remoto fora da lista permitida"
        if programa in REDE:
            hosts = _hosts(programa, args)
            if hosts is None:
                return "não dá para saber para onde o comando se conecta"
            for host in hosts:
                if not site_permitido(host, config):
                    return "conexão com site fora da lista permitida (%s)" % host
    return None
