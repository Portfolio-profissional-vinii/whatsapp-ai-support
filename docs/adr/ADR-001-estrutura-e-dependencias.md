# ADR-001 — Estrutura de pacotes, dependências e CI

**Data:** 2026-11-30
**Status:** aceito

## Contexto

O projeto precisa de um primeiro commit com CI verde antes de implementar qualquer agente, banco de dados ou integração com LLM. As decisões de estrutura tomadas agora afetam como o Python resolve imports, quanto tempo o CI demora e como o Dockerfile é construído.

## Decisões

### 1. Layout `src/support_ai/` em vez de `src/` diretamente

**Decisão:** todo código do projeto fica em `src/support_ai/`, e o `pyproject.toml` aponta `[tool.setuptools.packages.find] where = ["src"]`.

**Por quê:** o *src layout* resolve um problema de colisão de nomes. Se os módulos ficassem diretamente em `src/api/`, `src/graph/` etc., um simples `import api` poderia encontrar uma biblioteca chamada `api` instalada no sistema em vez do código do projeto — comportamento imprevisível. Com `support_ai` como pacote intermediário, todo import é `from support_ai.api import ...`, inequívoco. Esse padrão é recomendado pela [PyPA](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/).

> **Pergunta de entrevista:** "Por que você usou src layout?" → "Para evitar colisão de nomes com pacotes instalados e tornar os imports explícitos."

---

### 2. Dependências opcionais por extra

**Decisão:** o `pyproject.toml` tem um núcleo mínimo (`fastapi`, `uvicorn`, `pydantic`, `pydantic-settings`, `httpx`) e extras opcionais: `agents`, `rag`, `observability`, `db`, `dev`.

**Por quê instalar um mínimo muito alto é ruim:** se o mínimo exigido for `langgraph>=1.2`, qualquer pessoa que queira apenas rodar o servidor sem agentes precisa baixar LangGraph, LangChain e Anthropic — centenas de MB desnecessários. No CI, isso significa minutos a mais por execução. Num Dockerfile de produção, aumenta a superfície de vulnerabilidade.

**Por que o CI instala só `.[dev]`:** os testes unitários desta fase não chamam nenhum LLM. Instalar `agents` ou `observability` só atrasaria o CI sem benefício. Quando os agentes forem implementados, um job separado (ou um step adicional) instalará `.[agents]`.

> **Pergunta de entrevista:** "Por que você separou as dependências em extras?" → "Para que o CI e o Docker de produção instalem só o necessário, reduzindo tempo de build e superfície de ataque."

---

### 3. Remoção do `python-dotenv`

**Decisão:** `python-dotenv` foi removido do `pyproject.toml`.

**Por quê:** `pydantic-settings` já lê arquivos `.env` nativamente via `model_config = SettingsConfigDict(env_file=".env")`. Manter `python-dotenv` seria duplicidade — duas bibliotecas fazendo a mesma coisa aumentam a complexidade sem ganho.

---

### 4. Python 3.12 como versão única

**Decisão:** `requires-python = ">=3.12"` no `pyproject.toml`, `python:3.12-slim` no Dockerfile, `python-version: "3.12"` no CI.

**Por quê:** uma única fonte de verdade evita discrepâncias. Python 3.12 trouxe melhorias de performance significativas (~25% mais rápido que 3.10) e suporte a type hints mais expressivos. É LTS até 2028.

---

### 5. CI com gatilho filtrado (push em `main` + `pull_request` para `main`)

**Decisão:** o workflow dispara em `push: branches: [main]` e `pull_request: branches: [main]`.

**Por quê não `push` em qualquer branch:** um PR aberto geraria dois disparos — um pelo push do commit na branch de feature e outro pelo evento `pull_request`. Isso desperdiça minutos de CI e polui o histórico de execuções. Com o filtro, cada evento dispara exatamente uma vez.

---

### 6. `pip install -e .` (editável) vs `pip install .` (normal)

| | Editável (`-e`) | Normal |
|---|---|---|
| **Uso** | Desenvolvimento local | Docker, CI de produção |
| **Como funciona** | Python lê o código direto de `src/` | pip copia para `site-packages` |
| **Vantagem** | Editar um arquivo reflete imediatamente | Imagem não depende do diretório original |

O Dockerfile usa `pip install .` (sem `-e`) porque a imagem deve ser autossuficiente.

---

### 7. Arquivo de trava de versões — melhoria futura

**Decisão atual:** sem lockfile. O CI usa apenas os mínimos do `pyproject.toml`.

**Por que um lockfile faz sentido:** um `uv.lock` ou `requirements.txt` gerado por `pip freeze` congela versões exatas de *todas* as dependências transitivas. Isso garante que o CI de hoje e o CI de daqui a seis meses instalem exatamente os mesmos pacotes.

**Por que não criamos agora:** um lockfile só tem valor se for commitado **e** usado pelo CI (`uv sync` ou `pip install -r requirements.lock`). Criar o arquivo sem integrar ao CI dá uma falsa sensação de segurança. A melhoria será feita quando migrarmos o CI para `uv`.

> **Pergunta de entrevista:** "Qual a diferença entre `requirements.txt`, um lockfile e extras opcionais?" → "Requirements.txt lista o que você quer; um lockfile congela versões exatas de tudo (incluindo transitivas); extras opcionais deixam o instalador escolher o subconjunto certo para cada ambiente."

## Consequências

**Positivas:**
- CI roda em ~30–60 s (sem baixar LangGraph, Qdrant, Langfuse)
- Imports inequívocos via `support_ai.*`
- Dockerfile de produção mínimo e sem secrets

**Negativas / trade-offs:**
- Instalar o projeto completo exige `pip install -e ".[agents,rag,observability,db,dev]"` — mais verboso
- Sem lockfile, uma versão futura de uma dependência pode quebrar o CI (mitigado pelos mínimos declarados)
