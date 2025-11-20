# Dockerfile Explicado: Um Build Multi-Stage para Desenvolvimento e Produção
#
# Este Dockerfile usa um recurso poderoso chamado "multi-stage builds". Isso nos permite
# definir múltiplos processos de build em um único arquivo. Usamos um estágio para produção
# (`main`) e outro para desenvolvimento (`dev`). Isso cria imagens de produção otimizadas,
# pequenas e seguras, ao mesmo tempo que oferece um ambiente de desenvolvimento rico em recursos.

# ======================================================================================
# Estágio 1: 'main' - O Build de Produção
# Objetivo: Criar uma imagem enxuta, otimizada e segura para implantação.
# ======================================================================================
FROM python:3.11.5 as main

# --- Por que esta imagem base?
# Usamos uma versão específica do Python (`3.11.5`) em vez de `latest` para garantir que nossos builds
# sejam reproduzíveis e não quebrem inesperadamente. 'as main' nomeia este estágio.

# --- Gerenciamento de Dependências com `uv`
# Usamos `uv`, um instalador de pacotes muito rápido da Astral. O comando `COPY --from`
# é um recurso de build multi-stage que nos permite copiar arquivos de outra imagem sem
# herdar todo o seu conteúdo. Isso mantém nossa imagem limpa.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# --- Configurando o Ambiente da Aplicação
# `WORKDIR /app` define o diretório padrão para todos os comandos subsequentes. Isso ajuda
# a manter nossos caminhos de arquivo organizados e previsíveis.
WORKDIR /app
# `ENV PYTHONPATH=/app` diz ao Python para procurar módulos no diretório `/app`. Isso é
# crucial porque nosso código-fonte estará em `/app/app`, e isso garante que o Python encontre `app.main`.
ENV PYTHONPATH=/app

# --- Cache e Instalação de Dependências
# Esta é uma otimização chave. Copiamos o `pyproject.toml` primeiro e instalamos as dependências
# *antes* de copiar o código da nossa aplicação. Como as dependências mudam com menos frequência
# que nosso código, o Docker pode reutilizar a camada de cache deste comando `RUN` em builds
# subsequentes, tornando-os muito mais rápidos.
COPY ./pyproject.toml /app/pyproject.toml
RUN uv pip install --no-cache-dir -r /app/pyproject.toml --system

# --- Copiando o Código da Aplicação e o Entrypoint
# Agora copiamos o código da nossa aplicação. Se apenas esses arquivos mudarem, o Docker só precisa
# executar novamente este passo e os que se seguem.
COPY ./app /app/app
# O script de entrypoint é o comando que inicia nossa aplicação.
COPY ./entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh # Torna-o executável.

# --- Porta e Comando
# `EXPOSE 8000` documenta que nossa aplicação ouvirá na porta 8000. Isso não
# publica a porta; isso é feito com `docker run -p`.
EXPOSE 8000
# `CMD` especifica o comando padrão a ser executado quando o contêiner iniciar. Aqui, ele
# executa nosso script de entrypoint de produção.
CMD ["sh", "/app/entrypoint.sh"]

# ======================================================================================
# Estágio 2: 'dev' - O Build de Desenvolvimento
# Objetivo: Criar uma imagem para desenvolvimento local com ferramentas como live-reloading.
# ======================================================================================
FROM python:3.11.5 as dev

# --- Explicando o estágio 'dev'
# Este estágio é especificamente para desenvolvimento local. Podemos construí-lo usando a
# flag `--target dev` no `docker build` ou no Docker Compose. Ele inclui a mesma
# configuração base, mas é configurado para executar um servidor de desenvolvimento.

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app
ENV PYTHONPATH=/app

# --- Instalando Dependências
# Para desenvolvimento, podemos instalar ferramentas adicionais (como linters ou executores de teste)
# criando um grupo "optional-dependencies" no `pyproject.toml`.
COPY ./pyproject.toml /app/pyproject.toml
RUN uv pip install --no-cache-dir -r /app/pyproject.toml --system

# --- Copiando Código
# Em um build de desenvolvimento típico, ainda copiamos o código para garantir que a imagem possa ser executada por si só.
# No entanto, para o live-reloading, o Docker Compose montará nosso código local sobre este
# diretório em tempo de execução.
COPY ./app /app/app

# --- Entrypoint de Desenvolvimento
# Copiamos um script de entrypoint diferente (`entrypoint.dev.sh`) que é projetado para iniciar
# o servidor com live-reloading ativado.
COPY ./entrypoint.dev.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

EXPOSE 8000

# O `CMD` aqui executa o script de entrypoint de desenvolvimento.
CMD ["sh", "/app/entrypoint.sh"]
