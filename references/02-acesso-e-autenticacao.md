# Acesso e autenticação (OWASP A01 e A07)

- [ ] Toda rota exige autenticação, salvo lista pública explícita.
- [ ] A permissão é verificada no servidor, não só escondida na tela.
- [ ] Cada consulta filtra pelo dono ou pela empresa do registro (evita ler dado trocando o ID).
- [ ] Teste: usuário A tenta ler, alterar e apagar registro do usuário B.
- [ ] Senhas com Argon2id ou bcrypt. Nunca texto puro, MD5 ou SHA simples.
- [ ] Limite de tentativas no login e na recuperação de senha.
- [ ] Mensagem igual para "usuário não existe" e "senha errada".
- [ ] Cookie de sessão com HttpOnly, Secure e SameSite.
- [ ] Sessão expira e é invalidada no logout e na troca de senha.
- [ ] JWT: algoritmo fixo, validade curta, assinatura sempre conferida.
- [ ] Token de recuperação de uso único e curta validade.
- [ ] Proteção CSRF quando a sessão usa cookie.
- [ ] URL fornecida pelo usuário não alcança rede interna nem metadados da nuvem (SSRF).
- [ ] Usuário e administrador conseguem encerrar todas as sessões.
- [ ] Troca de e-mail, senha, chave ou pagamento pede a senha (ou passkey) de novo.
- [ ] Senha que aparece em vazamento conhecido é recusada.
- [ ] Passkey oferecida como opção; recuperação de conta não é mais fraca que o login.
