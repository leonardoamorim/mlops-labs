#!/bin/bash

# Script de entrypoint de desenvolvimento
# Este script é usado ao executar o contêiner Docker em um ambiente de desenvolvimento.
# Seu principal objetivo é iniciar a aplicação FastAPI com auto-reload ativado,
# para que as alterações no código sejam aplicadas automaticamente sem reiniciar o contêiner.

echo -e "\033[32m--------------------------------------\033[0m"
echo -e "\e[0;35mIniciando o App do Laboratório FastAPI em Modo de Desenvolvimento (com auto-reload)\e[0m"
echo -e "\033[32m--------------------------------------\033[0m"

# Inicia o servidor de desenvolvimento Uvicorn.
# `app.main:app` diz ao Uvicorn para procurar um objeto chamado `app` no arquivo `main.py`
# dentro do diretório `app` (que deve estar no PYTHONPATH).
# `--host 0.0.0.0` torna o servidor acessível de fora do contêiner.
# `--port 8000` especifica a porta em que o servidor irá escutar.
# `--reload` ativa o auto-reload, o Uvicorn observa as alterações nos arquivos e reinicia.
# `--reload-dir /app/app` diz ao uvicorn para observar o diretório /app/app por mudanças.
# Isso é importante porque o padrão pode observar apenas o diretório de trabalho atual
# de onde o uvicorn é lançado, que pode não ser onde o código está se o PYTHONPATH for usado.
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir /app/app
