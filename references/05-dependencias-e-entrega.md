# Dependências e entrega (OWASP A03 e A08)

- [ ] Arquivo de travamento no Git e instalação por ele (`npm ci`, hashes no pip).
- [ ] Biblioteca nova: conferir nome exato, mantenedor, uso e idade da versão.
- [ ] Esperar alguns dias antes de adotar versão recém-publicada, salvo correção de segurança.
- [ ] Desativar scripts de instalação quando possível (`npm ci --ignore-scripts`).
- [ ] Auditoria de vulnerabilidades no CI (`npm audit`, `pip-audit`).
- [ ] GitHub Actions: `permissions` mínimas, actions fixadas por SHA.
- [ ] Não usar `pull_request_target` com código de fork.
- [ ] Preferir credencial temporária (OIDC) a token permanente no pipeline.
- [ ] Docker: imagem com versão fixa, usuário sem root, sem socket montado, sem segredo na imagem.
- [ ] Banco de dados sem porta exposta na internet.
- [ ] Espera mínima automática para versão nova (`min-release-age` no npm recente, `minimumReleaseAge` no pnpm); conferir se a versão instalada aceita.
- [ ] Ferramentas de segurança também com versão ou SHA fixos; elas já foram alvo de ataque.
- [ ] Opcional, se o usuário quiser: Semgrep para o código e um scanner de segredos no histórico.
- [ ] CI roda também uma vez por semana, para pegar falha descoberta depois.
