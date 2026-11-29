FROM python:3.12-slim

WORKDIR /app
RUN mkdir -p /data && chown 65532:65532 /data
COPY agentos.py agentos_web.py agentos_knowledge.py agentos_learning.py agentos_dataset.py ./

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGENTOS_DATABASE=/data/agentos.sqlite3 \
    AGENTOS_BIND_HOST=0.0.0.0 \
    AGENTOS_OLLAMA_URL=http://host.docker.internal:11434

USER 65532:65532
CMD ["python", "agentos_web.py"]
