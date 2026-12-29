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

## Riscos de agentes (OWASP Agentic 2026)

- [ ] Objetivo não muda por texto lido de fora (sequestro de objetivo).
- [ ] Ferramenta usada só para o fim previsto, com parâmetros validados.
- [ ] Agente sem credencial de pessoa; acesso curto e próprio.
- [ ] Componentes, MCPs e skills de terceiros revisados antes de instalar.
- [ ] Código gerado não é executado fora de ambiente isolado.
- [ ] Memória e diário não aceitam instrução vinda de conteúdo externo.
- [ ] Mensagem entre agentes é informação, não autorização.
- [ ] Erro de um agente não se espalha: conferir antes de usar a saída.
- [ ] Aprovação humana mostra a ação real, não só o resumo do agente.
- [ ] Há como parar o agente e ver o que ele fez.
