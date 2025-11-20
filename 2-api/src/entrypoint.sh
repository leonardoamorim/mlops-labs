#!/bin/bash

# Script de entrypoint de produção
# Este script é usado para iniciar a aplicação em um ambiente semelhante ao de produção.
# Ele normalmente executa o servidor da aplicação sem recursos de desenvolvimento como auto-reload.

echo -e "\033[32m--------------------------------------\033[0m"
echo -e "\e[0;35mIniciando o App do Laboratório FastAPI em Modo de Produção\e[0m"
echo -e "\033[32m--------------------------------------\033[0m"

# Inicia o servidor de produção Uvicorn.
# `app.main:app` especifica a instância da aplicação: objeto `app` em `app/main.py`.
# `--host 0.0.0.0` faz o servidor escutar em todas as interfaces de rede disponíveis.
# `--port 8000` é a porta em que a aplicação será servida.
# Nota: Sem a flag `--reload` aqui, pois é para produção.
# O número de workers pode ser configurado aqui para cargas de produção, ex: --workers 4
uvicorn app.main:app --host 0.0.0.0 --port 8000
