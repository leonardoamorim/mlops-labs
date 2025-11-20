#!/bin/bash
# Script de entrypoint de produção.

echo "Iniciando a API de Análise de Imagens em modo de produção..."
uvicorn app.main:app --host 0.0.0.0 --port 8000
