# ADR-002 — Webhook POST, validação HMAC e idempotência em memória

**Data:** 2026-12-03
**Status:** aceito

## Contexto

Com o endpoint de verificação (`GET /webhook`) funcionando e o CI verde, precisamos receber mensagens reais enviadas pelo WhatsApp (`POST /webhook`). A Meta Platform exige segurança na origem do payload, envia eventos que não são mensagens de texto (como confirmações de leitura) e pode entregar o mesmo evento mais de uma vez (*at-least-once delivery*).

## Decisões

### 1. Validação de assinatura com HMAC-SHA256 sobre os bytes brutos (`raw_body`)

**Decisão:** validar o header `X-Hub-Signature-256` usando `await request.body()` (antes de fazer parse do JSON) e `hmac.compare_digest`, com comportamento *fail-closed* (retorna `403` se `META_APP_SECRET` estiver vazio ou se o header faltar).

**Por quê:** a Meta calcula o HMAC exatamente sobre os bytes recebidos na requisição. Se fizéssemos parse e re-serialização com `json.dumps()`, espaços ou ordenação de chaves poderiam mudar e quebrar a assinatura válida. Além disso, `hmac.compare_digest` evita *timing attacks* (ataques que medem o tempo de comparação caractere a caractere).

> **Pergunta de entrevista:** "Por que você lê os bytes brutos antes de validar a assinatura do webhook?" → "Porque qualquer alteração de formatação ao re-serializar o JSON invalida o HMAC calculado pelo remetente."

---

### 2. Retornar `200 OK` para eventos de status e mensagens não-texto

**Decisão:** eventos com `statuses` ou mensagens com `type != "text"` retornam `200 OK` com `processed: 0`.

**Por quê:** se o webhook retornar erro (`4xx`/`5xx`) para notificações que não interessam ao fluxo (ex.: "mensagem lida"), a Meta interpreta como falha no servidor e continua reenviando o mesmo evento em retentativas automáticas.

---

### 3. Idempotência inicial em memória com limite (`OrderedDict` FIFO)

**Decisão:** o `MessageProcessor` mantém até `max_seen = 10_000` IDs de mensagem em um `OrderedDict`, descartando o mais antigo quando atinge o limite.

**Por quê:** mantém o Marco 2 sem dependências externas (sem Redis ou PostgreSQL ainda), mantendo o CI rápido e isolado, ao mesmo tempo em que evita vazamento de memória (*unbounded growth*). Quando o banco for adicionado, a interface `MessageProcessor.process()` continua a mesma, trocando apenas o armazenamento interno.

---

### 4. Injeção de dependência com `Depends(get_processor)`

**Decisão:** `receive_webhook` recebe `MessageProcessor` via `Depends(get_processor)`.

**Por quê:** permite usar `app.dependency_overrides` nos testes unitários para injetar uma instância limpa a cada teste, sem estado vazando de um teste para outro.
