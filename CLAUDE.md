# WhatsApp AI Support

Sistema multiagentes de atendimento via WhatsApp (demo para entrevista).

## Stack
Python, FastAPI, LangGraph, Gemini API, Qdrant, PostgreSQL/SQLite, Langfuse, Pytest.

## Regras
- Agentes = responsabilidades; ferramentas = ações determinísticas; modelos = trocáveis via camada de abstração em `src/llm/`.
- Router só classifica (saída estruturada com intent e confidence); nunca responde.
- Todo agente e ferramenta deve gerar trace no Langfuse.
- Escreva o teste antes (Pytest). Nada sem teste no Router e no Guard.
- Prompts dos agentes ficam em `prompts/`, não no código.
- Siga o vocabulário de GLOSSARY.md.
- Antes de implementar algo novo, explique em 3 a 5 linhas o que vai fazer e por quê (o dono do projeto está aprendendo).

## Comandos
- Testes: `pytest`
- API local: `uvicorn src.api.main:app --reload`
- Serviços: `docker compose up -d`