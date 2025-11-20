# Laboratório Docker - Parte 2: Dockerfiles e Construção de Imagens

Na Parte 1, aprendemos os fundamentos do Docker e como executar contêineres a partir de imagens existentes do Docker Hub. Nesta parte, vamos mergulhar na criação de nossas próprias imagens Docker personalizadas usando `Dockerfiles`.

## Objetivos

*   Entender o que é um `Dockerfile` e sua finalidade.
*   Aprender as instruções mais comuns de um `Dockerfile` (`FROM`, `RUN`, `COPY`, `ADD`, `WORKDIR`, `CMD`, `ENTRYPOINT`, `ENV`, `ARG`).
*   Compreender o conceito de camadas (layers) em imagens Docker.
*   Construir uma imagem Docker personalizada.
*   Aplicar boas práticas na escrita de `Dockerfiles`.

## 1. O que é um Dockerfile?

Um `Dockerfile` é um arquivo de texto que contém uma série de instruções sequenciais para construir uma imagem Docker. Ele é a "receita" ou o "script de build" da sua imagem. Cada instrução no `Dockerfile` cria uma nova camada na imagem.

**Estrutura básica:**
```mermaid
graph TD
    Dockerfile["Dockerfile com Instruções"] -- "docker build" --> Docker_Daemon["Docker Daemon"]
    Docker_Daemon -- "Processa Instruções em Camadas" --> Imagem_Docker["Imagem Docker (Camadas Read-only)"]
    Imagem_Docker -- "docker run" --> Container["Contêiner (Camada Read/Write + Camadas da Imagem)"]

    subgraph Build_Context ["Contexto de Build"]
        Dockerfile
        Arquivos_da_Aplicacao["Arquivos da Aplicação"]
    end

    Arquivos_da_Aplicacao -- "Usado por COPY/ADD" --> Docker_Daemon
```
O processo de build lê o `Dockerfile` e executa suas instruções para montar a imagem final.

## 2. Principais Instruções do Dockerfile

Vamos explorar as instruções mais utilizadas:

### 2.1 `FROM <imagem_base>:<tag>`
*   **Função:** Define a imagem base a partir da qual sua nova imagem será construída. Todo `Dockerfile` **deve** começar com uma instrução `FROM`.
*   **Boas Práticas:**
    *   Sempre use imagens oficiais ou verificadas como base (ex: `ubuntu`, `python`, `nginx`).
    *   **Evite usar a tag `latest`**. Especifique uma versão exata (ex: `FROM ubuntu:22.04`, `FROM python:3.9-slim`). Isso garante builds reprodutíveis e evita que atualizações inesperadas na imagem base quebrem sua aplicação.

### 2.2 `RUN <comando>`
*   **Função:** Executa qualquer comando dentro de uma nova camada da imagem durante o processo de build. Usado para instalar pacotes, criar diretórios, compilar código, etc.
*   **Boas Práticas:**
    *   Combine múltiplos comandos `RUN` usando `&&` para reduzir o número de camadas. Cada `RUN` cria uma camada.
    *   Limpe o cache de gerenciadores de pacotes na mesma instrução `RUN` para diminuir o tamanho da imagem (ex: `apt-get clean`, `rm -rf /var/lib/apt/lists/*`).
    *   Exemplo:
        ```dockerfile
        FROM ubuntu:22.04
        RUN apt-get update && apt-get install -y \
            nginx \
            curl \
            && apt-get clean \
            && rm -rf /var/lib/apt/lists/*
        ```

### 2.3 `COPY <origem_local> <destino_na_imagem>`
*   **Função:** Copia arquivos e diretórios do **contexto de build** (o diretório onde o comando `docker build` é executado) para o sistema de arquivos da imagem.
*   **Simplicidade:** É mais direto e previsível para copiar arquivos locais.
*   **Recomendação:** Geralmente preferido sobre `ADD` para cópia de arquivos locais.
*   Exemplo:
    ```dockerfile
    # Assumindo que existe um arquivo 'app.py' no mesmo diretório do Dockerfile
    COPY app.py /app/app.py
    # Copia todo o conteúdo do diretório 'html' para '/usr/share/nginx/html' na imagem
    COPY html/ /usr/share/nginx/html/
    ```

### 2.4 `ADD <origem> <destino_na_imagem>`
*   **Função:** Similar ao `COPY`, mas com funcionalidades adicionais:
    *   Pode copiar arquivos e diretórios locais.
    *   Pode baixar arquivos de **URLs remotas**.
    *   Se a `<origem>` for um arquivo compactado local reconhecido (ex: `.tar.gz`), ele o **descompacta automaticamente** no `<destino_na_imagem>`.
*   **Cuidado:** A funcionalidade de auto-extração pode ser inesperada. Para baixar arquivos, `RUN curl` ou `RUN wget` geralmente oferecem mais controle.
*   **Recomendação:** Use `COPY` para arquivos locais, a menos que precise especificamente da funcionalidade de download de URL ou descompactação automática do `ADD`.

### 2.5 `WORKDIR <caminho_diretorio>`
*   **Função:** Define o diretório de trabalho padrão para todas as instruções subsequentes (`RUN`, `CMD`, `ENTRYPOINT`, `COPY`, `ADD`). Se o diretório não existir, ele será criado.
*   **Boas Práticas:** Ajuda a organizar o `Dockerfile` e a manter os caminhos relativos mais curtos e claros.
*   Exemplo:
    ```dockerfile
    WORKDIR /app
    COPY requirements.txt .  # Copia para /app/requirements.txt
    RUN pip install -r requirements.txt
    COPY . . # Copia o restante do contexto de build para /app
    ```

### 2.6 `ENV <nome_variavel>=<valor>`
*   **Função:** Define uma variável de ambiente que persiste na imagem final e estará disponível para o contêiner em execução.
*   **Uso:** Para configurações que a aplicação dentro do contêiner precisa em tempo de execução (ex: `ENV APP_PORT=8000`, `ENV NODE_ENV=production`).

### 2.7 `ARG <nome_variavel>[=<valor_default>]`
*   **Função:** Define uma variável de build-time. Ela existe **apenas** durante o processo de construção da imagem e não persiste na imagem final nem está disponível para o contêiner em execução.
*   **Uso:** Para passar parâmetros que são necessários durante o build, mas que não devem vazar para a imagem final (ex: tokens de autenticação, versões de pacotes a serem instaladas). Pode ser passada via linha de comando com `docker build --build-arg MINHA_VAR=valor .`.

### 2.8 `EXPOSE <porta>`
*   **Função:** Documenta qual porta o contêiner escutará em tempo de execução. **Não publica a porta automaticamente.** Para publicar a porta, você ainda precisa usar a flag `-p` ou `-P` no comando `docker run`.
*   **Uso:** Serve como uma dica para o usuário da imagem sobre quais portas são importantes.
*   Exemplo: `EXPOSE 80`

### 2.9 `CMD ["executavel", "param1", "param2"]` (forma exec, preferida)
*   **Função:** Define o comando padrão e/ou parâmetros padrão que serão executados quando um contêiner for iniciado a partir da imagem.
*   **Sobrescrita:** O comando e/ou seus parâmetros definidos por `CMD` podem ser **facilmente sobrescritos** ao passar argumentos para `docker run <imagem> [novo_comando_ou_novos_parametros]`.
*   **Uso:**
    1.  Fornecer um comando padrão para um contêiner executável (ex: `CMD ["nginx", "-g", "daemon off;"]`).
    2.  Fornecer parâmetros padrão para um `ENTRYPOINT`.
*   **Nota:** Só pode haver uma instrução `CMD` efetiva em um `Dockerfile`. Se houver múltiplas, apenas a última terá efeito.

### 2.10 `ENTRYPOINT ["executavel", "param1"]` (forma exec, preferida)
*   **Função:** Configura o contêiner para rodar como um executável específico.
*   **Sobrescrita:** O comando definido por `ENTRYPOINT` **não é facilmente sobrescrito**. Quaisquer argumentos passados para `docker run <imagem> [argumentos_adicionais]` são anexados como argumentos ao `ENTRYPOINT`. Para sobrescrever o `ENTRYPOINT` em si, é preciso usar a flag `docker run --entrypoint <novo_executavel> ...`.
*   **Uso:** Ideal para definir o executável principal da aplicação, transformando a imagem em algo que se comporta como um comando específico.
*   **Combinação com `CMD`:** É comum usar `ENTRYPOINT` para especificar o executável principal e `CMD` para fornecer os parâmetros padrão para esse executável.
    ```dockerfile
    FROM ubuntu:22.04
    RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
    ENTRYPOINT ["curl", "-sL"]
    CMD ["https://www.google.com"]
    ```
    *   `docker run minha-imagem-curl` executaria `curl -sL https://www.google.com`
    *   `docker run minha-imagem-curl https://www.docker.com` executaria `curl -sL https://www.docker.com` (o `CMD` é sobrescrito).

## 3. Camadas (Layers)

Como mencionado, cada instrução no `Dockerfile` que modifica o sistema de arquivos (como `RUN`, `COPY`, `ADD`) cria uma nova camada na imagem.
*   **Eficiência de Cache:** O Docker armazena essas camadas em cache. Se uma instrução e seus arquivos de origem não mudaram desde o último build, o Docker reutiliza a camada do cache, acelerando builds subsequentes.
*   **Tamanho da Imagem:** Muitas camadas podem levar a imagens maiores. É uma boa prática minimizar o número de camadas, por exemplo, combinando comandos `RUN`.
*   **Imutabilidade:** As camadas são read-only. Quando um contêiner é iniciado, uma camada gravável é adicionada no topo.

## 4. Mão na Massa: Construindo uma Imagem Simples

Vamos criar uma imagem Docker para um servidor web Nginx simples que sirva uma página HTML personalizada.

1.  **Crie uma estrutura de diretórios:**
    ```bash
    mkdir meu-app-nginx
    cd meu-app-nginx
    mkdir html
    ```

2.  **Crie um arquivo HTML:**
    Dentro do diretório `html`, crie um arquivo `index.html` com o seguinte conteúdo:
    ```html
    <!DOCTYPE html>
    <html>
    <head>
        <title>Minha App Docker!</title>
    </head>
    <body>
        <h1>Ol&aacute; do meu Cont&ecirc;iner Nginx!</h1>
        <p>Esta p&aacute;gina est&aacute; sendo servida por um Nginx rodando em um cont&ecirc;iner Docker constru&iacute;do por mim.</p>
    </body>
    </html>
    ```

3.  **Crie o `Dockerfile`:**
    No diretório `meu-app-nginx` (o diretório pai de `html`), crie um arquivo chamado `Dockerfile` (sem extensão) com o seguinte conteúdo:
    ```dockerfile
    # Usar a imagem oficial do Nginx como base
    FROM nginx:1.25-alpine

    # Definir o diretório de trabalho padrão para onde o Nginx serve arquivos
    WORKDIR /usr/share/nginx/html

    # Remover o index.html padrão do Nginx
    RUN rm index.html default.conf

    # Copiar o conteúdo do nosso diretório 'html' local para o diretório de trabalho na imagem
    COPY html/ .

    # Expor a porta 80 (documentação, não publica a porta)
    EXPOSE 80

    # Comando padrão para iniciar o Nginx em foreground
    CMD ["nginx", "-g", "daemon off;"]
    ```

4.  **Construa a imagem Docker:**
    No terminal, dentro do diretório `meu-app-nginx` (onde está o `Dockerfile`), execute:
    ```bash
    docker build -t meu-servidor-web:1.0 .
    ```
    *   `docker build`: Comando para construir a imagem.
    *   `-t meu-servidor-web:1.0`: Atribui um nome (`meu-servidor-web`) e uma tag (`1.0`) à imagem.
    *   `.`: Especifica o contexto de build (o diretório atual). O Docker Daemon irá procurar o `Dockerfile` neste diretório.

    Você verá o Docker executando cada passo do seu `Dockerfile`.

5.  **Verifique a imagem criada:**
    ```bash
    docker images
    ```
    Você deverá ver `meu-servidor-web` com a tag `1.0` na lista.

6.  **Execute um contêiner a partir da sua nova imagem:**
    ```bash
    docker run --name meu-site -d -p 8888:80 meu-servidor-web:1.0
    ```
    *   `--name meu-site`: Nomeia o contêiner.
    *   `-d`: Modo detached.
    *   `-p 8888:80`: Mapeia a porta 8888 do seu host para a porta 80 do contêiner (onde o Nginx está escutando).
    *   `meu-servidor-web:1.0`: O nome e tag da imagem que você construiu.

7.  **Teste no navegador:**
    Abra seu navegador e acesse `http://localhost:8888`. Você deverá ver sua página HTML personalizada!

8.  **Limpeza (opcional, mas recomendado):**
    ```bash
    docker stop meu-site
    docker rm meu-site
    # Se quiser remover a imagem também:
    # docker rmi meu-servidor-web:1.0
    ```

## 5. Boas Práticas para Dockerfiles

*   **Use uma imagem base mínima:** Comece com a menor imagem base possível que atenda às suas necessidades (ex: `alpine` variants).
*   **Especifique tags de versão:** Evite `latest` para `FROM` e para versões de pacotes.
*   **Minimize o número de camadas:** Combine comandos `RUN` com `&&`. Limpe caches na mesma camada.
*   **Aproveite o cache de build:** Coloque as instruções que mudam com menos frequência (como `FROM`, instalação de dependências estáveis) no início do `Dockerfile`. Instruções que mudam frequentemente (como `COPY` do código da sua aplicação) devem vir mais ao final.
*   **Use `COPY` em vez de `ADD` para arquivos locais:** A menos que precise da funcionalidade de URL ou descompactação do `ADD`.
*   **Use `.dockerignore`:** Crie um arquivo `.dockerignore` para excluir arquivos e diretórios desnecessários do contexto de build (ex: `.git`, `node_modules` se forem instalados dentro do contêiner, arquivos de log locais). Isso pode acelerar o build e reduzir o tamanho da imagem.
*   **Execute como usuário não-root:** Por segurança, evite rodar sua aplicação como root dentro do contêiner. Use a instrução `USER` para trocar para um usuário não privilegiado.

## 6. Questionário

1.  Qual é a primeira instrução obrigatória em um `Dockerfile` e qual sua finalidade?
2.  Explique a diferença entre as instruções `COPY` e `ADD`. Quando você usaria uma em vez da outra?
3.  O que a instrução `WORKDIR` faz?
4.  Qual a diferença fundamental entre `CMD` e `ENTRYPOINT` em termos de como os argumentos passados via `docker run` são tratados?
5.  Por que é uma boa prática minimizar o número de camadas em uma imagem Docker?

## 7. Respostas

1.  **Primeira instrução obrigatória:** `FROM <imagem_base>:<tag>`. Sua finalidade é especificar a imagem base a partir da qual a nova imagem será construída.
2.  **Diferença `COPY` vs. `ADD`:**
    *   `COPY`: Copia arquivos ou diretórios do contexto de build local para o sistema de arquivos da imagem. É mais simples e direto.
    *   `ADD`: Também copia arquivos locais, mas adicionalmente pode baixar arquivos de URLs remotas e descompactar arquivos `.tar` locais automaticamente no destino.
    *   **Quando usar:** Use `COPY` para copiar arquivos/diretórios locais, pois é mais transparente. Use `ADD` apenas se precisar especificamente da funcionalidade de download de URL ou descompactação automática de arquivos tar locais. Para downloads, `RUN curl/wget` geralmente oferece mais controle.
3.  **`WORKDIR`:** A instrução `WORKDIR` define o diretório de trabalho padrão para todas as instruções subsequentes (`RUN`, `CMD`, `ENTRYPOINT`, `COPY`, `ADD`) no `Dockerfile`. Se o diretório não existir, ele será criado.
4.  **Diferença `CMD` vs. `ENTRYPOINT` (argumentos `docker run`):**
    *   `CMD`: Se você passar argumentos para `docker run <imagem> [argumentos]`, esses argumentos **substituirão completamente** o `CMD` definido no `Dockerfile`.
    *   `ENTRYPOINT`: Se você passar argumentos para `docker run <imagem> [argumentos]`, esses argumentos serão **anexados como parâmetros** ao `ENTRYPOINT` definido no `Dockerfile`. O `ENTRYPOINT` em si não é sobrescrito, a menos que se use a flag `--entrypoint`.
5.  **Minimizar camadas:** É uma boa prática minimizar o número de camadas para:
    *   **Reduzir o tamanho final da imagem:** Menos camadas podem significar uma imagem menor, especialmente se camadas intermediárias não forem otimizadas (ex: não limpando caches).
    *   **Melhorar a performance de build (potencialmente):** Embora o cache ajude, um número excessivo de camadas pode adicionar alguma sobrecarga.
    *   **Simplificar a imagem:** Menos camadas podem tornar a imagem mais fácil de entender e gerenciar.

Parabéns por construir sua primeira imagem Docker! Na Parte 3, exploraremos como gerenciar dados persistentes com Volumes e como configurar redes para seus contêineres.
