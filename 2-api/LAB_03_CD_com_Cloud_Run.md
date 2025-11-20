# Guia do Laboratório: Parte 3 - CD com Docker Hub e Cloud Run

Esta é a parte final do nosso guia. Vamos estender nosso pipeline para não apenas construir a imagem, mas também enviá-la para um local de armazenamento central (um registro de contêiner) e, em seguida, implantá-la em uma URL pública usando uma plataforma serverless.

## Parte 3: Implantação Contínua (CD) - Enviando para o Docker Hub

**Objetivo:** Estender nosso pipeline para enviar a imagem construída para o Docker Hub, um registro de contêiner que exploramos na Parte 4 do laboratório de Docker.

---

### Tarefa 3.1: Configure os Segredos do GitHub para o Docker Hub

Precisamos dar permissão ao nosso workflow do GitHub Actions para fazer login na nossa conta do Docker Hub. Fazemos isso de forma segura usando os Segredos do GitHub. **Nunca escreva suas senhas ou tokens diretamente no arquivo do workflow!**

1.  **Crie uma Conta no Docker Hub:** Se você não tiver uma, inscreva-se em [hub.docker.com](https://hub.docker.com/).
2.  **Crie um Token de Acesso Pessoal (PAT):**
    - No Docker Hub, vá para `Account Settings > Security`.
    - Clique em "New Access Token", dê um nome (ex: `github-actions-token`), defina as permissões como "Read, Write, Delete" e clique em "Generate".
    - **Copie o token imediatamente.** Você não poderá vê-lo novamente.
3.  **Crie os Segredos no Repositório do GitHub:**
    - No seu repositório GitHub, vá para `Settings > Secrets and variables > Actions`.
    - Clique em "New repository secret".
    - Crie um segredo chamado `DOCKERHUB_USERNAME` e cole seu nome de usuário do Docker Hub como valor.
    - Crie outro segredo chamado `DOCKERHUB_TOKEN` e cole o PAT do Docker Hub que você acabou de gerar como valor.

---

### Tarefa 3.2: Atualize o Workflow para Enviar a Imagem

Agora vamos modificar o job `build` no `ci.yml` para usar esses segredos para fazer login e enviar a imagem.

1.  **Adicione um Passo de Login:** Antes do passo `Build Docker image`, adicione um novo passo para fazer login no Docker Hub.
2.  **Modifique o Passo de Build & Push:**
    - Altere `push: false` para `push: true`.
    - Atualize as `tags` para nomear a imagem de acordo com o formato do Docker Hub: `<username>/<repository>:<tag>`. Usaremos duas tags: `latest` para a versão mais recente e o SHA do commit do Git para um identificador de versão único.
3.  **Adicione uma Condição:** Queremos enviar a imagem apenas quando fazemos merge na branch `main`, não em cada verificação de pull request. Adicionaremos uma condição `if` aos passos de login e push para garantir isso.

Consulte o arquivo `2-api/src/.github/workflows/ci.yml` e implemente as alterações descritas acima.

## Parte 4: Implantando na Nuvem (Google Cloud Run)

**Objetivo:** Concluir o pipeline de CD implantando automaticamente nosso contêiner do registro para uma URL pública e acessível usando uma plataforma serverless.

### Contexto: O que é o Google Cloud Run?

O Google Cloud Run é uma plataforma de contêineres "serverless". Isso significa:
- Você fornece uma imagem de contêiner.
- Ele executa o contêiner para você.
- Ele escala automaticamente o número de contêineres em execução para cima ou para baixo com base no tráfego (até zero, para que você não pague nada se ninguém estiver usando).
- Você não precisa gerenciar servidores, sistemas operacionais ou patches.

---

### Tarefa 4.1: Prepare seu Ambiente no Google Cloud

> **Nota:** Esta parte requer uma conta na Google Cloud Platform (GCP) com uma conta de faturamento associada. Novos usuários geralmente recebem créditos gratuitos.

1.  **Crie um Projeto GCP:** Vá para o [Console do GCP](https://console.cloud.google.com/) e crie um novo projeto.
2.  **Habilite as APIs:** Em seu projeto, você precisa habilitar as APIs que permitem que o GitHub Actions trabalhe com o Cloud Run e outros serviços. Habilite:
    - **Cloud Run API**
    - **Artifact Registry API** (mesmo usando o Docker Hub, o Cloud Run frequentemente o usa para staging)
    - **Cloud Build API**
3.  **Crie uma Conta de Serviço (SA):** Uma conta de serviço é um tipo especial de conta do Google destinada a representar um usuário não humano (como nosso workflow do GitHub Actions).
    - No Console do GCP, vá para `IAM & Admin > Service Accounts`.
    - Crie uma nova conta de serviço (ex: `github-actions-deployer`).
    - **Conceda a ela os seguintes papéis:**
        - `Cloud Run Admin` (para gerenciar serviços do Cloud Run)
        - `Storage Admin` (necessário para o processo de implantação)
        - `Service Account User` (para permitir que a SA atue em seu próprio nome)
4.  **Crie uma Chave de Conta de Serviço:** Precisamos gerar uma senha (um arquivo de chave JSON) para nossa conta de serviço.
    - Encontre sua SA recém-criada, clique nela, vá para a aba "Keys".
    - Clique em "Add Key" -> "Create new key".
    - Escolha **JSON** como o tipo e clique em "Create". Um arquivo JSON será baixado para o seu computador. Mantenha-o seguro.

---

### Tarefa 4.2: Configure os Segredos do GitHub para o GCP

Assim como no Docker Hub, armazenaremos nossas credenciais do GCP de forma segura nos Segredos do GitHub.

1.  Nos segredos do seu repositório GitHub, crie um novo segredo `GCP_PROJECT_ID` e defina seu valor como o ID do seu Projeto GCP.
2.  Crie outro segredo, `GCP_SA_KEY`. Abra o arquivo de chave JSON que você baixou do GCP, copie **todo o seu conteúdo** e cole-o no valor deste segredo.

---

### Tarefa 4.3: Adicione um Job de Deploy ao Workflow

Adicionaremos um job final de `deploy` ao nosso arquivo `ci.yml`.

1.  Este job deve ter `needs: build` para ser executado após o sucesso do build.
2.  Ele só deve ser executado em pushes para a branch `main`.
3.  **Passo 1: Autenticar no GCP.** Use a action `google-github-actions/auth` com os segredos que você acabou de criar para fazer login no Google Cloud.
4.  **Passo 2: Implantar no Cloud Run.** Use a action `google-github-actions/deploy-cloudrun`.
    - Aponte para a imagem que enviamos para o Docker Hub (ex: `image: docker.io/${{ secrets.DOCKERHUB_USERNAME }}/fastapi-lab:latest`).
    - Dê um nome ao seu serviço (ex: `fastapi-lab-service`).
    - Especifique a região do GCP onde você deseja implantar (ex: `us-central1`).

---

### Tarefa 4.4: Acione a Implantação e Verifique

- Faça o commit e o push do seu `ci.yml` final para a branch `main`.
- Vá para a aba "Actions" no seu repositório GitHub e observe o pipeline em execução.
- Se tudo for bem-sucedido, o log do job `deploy` conterá a URL pública do seu serviço do Cloud Run. Clique nela e você deverá ver sua aplicação rodando ao vivo na internet!

---

Parabéns! Você construiu com sucesso um pipeline completo de CI/CD para uma aplicação web containerizada, desde o desenvolvimento local até a implantação automatizada na nuvem.
