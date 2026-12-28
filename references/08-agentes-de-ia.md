# Agentes de IA (OWASP LLM 2026)

Partir do princípio de que o modelo vai errar ou ser enganado.

- [ ] Autorização feita fora do modelo, com a identidade do usuário.
- [ ] Ferramentas e permissões só as da tarefa (agência excessiva).
- [ ] Ação de alto impacto ou irreversível pede aprovação humana.
- [ ] Saída do modelo é validada antes de ir para banco, shell, navegador ou requisição.
- [ ] Nada de segredo em prompt; assumir que o contexto pode ser descoberto.
- [ ] Busca (RAG) filtra permissão antes de entregar o documento ao modelo.
- [ ] Limite de tokens, custo, passos e tempo.
- [ ] Conteúdo externo marcado como não confiável; filtro de prompt não é defesa suficiente.
- [ ] Servidores MCP e modelos de origem conhecida.
- [ ] Quem propõe a ação não é quem aprova sua segurança.
