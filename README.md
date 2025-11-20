# MLOps - Repositório de Laboratórios

Bem-vindo ao repositório oficial dos laboratórios do grupo de estudos MLOps. Este repositório contém uma série de tutoriais práticos projetados para guiá-lo através de conceitos e ferramentas essenciais de MLOps, desde tecnologias fundamentais como Docker até a construção de pipelines de CI/CD completos para aplicações de machine learning.

## Estrutura do Repositório

Este repositório está organizado em laboratórios distintos, cada um localizado em seu próprio diretório numerado:

- `0-docker/`: **Fundamentos de Docker.** Uma introdução abrangente de quatro partes ao Docker. Comece aqui se você é novo em contêineres. Você aprenderá sobre a arquitetura do Docker, construção de imagens com Dockerfiles, gerenciamento de dados persistentes com volumes e redes.

- `1-dvc/`: **Versionamento de Dados e Modelos com DVC.** Uma introdução ao Controle de Versão de Dados. Aprenda a rastrear grandes conjuntos de dados e modelos de ML junto com o código e a criar pipelines de dados reprodutíveis.

- `2-api/`: **CI/CD com FastAPI.** Este laboratório se baseia nos conceitos de Docker para containerizar uma aplicação Python FastAPI e construir um pipeline completo de CI/CD usando GitHub Actions para implantá-la na nuvem.

- `3-agents/`: **API Inteligente com LLMs.** Aplique seu conhecimento de FastAPI e Docker para construir uma aplicação web que usa Modelos de Linguagem Grandes (Gemini e LangChain) para realizar análises multimodais em imagens.

## Como Usar Este Repositório

1.  **Clone o repositório:**
    ```bash
    git clone https://github.com/seu-usuario/seu-repo.git
    cd seu-repo
    ```

2.  **Navegue para o diretório de um laboratório:**
    Cada laboratório é autônomo. Entre no diretório do laboratório que você deseja iniciar. Por exemplo:
    ```bash
    cd 0-docker/
    ```

3.  **Siga as instruções:**
    Dentro de cada diretório de laboratório, você encontrará arquivos `README.md` ou `LAB_GUIDE.md` detalhados que fornecem instruções passo a passo, explicações e exercícios.

## Contribuição

Este é um projeto impulsionado pela comunidade. Contribuições, feedback e sugestões são muito bem-vindos! Sinta-se à vontade para abrir uma issue ou enviar um pull request.
