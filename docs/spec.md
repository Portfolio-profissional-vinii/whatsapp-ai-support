# Especificação — WhatsApp AI Support

> Status: rascunho inicial | Última atualização: 2026-11-28

## Visão Geral

Sistema de atendimento via WhatsApp com múltiplos agentes especializados, orquestrados por LangGraph. O usuário envia mensagens pelo WhatsApp; o sistema classifica a intenção, aciona o agente correto e retorna uma resposta validada pelo Guard.

## Fluxo Principal

1. Meta Platform envia evento de mensagem ao webhook (`POST /webhook`)
2. O Processor verifica idempotência e enfileira a mensagem
3. O LangGraph é invocado com o estado inicial
4. O Router classifica a intent e confidence
5. O agente especializado executa (com ferramentas se necessário)
6. O Guard valida a resposta
7. A API envia a resposta ao usuário via WhatsApp

## Intents Suportadas

| Intent | Agente | Ferramentas |
|---|---|---|
| `vendas` | Agente Vendas | `buscar_catalogo`, `criar_pedido` |
| `suporte` | Agente Suporte | `buscar_rag`, `buscar_pedido` |
| `pedidos` | Agente Pedidos | `buscar_pedido`, `atualizar_status` |
| `fora_de_escopo` | — | — (Guard rejeita educadamente) |

## Endpoints da API

| Método | Path | Descrição |
|---|---|---|
| `GET` | `/webhook` | Verificação do webhook pela Meta |
| `POST` | `/webhook` | Receber eventos de mensagem |
| `GET` | `/health` | Health check |

## Requisitos Não-Funcionais

- Idempotência: processar a mesma mensagem duas vezes não gera resposta duplicada
- Observabilidade: cada nó do grafo gera trace no Langfuse
- Modelos trocáveis: a camada `src/llm/` abstrai Gemini e Claude
- Testes: Router e Guard têm cobertura de testes obrigatória

## TODO

- [ ] Definir schema do `AgentState`
- [ ] Especificar formato dos eventos da Meta
- [ ] Definir política do Guard (critérios de rejeição)
- [ ] Especificar estrutura dos chunks do RAG

