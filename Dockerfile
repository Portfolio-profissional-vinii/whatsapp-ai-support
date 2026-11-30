# Dockerfile — imagem de produção mínima
#
# Diferença entre `pip install -e .` e `pip install .`:
#   -e (editable/desenvolvimento): o Python lê o código direto de src/ no disco.
#      Qualquer edição no arquivo é imediatamente refletida sem reinstalar.
#      Usado no desenvolvimento local.
#   sem -e (normal/produção): o pip copia o código para site-packages dentro
#      do ambiente. O disco de origem pode ser removido. Usado no Docker e CI
#      de produção — a imagem não depende do diretório original.

FROM python:3.12-slim

# Boa prática: não rodar como root em produção
RUN useradd --create-home appuser
WORKDIR /home/appuser/app

# Copiar só o necessário para o pip instalar (aproveitamos o cache do Docker:
# se pyproject.toml não mudar, essa camada não é reconstruída)
COPY pyproject.toml .

# Copiar o código fonte
COPY src/ src/

# Instalar apenas o núcleo (sem extras agents, rag, db, observability)
RUN pip install --no-cache-dir .

USER appuser

EXPOSE 8000

CMD ["uvicorn", "support_ai.main:app", "--host", "0.0.0.0", "--port", "8000"]
