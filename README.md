# WhatsApp AI Support

Sistema multiagentes de atendimento via WhatsApp — projeto de portfólio/demo para entrevista.

## Arquitetura

```
WhatsApp → Webhook (FastAPI) → Processor → LangGraph
                                               ├── Router (classifica intent)
                                               ├── Agente Vendas  → Catálogo
                                               ├── Agente Suporte → RAG (Qdrant)
                                               ├── Agente Pedidos → Order API
                                               └── Guard → Resposta → WhatsApp
```

## Stack

| Camada | Tecnologia |
|---|---|
| API / Webhook | FastAPI |
| Orquestração de agentes | LangGraph |
| LLMs | Gemini API (principal), Claude (alternativo) |
| Busca semântica | Qdrant |
| Banco de dados | PostgreSQL (prod) / SQLite (dev) |
| Observabilidade | Langfuse |
| Testes | Pytest |
| Containers | Docker Compose |

## Como desenvolver

### 1. Pré-requisitos

- Python 3.12+
- Git

### 2. Criar o ambiente virtual

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

### 3. Instalar dependências

```bash
# Núcleo + ferramentas de desenvolvimento (lint, testes)
pip install -e ".[dev]"

# Para trabalhar com agentes também:
pip install -e ".[dev,agents]"

# Instalação completa:
pip install -e ".[dev,agents,rag,observability,db]"
```

> **Por que `-e`?** Instalação editável — o Python lê o código direto de `src/`.
> Qualquer edição num arquivo é refletida imediatamente, sem reinstalar.

### 4. Configurar variáveis de ambiente

```bash
cp .env.example .env
# Edite .env com seus tokens reais
```

### 5. Rodar os testes

```bash
# Testes unitários (sem LLM, sem banco, sem Docker)
pytest tests/unit -v

# Todos os testes
pytest
```

### 6. Lint

```bash
ruff check .
```

### 7. Iniciar o servidor localmente

```bash
uvicorn support_ai.main:app --reload
```

Acesse: http://localhost:8000/health

### 8. Subir serviços de infraestrutura

```bash
docker compose up -d   # Qdrant, PostgreSQL, Langfuse
```

## Estrutura de pastas

```
whatsapp-ai-support/
├── src/support_ai/       # Código da aplicação
│   ├── api/              # Webhook e rotas FastAPI
│   ├── graph/            # LangGraph (agentes)
│   ├── tools/            # Ferramentas dos agentes
│   ├── rag/              # Busca semântica (Qdrant)
│   ├── guard/            # Validação de resposta
│   ├── llm/              # Abstração de modelos
│   ├── observability/    # Langfuse
│   ├── db/               # Modelos e persistência
│   ├── config.py         # Settings (pydantic-settings)
│   └── main.py           # Entrada FastAPI
├── tests/unit/           # Testes sem dependências externas
├── prompts/              # Prompts dos agentes (arquivos .md)
├── docs/adr/             # Decisões de arquitetura
├── data/                 # Catálogo, pedidos mock, base RAG
├── evals/                # Avaliação com LLM-as-a-Judge
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── GLOSSARY.md
```

## Documentação

- [GLOSSARY.md](GLOSSARY.md) — vocabulário canônico
- [docs/spec.md](docs/spec.md) — especificação do sistema
- [docs/adr/](docs/adr/) — decisões de arquitetura
- [docs/aprendizado/](docs/aprendizado/) — notas de estudo por etapa
