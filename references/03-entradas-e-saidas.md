# Entradas e saídas (OWASP A05 e A10)

- [ ] Validar tipo, tamanho e formato no servidor, por lista do que é permitido.
- [ ] Banco sempre com consulta parametrizada ou ORM. Nunca concatenar texto em SQL.
- [ ] Não passar texto do usuário para shell, `eval` ou montagem de caminho.
- [ ] HTML escapado; evitar `innerHTML` e `dangerouslySetInnerHTML` com dado externo.
- [ ] Upload: limite de tamanho, checar o conteúdo, renomear, guardar fora da pasta pública.
- [ ] Atualização aceita só os campos previstos (não repassar o corpo inteiro ao banco).
- [ ] Webhooks com assinatura conferida e proteção contra repetição.
- [ ] Erro falha fechado: se a checagem quebrar, o acesso é negado.
- [ ] Usuário vê mensagem genérica; detalhe vai só para o log.
