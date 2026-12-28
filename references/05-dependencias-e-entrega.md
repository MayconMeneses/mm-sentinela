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
