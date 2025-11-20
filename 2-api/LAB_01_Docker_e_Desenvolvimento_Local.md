# Guia do Laboratório: Parte 1 - Desenvolvimento Local com Docker

**Pré-requisitos:** Conclusão do laboratório `0-docker`.

Este documento é a primeira parte do nosso guia para o laboratório de CI/CD. Partindo dos conceitos aprendidos no laboratório de Docker, vamos aplicar esse conhecimento para containerizar uma aplicação web Python e configurar um ambiente de desenvolvimento local eficiente.

## Parte 1: Configurando o Ambiente de Desenvolvimento

**Objetivo:** Aplicar os conhecimentos de Docker para containerizar uma aplicação web Python e configurar um ambiente de desenvolvimento local com live-reloading.


### Tarefa 1.1: Explore a Aplicação e a Configuração do Docker

Vamos começar entendendo os arquivos principais que definem nossa aplicação e seu ambiente containerizado.

- **`pyproject.toml`**: Este é o padrão moderno para configuração de projetos Python.
  - **O que faz:** Define metadados do projeto (como `name`, `version`) e, mais importante, lista os pacotes Python que nossa aplicação precisa para rodar em `[project.dependencies]`. É o equivalente a um arquivo `requirements.txt`.
  - **Por que é importante:** Ao construir nossa imagem Docker, usaremos este arquivo para instalar as dependências exatas dentro do contêiner, garantindo um ambiente reprodutível.

- **`app/main.py`**: Este é o coração da nossa aplicação FastAPI.
  - **O que faz:** Cria uma instância `app` do FastAPI, define um único endpoint web (`@app.get("/")`) que serve uma página HTML e configura como arquivos estáticos (CSS) e templates são servidos.
  - **Por que é importante:** Este é o código Python que será executado dentro do nosso contêiner.

- **`Dockerfile`**: A receita para nossa imagem. Este arquivo utiliza uma técnica de **build multi-stage**, com um estágio `main` para produção e um `dev` para desenvolvimento. O próprio arquivo contém comentários detalhados explicando cada passo. Para este laboratório, focaremos no estágio `dev`.

- **`infra/docker-compose.yml`**: O nosso orquestrador de desenvolvimento local. Com base no que foi introduzido na Parte 4 do laboratório de Docker, este arquivo define nosso serviço `api` e automatiza sua execução. As seções mais importantes são:
    - `build`: Instrui o Compose a construir a imagem a partir do nosso `Dockerfile`, especificando o `target: dev`.
    - `ports`: Mapeia a porta 8000 do host para a porta 8000 do contêiner.
    - `volumes`: Monta nosso código-fonte local (`../app`) em `/app/app` no contêiner, permitindo o live-reloading (conceito de _bind mount_).
    - `env_file`: Carrega variáveis de ambiente do arquivo `.env.dev`.

---

### Tarefa 1.2: Execute a Aplicação com Docker Compose

Agora, vamos dar vida a tudo isso. Este único comando irá construir a imagem (se for a primeira vez ou se o Dockerfile/dependências mudaram) e iniciar o contêiner conforme definido no nosso `docker-compose.yml`.

1.  **Navegue para o diretório correto:**
    Abra seu terminal e mude para o diretório `2-api/src/infra`, onde o arquivo `docker-compose.yml` está localizado.
    ```bash
    cd 2-api/src/infra
    ```

2.  **Construa e execute o contêiner:**
    ```bash
    docker-compose up --build
    ```
    - `docker-compose up`: O comando principal para iniciar os serviços definidos no arquivo YAML.
    - `--build`: Força o Docker Compose a construir a imagem a partir do `Dockerfile` antes de iniciar o serviço.

3.  **Verifique se a aplicação está rodando:**
    Abra seu navegador e acesse `http://localhost:8000`. Você deve ver a nossa página de boas-vindas do laboratório.

4.  **Teste o recurso de live-reload:**
    É aqui que a mágica do mapeamento de `volumes` no `docker-compose.yml` brilha.
    - Abra o arquivo `2-api/src/app/templates/index.html` no seu editor de código.
    - Altere o texto dentro da tag `<h1>` para algo novo, como "Olá do meu contêiner com Live-Reload!".
    - Salve o arquivo.
    - Volte para o seu navegador e atualize a página. O novo texto deve aparecer instantaneamente, sem que você precise reconstruir ou reiniciar o contêiner. O servidor `uvicorn` rodando dentro do contêiner detectou a mudança no arquivo e recarregou automaticamente.

5.  **Pare a aplicação:**
    - Volte para o terminal onde o Docker Compose está rodando.
    - Pressione `Ctrl+C` para parar os serviços em execução.
    - Para limpar e remover o contêiner e a rede criados pelo Docker Compose, execute:
      ```bash
      docker-compose down
      ```

Parabéns! Você concluiu a primeira parte do laboratório e agora tem um ambiente de desenvolvimento local totalmente funcional e containerizado. Prossiga para o próximo guia para construir nosso pipeline de CI.
