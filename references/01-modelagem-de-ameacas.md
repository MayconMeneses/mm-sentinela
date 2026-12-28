# Modelagem de ameaças

Responder antes de revisar código:

1. O que precisa ser protegido? (dados, dinheiro, contas, disponibilidade)
2. Por onde alguém entra? (rotas, formulários, upload, webhooks, painel, CI)
3. Quem pode fazer o quê? Montar a tabela papel x ação.
4. O que acontece se cada entrada receber algo malicioso?

## Etapas de um ataque e onde barrar

| Etapa | Barreira | Como comprovar |
| --- | --- | --- |
| Mapear o alvo | Só portas necessárias, sem versão nem erro detalhado, limite de requisições | Listar portas expostas; provocar erro e ler a resposta |
| Entrar | Validação, consultas parametrizadas, senha com hash forte, bloqueio de tentativas | Testes com entrada maliciosa e tentativas repetidas |
| Virar administrador | Permissão checada no servidor em toda rota | Chamar rota de admin com usuário comum e esperar 403 |
| Ir para outra máquina | Redes separadas, um segredo por serviço, contêiner sem root | Ler compose, Dockerfile e permissões |
| Passar despercebido | Logs e alertas fora do alcance da aplicação | Gerar um acesso negado e achar o registro |
