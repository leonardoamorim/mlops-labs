# Usamos um build multi-stage para otimizar a imagem final.
# Este é o estágio de produção.
FROM python:3.11-slim as main

# Instala o 'uv', um instalador de pacotes rápido.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Define o diretório de trabalho e o PYTHONPATH
WORKDIR /app
ENV PYTHONPATH=/app

# Copia e instala as dependências de produção. Este passo aproveita o cache do Docker.
COPY ./requirements.txt /app/requirements.txt
RUN uv pip install --no-cache-dir --system -r /app/requirements.txt

# Copia o código da aplicação e o entrypoint.
COPY ./app /app/app
COPY ./entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Expõe a porta que a aplicação usará.
EXPOSE 8000

# Comando padrão para iniciar a aplicação.
CMD ["sh", "/app/entrypoint.sh"]

# --- Estágio de Desenvolvimento ---
# Este estágio é usado para desenvolvimento local com live-reloading.
FROM main as dev

# Copia e instala dependências de desenvolvimento.
COPY ./requirements-dev.txt /app/requirements-dev.txt
RUN uv pip install --no-cache-dir --system -r /app/requirements-dev.txt

# Copia o entrypoint de desenvolvimento.
COPY ./entrypoint.dev.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# O comando aqui inicia o servidor com --reload.
CMD ["sh", "/app/entrypoint.sh"]
