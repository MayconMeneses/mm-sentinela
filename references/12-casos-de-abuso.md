# Visão do atacante: casos de abuso

Somente sobre o sistema do próprio usuário, em ambiente local ou de teste, com dados de mentira.

Para **cada tela e rota**, escrever:

1. **Quem atacaria** e o que ganharia.
2. **Caso de abuso:** "como <atacante>, eu <ação indevida> para <ganho>".
3. **Caminho:** passos até o dano, em alto nível.
4. **Barreira:** onde o caminho é cortado (arquivo e linha).
5. **Teste de defesa:** falha sem a barreira e passa com ela.

Perguntas que acham a maioria:

- E se eu trocar o ID, o papel ou o preço que o navegador envia?
- E se eu repetir esta chamada mil vezes, ou duas ao mesmo tempo?
- E se eu pular uma etapa do fluxo (pagar, confirmar, aprovar)?
- E se o campo, arquivo ou URL vier malicioso?
- E se o serviço externo ou o webhook mentir ou chegar repetido?
