# Tests

Testes organizados por módulo, espelhando a estrutura de `src/`.

## Convenções

- Um arquivo de teste por módulo: `test_<modulo>.py`
- Use fixtures em `conftest.py` para mocks compartilhados
- Escreva o teste antes da implementação (TDD)
- Router e Guard têm cobertura obrigatória

## Estrutura esperada

```
tests/
├── conftest.py
├── test_webhook.py        # src/api/
├── test_processor.py      # src/processor/
├── test_router.py         # src/graph/agents/router
├── test_guard.py          # src/guard/
├── test_tools.py          # src/tools/
└── test_rag.py            # src/rag/
```

