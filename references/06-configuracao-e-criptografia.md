# Configuração e criptografia (OWASP A02, A04 e A09)

- [ ] HTTPS em tudo, com HSTS.
- [ ] Cabeçalhos: Content-Security-Policy, X-Content-Type-Options, Referrer-Policy, proteção de frame.
- [ ] CORS com origens específicas; nunca `*` junto de credenciais.
- [ ] Debug desligado em produção; sem senha padrão.
- [ ] Algoritmos prontos de bibliotecas conhecidas; nada de criptografia própria.
- [ ] Números aleatórios seguros para tokens (`secrets`, `crypto.randomBytes`).
- [ ] Logs de login, falha de acesso e ação de administrador, com data e quem fez.
- [ ] Alerta para muitas falhas seguidas.
- [ ] Backup criptografado, separado do servidor, com restauração testada.
