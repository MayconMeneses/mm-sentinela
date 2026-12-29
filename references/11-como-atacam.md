# Como atacam e onde bloquear

Usar na modelagem: para cada linha que existir no projeto, apontar a barreira e a prova. Quem depende de pessoa ou
hospedagem entra no relatório como **fora do alcance do código**.

| Como atacam | Onde bloquear | Quem garante | Prova |
| --- | --- | --- | --- |
| Falha conhecida sem correção | Auditoria de dependências e servidor, com prazo | CI | Resultado da auditoria |
| Senha vazada ou testada em massa | Passkey ou 2FA, limite de tentativas, recusar senha vazada | Código | Teste de tentativas repetidas |
| Cookie de sessão roubado (passa pelo 2FA) | Sessão curta, encerrar todas, pedir senha em ação sensível | Código | Teste de sessão revogada |
| Programa ladrão no computador | Nada pirata, segredos fora do navegador, trocar chaves | Pessoa | Orientação dada |
| Banco, pasta ou `.env` expostos | Privado por padrão, regras por linha, teste de fora | Configuração | `exposicao.py`, `scan.py` |
| Trocar o ID ou abusar da regra de negócio | Permissão por dono, casos de abuso | Código | Teste com dois usuários |
| Robôs e sobrecarga | Limite de requisições, proteção de borda (WAF) | Hospedagem | Configuração mostrada |
| Fornecedor ou biblioteca comprometidos | Inventário, versão travada, espera antes de atualizar | Skill e pessoa | Arquivo de trava e lista |
| Ransomware | Cópia offline ou imutável, restauração testada | Servidor | Data do último teste |
| Golpe por WhatsApp, e-mail ou ligação | Confirmar por outro canal; SPF, DKIM, DMARC | Pessoa e DNS | Registros DNS |
| Invasão não percebida | Logs fora do servidor, alerta de arquivo alterado, iscas | Servidor | Alerta disparado num teste |

## Prazos sugeridos para corrigir (o desenvolvedor decide)

| Situação | Prazo |
| --- | --- |
| Falha já explorada por atacantes (catálogo CISA KEV) | 3 dias |
| Crítica | 7 dias |
| Alta | 30 dias |

Catálogo: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
