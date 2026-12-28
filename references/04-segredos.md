# Segredos

- [ ] Nenhuma chave, senha ou token no código, no front-end ou no histórico do Git.
- [ ] `.env` no `.gitignore`; existe `.env.example` sem valores.
- [ ] Um segredo por ambiente e por serviço, com o menor acesso possível.
- [ ] Logs não registram cabeçalho de autorização, senha ou token.
- [ ] Proteção de push e varredura de segredos ativas no GitHub.

## Se um segredo vazou

1. Revogar e gerar outro no provedor. Apagar o arquivo não resolve: ele continua no histórico.
2. Conferir no provedor se houve uso indevido.
3. Atualizar o ambiente com o novo valor.
4. Registrar o que aconteceu no relatório.
