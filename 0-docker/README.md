# Bem-vindo ao Laboratório de Docker!

Este laboratório foi desenhado para fornecer uma introdução prática e completa ao Docker, uma plataforma revolucionária que transformou a maneira como desenvolvemos, enviamos e executamos aplicações. Ao longo de quatro partes, você embarcará em uma jornada de aprendizado, desde os conceitos fundamentais e a arquitetura do Docker até a construção de suas próprias imagens personalizadas, o gerenciamento eficaz de dados persistentes e a configuração de redes para comunicação entre contêineres.

## O que é Docker?

O Docker é uma plataforma de software de código aberto que automatiza a implantação de aplicações dentro de contêineres de software leves e portáteis. Ele permite que desenvolvedores e administradores de sistemas empacotem uma aplicação com todas as suas dependências (bibliotecas, ferramentas de sistema, código e tempo de execução) em uma unidade padronizada. Essa unidade, o **contêiner**, pode então ser executada de forma consistente em praticamente qualquer ambiente de computação, seja em um laptop de desenvolvedor, em servidores on-premises ou na nuvem.

A filosofia central do Docker é **"construa uma vez, execute em qualquer lugar"** (Build Once, Run Anywhere). Isso resolve o clássico problema de "funciona na minha máquina, mas não em produção", garantindo que o ambiente da aplicação seja idêntico em todas as etapas do ciclo de vida do software.

Um contêiner Docker, em essência, é uma instância de uma **imagem Docker**. A imagem é um template leve, standalone e executável que inclui tudo o que é necessário para rodar uma aplicação. Os contêineres isolam o software do seu ambiente e garantem que ele funcione uniformemente apesar das diferenças, por exemplo, entre desenvolvimento e staging. Para alcançar esse isolamento e portabilidade, o Docker utiliza tecnologias do kernel Linux como **namespaces** (para isolar processos, redes, usuários, etc.), **cgroups** (para limitar e gerenciar recursos como CPU e memória) e **Union File Systems** (para criar o sistema de arquivos em camadas das imagens), muitas vezes construindo sobre o conceito fundamental de **chroot** para o isolamento do sistema de arquivos.

## Arquitetura do Docker

O Docker opera em um modelo cliente-servidor. Compreender seus componentes principais é fundamental para utilizar a plataforma de forma eficaz:

```mermaid
graph LR
    Usuario --> Docker_CLI["Docker CLI (ex: docker run)"]
    Docker_CLI -- "API via socket ou TCP" --> Docker_Daemon["Docker Daemon (dockerd)"]
    Docker_Daemon -- "Puxa (pull)" --> Docker_Registry["Docker Registry (ex: Docker Hub)"]
    Docker_Daemon -- "Envia (push)" --> Docker_Registry
    Docker_Daemon -- Gerencia --> Imagens_Locais["Imagens Locais (camadas)"]
    Docker_Daemon -- "Cria/Executa/Gerencia" --> Containers["Contêineres (camada gravável + camadas da imagem)"]
    Imagens_Locais -- "Usada para criar" --> Containers

    subgraph Docker_Host ["Docker Host (Sua Máquina)"]
        direction LR
        Docker_Daemon
        Imagens_Locais
        Containers
    end
```

*   **Docker CLI (Cliente):** É a interface de linha de comando (ex: o comando `docker`) com a qual o usuário interage. Ele envia instruções para o Docker Daemon através de uma API, geralmente sobre um socket Unix ou uma conexão de rede.
*   **Docker Daemon (Servidor - `dockerd`):** É um processo de segundo plano que escuta as requisições da API do Docker e gerencia os objetos Docker. Ele é o "cérebro" da operação, responsável por construir imagens, executar contêineres, gerenciar o armazenamento de imagens locais, volumes e redes.
*   **Imagens Docker:** São templates read-only que contêm as instruções para criar um contêiner. Uma imagem é construída a partir de um `Dockerfile` e consiste em uma série de camadas. Elas podem ser armazenadas localmente no Docker Host ou em um Docker Registry.
*   **Contêineres Docker:** São instâncias executáveis de imagens. Quando você executa uma imagem, você cria um contêiner. Cada contêiner é isolado dos outros e do host, mas compartilha o kernel do sistema operacional do host.
*   **Docker Registries (Registros):** São repositórios para armazenar e distribuir imagens Docker. O **Docker Hub** é o registro público padrão e mais conhecido, mas as organizações também podem manter registros privados para suas imagens proprietárias.

## O Fluxo de Trabalho com Docker

O diagrama abaixo ilustra um fluxo de trabalho típico ao usar Docker, desde o desenvolvimento da aplicação até sua execução em produção:

```mermaid
graph LR
    subgraph "Desenvolvedor"
        Codigo["Código da Aplicação"] --> Dockerfile
        Dockerfile["Dockerfile: Receita da Imagem"]
    end

    Dockerfile -- "docker build" --> ImagemDocker["Imagem Docker (Imutável)"]

    subgraph "Registros"
        direction LR
        DockerHub["Docker Hub"]
        RegistroPrivado["Registro Privado"]
    end

    ImagemDocker -- "docker push" --> DockerHub
    ImagemDocker -- "docker push" --> RegistroPrivado

    DockerHub -- "docker pull" --> AmbienteProducao["Ambiente de Produção"]
    RegistroPrivado -- "docker pull" --> AmbienteProducao

    AmbienteProducao -- "docker run" --> ContainerRodando["Contêiner em Execução"]
    UsuarioFinal["Usuário Final"] --> ContainerRodando

    style Codigo fill:#f9f
    style Dockerfile fill:#f9f
    style ImagemDocker fill:#ccf
    style ContainerRodando fill:#cfc
```

1.  O **desenvolvedor** escreve o código da aplicação e um `Dockerfile` que descreve como construir a imagem da aplicação.
2.  Usando o comando `docker build`, o Docker Daemon cria uma **Imagem Docker** a partir do `Dockerfile`. Esta imagem é imutável.
3.  A imagem pode ser enviada (`docker push`) para um **Registro Docker**, como o Docker Hub ou um registro privado.
4.  Em um ambiente de produção (ou qualquer outro ambiente), a imagem pode ser baixada (`docker pull`) do registro.
5.  Finalmente, a imagem é executada (`docker run`) para criar uma instância de **Contêiner**, que serve a aplicação para o usuário final.

## Por que usar Docker?

A adoção do Docker traz inúmeros benefícios para o ciclo de vida de desenvolvimento de software:

*   **Consistência nos Ambientes:** Elimina inconsistências entre ambientes de desenvolvimento, teste e produção, pois a aplicação e suas dependências são empacotadas juntas.
*   **Isolamento:** Contêineres fornecem isolamento de processos e recursos, permitindo que múltiplas aplicações (ou múltiplos componentes de uma mesma aplicação) rodem no mesmo host sem interferências.
*   **Portabilidade:** Uma imagem Docker construída em um sistema pode ser executada em qualquer outro sistema que suporte Docker, seja ele Linux, Windows ou macOS, on-premises ou em qualquer provedor de nuvem.
*   **Eficiência de Recursos:** Contêineres são significativamente mais leves que máquinas virtuais (VMs), pois compartilham o kernel do sistema operacional do host. Isso resulta em inicialização mais rápida, menor consumo de memória e CPU, e maior densidade de aplicações por host.
*   **Escalabilidade e Agilidade:** Facilita a escalabilidade horizontal de aplicações, permitindo que novas instâncias de contêineres sejam rapidamente provisionadas ou desprovisionadas conforme a demanda.
*   **DevOps e CI/CD:** É uma ferramenta fundamental nas práticas de DevOps, simplificando a Integração Contínua (CI) e a Entrega Contínua (CD) ao padronizar os artefatos de build e deploy.
*   **Microserviços:** Ideal para arquiteturas de microserviços, onde cada serviço pode ser desenvolvido, implantado e escalado independentemente como um contêiner.
*   **Versionamento e Rollback:** Imagens Docker podem ser versionadas, facilitando o rollback para versões anteriores em caso de problemas.

## Estrutura do Laboratório

Este laboratório está dividido em quatro partes:

1.  **Parte 1: Fundamentos, Instalação e Comandos Básicos**
    *   Introdução aos conceitos de contêineres, Docker Engine, imagens e a diferença entre contêineres e VMs.
    *   Instalação do Docker.
    *   Comandos essenciais para executar e gerenciar contêineres e imagens.
2.  **Parte 2: Dockerfiles e Construção de Imagens**
    *   Aprofundamento na criação de imagens personalizadas usando Dockerfiles.
    *   Principais instruções do Dockerfile (`FROM`, `RUN`, `COPY`, `ADD`, `CMD`, `ENTRYPOINT`, etc.).
    *   Boas práticas para construir imagens eficientes.
3.  **Parte 3: Volumes e Redes**
    *   Gerenciamento da persistência de dados com Volumes Docker.
    *   Configuração de redes para comunicação entre contêineres e com o mundo externo.
4.  **Parte 4: Gerenciamento Avançado e Próximos Passos**
    *   Gerenciamento de imagens (tags, push para Docker Hub).
    *   Limpeza do sistema Docker.
    *   Interagindo com contêineres em execução.
    *   Introdução a aplicações multi-contêiner.

## Pré-requisitos

*   Uma máquina com sistema operacional Windows, Linux ou macOS.
*   Docker Desktop (para Windows e macOS) ou Docker Engine (para Linux) instalado. Você pode encontrar as instruções de instalação em [docs.docker.com](https://docs.docker.com/get-docker/).
*   Acesso à internet.
*   Um editor de texto (como VSCode, Sublime Text, etc.).
*   Conhecimento básico de linha de comando (terminal).
*   Uma conta no [Docker Hub](https://hub.docker.com/) (gratuita) será útil para a Parte 4.

Vamos começar! Prossiga para a [Parte 1: Fundamentos, Instalação e Comandos Básicos](lab_parte_1.md).
