# Laboratório Docker - Parte 1: Fundamentos, Instalação e Comandos Básicos

Bem-vindo à primeira parte do nosso laboratório Docker! Nesta seção, vamos cobrir os conceitos fundamentais do Docker, como instalar a ferramenta e executar nossos primeiros comandos para gerenciar imagens e contêineres.

## Objetivos

*   Entender o que é um contêiner Docker e suas vantagens.
*   Compreender a diferença entre Contêineres e Máquinas Virtuais (VMs).
*   Conhecer a arquitetura básica do Docker.
*   Instalar o Docker em seu sistema.
*   Aprender e praticar os comandos básicos do Docker.

## 1. Fundamentos do Docker

### 1.1 O que é um Contêiner?

Um contêiner é uma unidade de software executável e leve que empacota o código da aplicação, suas bibliotecas e dependências, garantindo que ela funcione de forma consistente em qualquer ambiente. Pense nele como um pacote completo que contém tudo que sua aplicação precisa para rodar.

**Características principais:**
*   **Leveza:** Compartilham o kernel do sistema operacional do host, tornando-os menores e mais rápidos que VMs.
*   **Portabilidade:** "Empacote uma vez, rode em qualquer lugar".
*   **Isolamento:** Processos em um contêiner são isolados do host e de outros contêineres.

### 1.2 Contêiner vs. Máquina Virtual (VM)

É comum confundir contêineres com máquinas virtuais, mas eles funcionam de maneiras diferentes:

```mermaid
graph TD
    subgraph Hardware_Fisico ["Hardware Físico"]
        direction LR
        CPU
        Memoria["Memória"]
        Disco
        Rede_HW["Placa de Rede"]
    end

    subgraph Abordagem_VM ["Abordagem VM"]
        direction TB
        Hypervisor --> VM1_Kernel["Kernel SO Convidado 1"]
        Hypervisor --> VM2_Kernel["Kernel SO Convidado 2"]
        VM1_Kernel --> VM1_Libs["Bibliotecas VM1"]
        VM1_Libs --> VM1_App["App1 na VM1"]
        VM2_Kernel --> VM2_Libs["Bibliotecas VM2"]
        VM2_Libs --> VM2_App["App2 na VM2"]
    end

    subgraph Abordagem_Container ["Abordagem Contêiner"]
        direction TB
        SO_Host["Sistema Operacional Host + Kernel Host"] --> Docker_Daemon["Docker Daemon"]
        Docker_Daemon --> C1_Libs["Bibliotecas App1"]
        C1_Libs --> C1_App["App1 no Contêiner 1"]
        Docker_Daemon --> C2_Libs["Bibliotecas App2"]
        C2_Libs --> C2_App["App2 no Contêiner 2"]
    end

    Hardware_Fisico --> Hypervisor
    Hardware_Fisico --> SO_Host

    style Hypervisor fill:#f9f,stroke:#333,stroke-width:2px
    style Docker_Daemon fill:#ccf,stroke:#333,stroke-width:2px
```

| Característica      | Máquina Virtual (VM)                               | Contêiner (Docker)                                   |
| :------------------ | :------------------------------------------------- | :--------------------------------------------------- |
| **Virtualização**   | Hardware (emula CPU, memória, disco). Cada VM tem seu próprio kernel. | Sistema Operacional (compartilha o kernel do host). |
| **Tamanho**         | Pesada (GBs), pois inclui um SO completo.         | Leve (MBs), pois contém apenas a app e dependências. |
| **Inicialização**   | Lenta (minutos).                                   | Rápida (segundos).                                   |
| **Isolamento**      | Forte, a nível de kernel.                          | Bom, a nível de processo.                            |
| **Recursos**        | Maior consumo.                                     | Menor consumo.                                       |

### 1.3 Arquitetura Docker

O Docker utiliza uma arquitetura cliente-servidor:

```mermaid
graph LR
    Usuario --> Docker_CLI["Docker CLI (ex: docker run)"]
    Docker_CLI -- "API via socket ou TCP" --> Docker_Daemon["Docker Daemon (dockerd)"]
    Docker_Daemon -- "Puxa (pull)" --> Docker_Registry["Docker Registry (ex: Docker Hub)"]
    Docker_Daemon -- "Envia (push)" --> Docker_Registry
    Docker_Daemon -- Gerencia --> Imagens_Locais["Imagens Locais (camadas)"]
    Docker_Daemon -- "Cria/Executa/Gerencia" --> Containers["Contêineres"]
    Imagens_Locais -- "Usada para criar" --> Containers

    subgraph Docker_Host ["Docker Host (Sua Máquina)"]
        direction LR
        Docker_Daemon
        Imagens_Locais
        Containers
    end
```

*   **Docker CLI (Cliente):** Interface de linha de comando (`docker`) que você usa para interagir com o Docker.
*   **Docker Daemon (Servidor):** Processo (`dockerd`) que executa em segundo plano, responsável por construir, executar e gerenciar contêineres, imagens, volumes e redes.
*   **Docker Registry (Registro):** Local onde as imagens Docker são armazenadas. O Docker Hub é o registro público padrão, mas você pode usar registros privados.
*   **Imagens:** Templates read-only com instruções para criar um contêiner. São como "receitas de bolo".
*   **Contêineres:** Instâncias executáveis de imagens. São o "bolo pronto".

## 2. Instalação do Docker

A instalação do Docker varia conforme o seu sistema operacional.

*   **Linux (Ubuntu):**
    Existem duas formas principais:
    1.  **Repositório Padrão do Ubuntu (`docker.io`):** Versões mais estáveis, porém geralmente mais antigas.
        ```bash
        sudo apt update
        sudo apt install docker.io
        ```
    2.  **Repositório Oficial do Docker (Recomendado - `docker-ce`):** Versões mais recentes.
        Siga os passos detalhados na [documentação oficial do Docker para Ubuntu](https://docs.docker.com/engine/install/ubuntu/). Envolve adicionar o repositório do Docker, sua chave GPG e instalar os pacotes `docker-ce`, `docker-ce-cli`, `containerd.io`.
        Um resumo dos comandos (verifique a documentação para a versão mais atualizada):
        ```bash
        # Atualizar lista de pacotes e instalar pré-requisitos
        sudo apt-get update
        sudo apt-get install ca-certificates curl gnupg
        # Adicionar chave GPG oficial do Docker
        sudo install -m 0755 -d /etc/apt/keyrings
        curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
        sudo chmod a+r /etc/apt/keyrings/docker.gpg
        # Configurar o repositório
        echo \
          "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
          $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
          sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
        # Instalar Docker Engine
        sudo apt-get update
        sudo apt-get install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
        ```
*   **Windows:** Baixe e instale o [Docker Desktop para Windows](https://docs.docker.com/desktop/install/windows-install/). Ele utiliza o WSL 2 (Windows Subsystem for Linux 2).
*   **macOS:** Baixe e instale o [Docker Desktop para Mac](https://docs.docker.com/desktop/install/mac-install/).

Após a instalação, adicione seu usuário ao grupo `docker` para executar comandos Docker sem `sudo` (para Linux):
```bash
sudo usermod -aG docker ${USER}
```
**Importante:** Você precisará fazer logout e login novamente (ou reiniciar o sistema) para que essa alteração de grupo tenha efeito.

Verifique a instalação:
```bash
docker --version
```

## 3. Mão na Massa: Comandos Básicos

Vamos executar alguns comandos essenciais. Abra seu terminal.

### 3.1 Executando seu primeiro contêiner: `hello-world`

Este comando baixa (se não existir localmente) e executa a imagem `hello-world`, que é uma imagem simples para testar a instalação do Docker.
```bash
docker run hello-world
```
Você deverá ver uma mensagem de boas-vindas do Docker. Isso confirma que sua instalação está funcionando!

**O que aconteceu?**
1.  O `docker run` instruiu o Docker Daemon a executar um contêiner.
2.  O Daemon verificou se a imagem `hello-world` estava disponível localmente.
3.  Como provavelmente não estava, ele a baixou do Docker Hub.
4.  Criou um novo contêiner a partir da imagem.
5.  Executou o comando padrão da imagem, que imprimiu a mensagem.
6.  O contêiner encerrou.

### 3.2 Listando Imagens

Para ver as imagens Docker que você tem localmente:
```bash
docker images
# ou
docker image ls
```
Você verá a imagem `hello-world` listada, junto com outras que possa ter.
Colunas importantes:
*   `REPOSITORY`: Nome da imagem.
*   `TAG`: Versão da imagem (ex: `latest`).
*   `IMAGE ID`: Identificador único.
*   `SIZE`: Tamanho da imagem.

### 3.3 Listando Contêineres

Para listar os contêineres **em execução**:
```bash
docker ps
```
Provavelmente estará vazio, pois o `hello-world` já encerrou.

Para listar **todos** os contêineres (em execução ou parados):
```bash
docker ps -a
```
Agora você verá o contêiner `hello-world` com status "Exited".
Colunas importantes:
*   `CONTAINER ID`: ID curto do contêiner.
*   `IMAGE`: Imagem base.
*   `COMMAND`: Comando executado.
*   `STATUS`: Estado (Ex: `Up X minutes`, `Exited (0) X seconds ago`).
*   `PORTS`: Mapeamento de portas.
*   `NAMES`: Nome do contêiner (o Docker atribui um nome aleatório se você não especificar).

### 3.4 Executando um servidor web Nginx

Vamos executar um contêiner mais útil, como o servidor web Nginx.
```bash
docker run --name meu-nginx -d -p 8080:80 nginx
```
Vamos entender este comando:
*   `docker run`: Comando para executar um contêiner.
*   `--name meu-nginx`: Atribui o nome "meu-nginx" ao contêiner.
*   `-d`: Modo "detached" (desanexado). O contêiner roda em segundo plano e o terminal fica livre.
*   `-p 8080:80`: Mapeia a porta.
    *   `8080` é a porta no seu **host** (sua máquina).
    *   `80` é a porta **dentro do contêiner** onde o Nginx está escutando.
    *   Isso significa que o tráfego chegando na porta 8080 da sua máquina será redirecionado para a porta 80 do contêiner.
*   `nginx`: Nome da imagem a ser usada. Se não existir localmente, será baixada do Docker Hub.

Agora, verifique os contêineres em execução:
```bash
docker ps
```
Você verá o `meu-nginx` rodando.

Abra seu navegador e acesse `http://localhost:8080`. Você deverá ver a página de boas-vindas do Nginx!

### 3.5 Visualizando Logs do Contêiner

Para ver os logs gerados pelo contêiner Nginx:
```bash
docker logs meu-nginx
```
Para seguir os logs em tempo real (como um `tail -f`):
```bash
docker logs -f meu-nginx
```
(Pressione `Ctrl+C` para sair do modo de acompanhamento de logs).

### 3.6 Inspecionando um Contêiner

Para obter informações detalhadas sobre um contêiner (configurações de rede, volumes, etc.):
```bash
docker inspect meu-nginx
```
A saída é em formato JSON e contém muitos detalhes úteis para troubleshooting.

### 3.7 Parando e Iniciando Contêineres

Para parar o contêiner Nginx:
```bash
docker stop meu-nginx
```
Verifique com `docker ps`. Ele não estará mais listado.
Verifique com `docker ps -a`. Ele estará listado com status "Exited".

Para iniciar um contêiner parado:
```bash
docker start meu-nginx
```
Verifique com `docker ps`. Ele estará rodando novamente.

### 3.8 Removendo Contêineres

Para remover um contêiner, ele **precisa estar parado primeiro**.
```bash
docker stop meu-nginx
docker rm meu-nginx
```
Se tentar remover um contêiner em execução, receberá um erro.
Para forçar a remoção de um contêiner em execução (não recomendado em produção):
```bash
# docker rm -f nome_ou_id_do_container
```
Verifique com `docker ps -a`. O `meu-nginx` não deve mais aparecer.

### 3.9 Removendo Imagens

Para remover uma imagem:
```bash
docker rmi nginx
# ou
docker image rm nginx
```
Se uma imagem estiver sendo usada por algum contêiner (mesmo parado), você não poderá removê-la até que o contêiner seja removido.
Para remover a imagem `hello-world`:
```bash
docker rmi hello-world
```
Verifique com `docker images`.

### 3.10 Obtendo ajuda

Para ver todas as opções de um comando Docker:
```bash
docker --help
docker run --help
docker ps --help
```

## 4. Questionário

1.  Qual é a principal diferença entre um contêiner Docker e uma Máquina Virtual (VM) em termos de virtualização?
2.  Qual comando você usaria para listar todos os contêineres, incluindo os parados?
3.  O que o parâmetro `-p 8080:80` faz no comando `docker run`?
4.  Como você visualizaria os logs de um contêiner chamado `meu_app` em tempo real?
5.  É possível remover uma imagem que está sendo utilizada por um contêiner em execução? O que precisa ser feito?

## 5. Respostas

1.  **Diferença Contêiner vs. VM:**
    *   **VMs** virtualizam o hardware, e cada VM possui seu próprio sistema operacional e kernel completos.
    *   **Contêineres** virtualizam o sistema operacional, compartilhando o kernel do sistema operacional hospedeiro. Eles empacotam apenas a aplicação e suas dependências.
2.  **Listar todos os contêineres:**
    ```bash
    docker ps -a
    ```
3.  **Parâmetro `-p 8080:80`:**
    Ele mapeia a porta `8080` do host (sua máquina) para a porta `80` do contêiner. Isso permite que você acesse o serviço rodando na porta 80 dentro do contêiner através da porta 8080 da sua máquina.
4.  **Visualizar logs em tempo real:**
    ```bash
    docker logs -f meu_app
    ```
5.  **Remover imagem em uso:**
    Não é possível remover diretamente uma imagem que está sendo utilizada por um contêiner (mesmo que parado). Primeiro, você precisa parar (`docker stop <id_container>`) e remover (`docker rm <id_container>`) todos os contêineres que utilizam essa imagem. Depois disso, a imagem pode ser removida com `docker rmi <nome_imagem>`.

Parabéns por completar a Parte 1! Na próxima parte, vamos aprender a construir nossas próprias imagens Docker usando Dockerfiles.
