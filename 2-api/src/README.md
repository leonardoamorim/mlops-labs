# Laboratório: CI/CD para uma Aplicação FastAPI

Bem-vindo ao segundo grande laboratório da nossa jornada de MLOps! Este laboratório é uma continuação direta do laboratório de fundamentos do Docker. Aqui, vamos pegar uma API baseada em Python, containerizá-la e construir um pipeline completo de Integração Contínua e Implantação Contínua (CI/CD) usando GitHub Actions para implantá-la na nuvem.

## Visão Geral do Laboratório

Trabalharemos com uma aplicação FastAPI simples que serve uma página HTML. O objetivo não é a complexidade do código Python, mas a robustez da infraestrutura e da automação ao seu redor.

Ao final deste laboratório, você terá um entendimento prático de:
- Como estruturar uma aplicação web Python para containerização.
- Escrever um `Dockerfile` multi-stage para ambientes de desenvolvimento e produção.
- Usar Docker Compose para gerenciar o desenvolvimento local.
- Configurar um workflow de GitHub Actions para construir e testar sua aplicação automaticamente.
- Enviar imagens Docker para um registro de contêineres (como Docker Hub ou Google Artifact Registry).
- Implantar uma aplicação containerizada em uma plataforma serverless (Google Cloud Run).
- Gerenciar segredos de repositório e variáveis de ambiente para diferentes ambientes.

### Arquitetura Final

O pipeline de CI/CD que construiremos pode ser visualizado da seguinte forma:

```mermaid
graph LR
    A[Desenvolvedor Envia Código para o GitHub] --> B{Workflow do GitHub Actions};
    subgraph B
        direction TB
        B1[Build da Imagem Docker] --> B2[Push para o Registro de Contêiner];
        B2 --> B3[Deploy para o Cloud Run];
    end
    B -- aciona --> B1;
    C((Registro de Contêiner<br>ex: GCR/GHCR))
    B2 -- envia para --> C;
    D{Google Cloud Run}
    C -- fornece imagem para --> D;
    B3 -- implanta imagem do Registro para --> D;
    E[Usuário] --> D;

    style A fill:#f9f
    style D fill:#4285F4, color:#fff
    style C fill:#ccf
```

## Estrutura do Laboratório

Este laboratório está dividido em várias etapas principais, cada uma construindo sobre a anterior:

1.  **Containerização da Aplicação:** Analisaremos a aplicação FastAPI e escreveremos um `Dockerfile` para empacotá-la.
2.  **Desenvolvimento Local:** Configuraremos um arquivo `docker-compose.yml` para executar e testar facilmente a aplicação localmente.
3.  **Integração Contínua (CI):** Criaremos um workflow do GitHub Actions que é acionado por pushes de código, constrói nossa imagem Docker e (opcionalmente) executa testes.
4.  **Implantação Contínua (CD):** Estenderemos o workflow para enviar a imagem Docker versionada para um registro de contêiner e, em seguida, implantá-la no Google Cloud Run.

Vamos começar! Siga os guias de laboratório no diretório raiz para um tutorial passo a passo.
