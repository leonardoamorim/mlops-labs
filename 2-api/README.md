# Laboratório: CI/CD para uma Aplicação FastAPI

**Pré-requisitos:** Conclusão do laboratório `0-docker`.

Bem-vindo ao laboratório de CI/CD! Este laboratório aplica os conceitos de Docker e introduz automação para construir um pipeline completo de Integração Contínua e Implantação Contínua (CI/CD) usando GitHub Actions para uma API Python.

## Visão Geral do Laboratório

Trabalharemos com uma aplicação FastAPI simples que serve uma página HTML. O objetivo não é a complexidade do código Python, mas a robustez da infraestrutura e da automação ao seu redor.

Ao final deste laboratório, você terá um entendimento prático de:
- Como estruturar uma aplicação web Python para containerização.
- Escrever um `Dockerfile` multi-stage para ambientes de desenvolvimento e produção.
- Usar Docker Compose para gerenciar o desenvolvimento local.
- Configurar um workflow de GitHub Actions para construir e testar sua aplicação automaticamente.
- Enviar imagens Docker para um registro de contêineres (como Docker Hub ou Google Artifact Registry).
- Implantar uma aplicação containerizada em uma plataforma serverless (Google Cloud Run).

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

Este laboratório está dividido em guias passo a passo:

1.  **[LAB_01_Docker_e_Desenvolvimento_Local.md](./LAB_01_Docker_e_Desenvolvimento_Local.md):** Containerização da Aplicação e configuração do ambiente de desenvolvimento local com Docker Compose.
2.  **[LAB_02_CI_com_GitHub_Actions.md](./LAB_02_CI_com_GitHub_Actions.md):** Criação de um pipeline de Integração Contínua (CI) com GitHub Actions para automação de builds e testes.
3.  **[LAB_03_CD_com_Cloud_Run.md](./LAB_03_CD_com_Cloud_Run.md):** Extensão do pipeline para Implantação Contínua (CD) em um registro de contêiner e no Google Cloud Run.

Vamos começar! Siga os guias na ordem para uma experiência de aprendizado completa.
