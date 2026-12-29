# Exposição, detecção e restauração

## Exposto na internet

- [ ] Banco, cache e painéis sem porta pública (`scan.py` avisa no `docker-compose`).
- [ ] Armazenamento de arquivos privado por padrão.
- [ ] No Supabase e similares, regras por linha (RLS) ligadas em toda tabela exposta.
- [ ] `python exposicao.py http://localhost:3000` não encontra arquivo interno publicado.

## Perceber a invasão

- [ ] Logs copiados para fora do servidor.
- [ ] Alerta para muitas falhas de login, novo administrador e arquivo alterado.
- [ ] Isca: uma chave ou usuário falso que ninguém deveria usar; qualquer uso dispara alerta.
- [ ] Ferramentas possíveis, se o usuário quiser: CrowdSec, Wazuh, Fail2ban.

## Restaurar

- [ ] Uma cópia offline ou imutável, com credencial diferente da do servidor.
- [ ] Restauração testada, com data anotada. Backup nunca restaurado conta como **não verificado**.
- [ ] Guia base: https://cert.br/docs/ransomware/certbr-ransomware.pdf

## Fornecedores

Listar cada serviço externo: que dados recebe, que acesso tem, como revogar.
