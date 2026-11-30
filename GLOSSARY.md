# Glossário — WhatsApp AI Support

> Vocabulário canônico do projeto. Todo código, prompt e documentação deve usar estes termos.
> Atualizado pelo /grill-with-docs conforme o projeto evolui.

## Domínio de Negócio

| Termo | Definição |
|---|---|
| **Conversa** | Sequência de mensagens trocadas entre um usuário e o sistema via WhatsApp, identificada por `conversation_id`. |
| **Mensagem** | Unidade atômica de texto recebida ou enviada pelo webhook da Meta. |
| **Intent** | Classificação da intenção do usuário (ex.: `vendas`, `suporte`, `pedidos`, `fora_de_escopo`). |
| **Confidence** | Score 0–1 do Router indicando certeza da classificação. |
| **Handoff** | Transferência de contexto entre agentes ou para um atendente humano. |
| **Catálogo** | Base de dados de produtos disponíveis para consulta pelo agente de vendas. |
| **Pedido** | Registro de uma compra simulada, com status rastreável. |

## Componentes do Sistema

| Termo | Definição |
|---|---|
| **Router** | Agente LangGraph que classifica a intent e decide o próximo nó. Só classifica, nunca responde ao usuário. |
| **Guard** | Camada de validação da resposta final antes de enviar ao usuário (segurança, tom, escopo). |
| **RAG** | Retrieval-Augmented Generation — busca documentos no Qdrant para enriquecer respostas de suporte. |
| **Trace** | Registro de execução de um agente ou ferramenta no Langfuse (observabilidade). |
| **Estado** | Objeto LangGraph (`AgentState`) que carrega mensagens, intent, contexto e metadados ao longo do grafo. |
| **Ferramenta** | Função determinística chamada por um agente (ex.: buscar catálogo, consultar pedido, fazer busca RAG). |
| **Prompt** | Arquivo `.md` em `prompts/` que define o papel e as instruções de um agente. |

## Infraestrutura

| Termo | Definição |
|---|---|
| **Webhook** | Endpoint FastAPI que recebe eventos da Meta Platform (mensagens do WhatsApp). |
| **Idempotência** | Garantia de que a mesma mensagem processada duas vezes não gera efeito duplicado. |
| **Embedding** | Vetor numérico que representa semanticamente um texto, usado no Qdrant. |
| **Chunk** | Fragmento de documento após divisão para indexação no RAG. |

