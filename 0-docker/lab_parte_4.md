# Laboratório Docker - Parte 4: Gerenciamento Avançado e Próximos Passos

Bem-vindo à última parte do nosso laboratório Docker! Nas seções anteriores, cobrimos os fundamentos, a construção de imagens com Dockerfiles, e o gerenciamento de volumes e redes. Nesta parte, vamos explorar algumas operações de gerenciamento mais avançadas, como versionar e compartilhar imagens, limpar recursos não utilizados, e interagir com contêineres em execução. Também daremos uma breve olhada em como aplicações multi-contêiner são estruturadas.

## Objetivos

*   Aprender a marcar (tag) imagens Docker para versionamento.
*   Enviar (push) imagens para o Docker Hub.
*   Limpar recursos Docker não utilizados (contêineres, imagens, volumes, redes).
*   Executar comandos dentro de contêineres em execução com `docker exec`.
*   Entender o conceito básico de aplicações multi-contêiner e a necessidade de ferramentas como Docker Compose.

## 1. Gerenciamento de Imagens: Tags e Docker Hub

Quando você constrói uma imagem, é uma boa prática versioná-la usando tags. Isso permite que você mantenha diferentes versões da sua imagem e reverta para versões anteriores se necessário. O Docker Hub é um registro público (e também oferece repositórios privados) onde você pode armazenar e compartilhar suas imagens Docker.

### 1.1 Marcando (Tagging) Imagens

O comando `docker tag` cria um alias (uma nova tag) para uma imagem existente. O formato comum para enviar ao Docker Hub é `<seu_usuario_dockerhub>/<nome_repositorio>:<tag>`.

**Mão na Massa:**

1.  **Construa (ou use) uma imagem:**
    Se você ainda tem a imagem `meu-servidor-web:1.0` da Parte 2, ótimo. Caso contrário, recrie-a ou use qualquer outra imagem que você tenha construído.
    ```bash
    # Exemplo, se você removeu:
    # cd caminho/para/meu-app-nginx (da Parte 2)
    # docker build -t meu-servidor-web:1.0 .
    docker images # Verifique se a imagem existe
    ```

2.  **Faça login no Docker Hub:**
    Você precisará de uma conta no Docker Hub. Se não tiver, crie uma em [hub.docker.com](https://hub.docker.com/).
    ```bash
    docker login
    ```
    Siga as instruções para inserir seu nome de usuário e senha.

3.  **Marque sua imagem:**
    Substitua `<seu_usuario_dockerhub>` pelo seu nome de usuário real do Docker Hub.
    ```bash
    docker tag meu-servidor-web:1.0 <seu_usuario_dockerhub>/meu-servidor-web:1.0
    docker tag meu-servidor-web:1.0 <seu_usuario_dockerhub>/meu-servidor-web:latest # Opcional, para marcar como a mais recente
    ```
    Verifique as imagens novamente:
    ```bash
    docker images
    ```
    Você verá as novas tags apontando para o mesmo IMAGE ID.

### 1.2 Enviando (Pushing) Imagens para o Docker Hub

Depois de marcar sua imagem com o prefixo do seu nome de usuário, você pode enviá-la para o Docker Hub.
```bash
docker push <seu_usuario_dockerhub>/meu-servidor-web:1.0
docker push <seu_usuario_dockerhub>/meu-servidor-web:latest # Se você criou a tag 'latest'
```
Após o push, você poderá ver sua imagem no seu perfil no site do Docker Hub. Outras pessoas agora podem baixar e usar sua imagem com `docker pull <seu_usuario_dockerhub>/meu-servidor-web:1.0`.

## 2. Limpando Recursos Docker

Com o tempo, você pode acumular muitos contêineres parados, imagens não utilizadas (especialmente as "dangling" - sem tag), volumes órfãos e redes não utilizadas. É importante limpar esses recursos para liberar espaço em disco.

### 2.1 Removendo Contêineres Parados
Já vimos `docker rm <id_container>`. Para remover todos os contêineres parados:
```bash
docker container prune
# Ou de forma mais antiga e específica:
# docker rm $(docker ps -aq -f status=exited)
```
O comando `docker container prune` pedirá confirmação.

### 2.2 Removendo Imagens Não Utilizadas (Dangling)
Imagens "dangling" são camadas de imagem que não têm relação com nenhuma imagem marcada.
```bash
docker image prune
```
Para remover todas as imagens não utilizadas (não apenas as dangling, mas aquelas que não são usadas por nenhum contêiner):
```bash
docker image prune -a
```
**Cuidado:** `-a` removerá imagens que você pode querer manter, mesmo que não estejam atualmente em uso por um contêiner.

### 2.3 Removendo Volumes Não Utilizados
Volumes não são removidos automaticamente quando os contêineres que os utilizam são removidos (exceto volumes anônimos com `docker run --rm`).
```bash
docker volume prune
```

### 2.4 Removendo Redes Não Utilizadas
```bash
docker network prune
```

### 2.5 Limpeza Geral do Sistema
O comando `docker system prune` é um atalho para remover:
*   Todos os contêineres parados
*   Todas as redes não utilizadas
*   Todas as imagens dangling
*   Todo o cache de build
```bash
docker system prune
```
Para uma limpeza mais agressiva, incluindo volumes não utilizados e todas as imagens não utilizadas (não apenas dangling):
```bash
docker system prune -a --volumes
```
**Use com cautela!**

**Mão na Massa:**
Experimente os comandos `prune` para limpar seu sistema. Verifique o espaço em disco antes e depois, se possível.
```bash
docker system df # Mostra o uso de espaço pelo Docker
docker system prune
docker system df # Verifique novamente
```

## 3. Interagindo com Contêineres em Execução: `docker exec`

O comando `docker exec` permite executar um comando dentro de um contêiner que já está em execução. Isso é útil para depuração, inspecionar o estado interno, ou executar tarefas administrativas.

**Mão na Massa:**

1.  **Execute um contêiner Nginx (se não tiver um rodando):**
    ```bash
    docker run -d --name meu-nginx-exec -p 8084:80 nginx
    ```

2.  **Liste os arquivos no diretório raiz do Nginx dentro do contêiner:**
    ```bash
    docker exec meu-nginx-exec ls /usr/share/nginx/html
    ```
    Você verá `index.html` e `50x.html`.

3.  **Abra um shell interativo dentro do contêiner:**
    ```bash
    docker exec -it meu-nginx-exec bash
    ```
    *   `-i`: Modo interativo (mantém o STDIN aberto).
    *   `-t`: Aloca um pseudo-TTY (terminal).
    *   `bash`: O comando a ser executado (neste caso, o shell Bash).

    Agora você está dentro do contêiner! Experimente alguns comandos:
    ```bash
    # Dentro do contêiner
    ls /
    cd /usr/share/nginx/html
    cat index.html
    # Tente instalar algo (pode não funcionar dependendo da imagem base e permissões)
    # apt-get update && apt-get install -y curl # Exemplo, Nginx Alpine não usa apt-get
    exit # Para sair do shell do contêiner
    ```
    **Nota:** Imagens baseadas em Alpine Linux (como `nginx:alpine`) usam `ash` como shell padrão e `apk` como gerenciador de pacotes, em vez de `bash` e `apt-get`. Se `bash` não funcionar, tente `docker exec -it meu-nginx-exec sh`.

4.  **Limpeza:**
    ```bash
    docker stop meu-nginx-exec
    docker rm meu-nginx-exec
    ```

## 4. Introdução a Aplicações Multi-Contêiner

Muitas aplicações reais são compostas por múltiplos serviços que precisam interagir. Por exemplo, uma aplicação web pode ter:
*   Um contêiner para o frontend (ex: React, Angular, Vue).
*   Um contêiner para o backend/API (ex: Node.js, Python/Flask, Java/Spring).
*   Um contêiner para o banco de dados (ex: PostgreSQL, MongoDB).

```mermaid
graph TD
    Usuario -- "HTTP Request" --> Frontend_Container["Contêiner Frontend (Nginx/Node)"]
    Frontend_Container -- "API Call" --> Backend_Container["Contêiner Backend (Python/Java/Node)"]
    Backend_Container -- "DB Query" --> Database_Container["Contêiner Banco de Dados (Postgres/MySQL)"]

    subgraph Rede_Customizada ["Rede Docker Customizada (ex: minha_app_rede)"]
        Frontend_Container
        Backend_Container
        Database_Container
    end

    Database_Container -- Persistência --> Volume_DB["Volume Nomeado para Dados do BD"]

    style Rede_Customizada fill:#lightblue,stroke:#333,stroke-width:2px
    style Volume_DB fill:#lightgreen,stroke:#333,stroke-width:2px
```

**Como gerenciar isso com Docker?**

1.  **Rede Personalizada:** Crie uma rede bridge personalizada (como vimos na Parte 3) para que os contêineres possam se comunicar usando seus nomes de serviço (ex: o backend pode acessar o banco de dados pelo nome `database`).
2.  **Volumes:** Use volumes nomeados para persistir os dados do banco de dados.
3.  **Ordem de Inicialização e Dependências:** Alguns contêineres podem depender de outros (ex: o backend precisa que o banco de dados esteja pronto).
4.  **Configuração:** Cada contêiner pode precisar de variáveis de ambiente específicas.

Gerenciar tudo isso manualmente com comandos `docker run` pode se tornar complexo. É aqui que ferramentas como o **Docker Compose** entram.

**Docker Compose** é uma ferramenta para definir e executar aplicações Docker multi-contêiner. Você usa um arquivo YAML (geralmente `docker-compose.yml`) para configurar os serviços, redes e volumes da sua aplicação. Com um único comando (`docker-compose up`), você pode iniciar e interconectar todos os seus serviços.

Embora um laboratório completo sobre Docker Compose esteja além do escopo desta introdução, é o próximo passo natural após dominar os comandos Docker individuais.

**Exemplo conceitual de um `docker-compose.yml` (não para executar agora):**
```yaml
version: '3.8' # Especifica a versão do formato do arquivo Compose

services:
  webapp: # Nome do serviço frontend/backend
    build: ./meu-app # Caminho para o Dockerfile da aplicação
    ports:
      - "5000:5000" # Mapeia porta do host para o contêiner
    networks:
      - app-net
    depends_on: # Garante que o banco de dados inicie antes
      - database

  database: # Nome do serviço do banco de dados
    image: postgres:13-alpine # Usa uma imagem do Docker Hub
    volumes:
      - db-data:/var/lib/postgresql/data # Volume para persistir dados
    environment: # Variáveis de ambiente para o banco de dados
      POSTGRES_USER: meuusuario
      POSTGRES_PASSWORD: minhasenha
    networks:
      - app-net

volumes:
  db-data: # Define o volume nomeado

networks:
  app-net: # Define a rede personalizada
    driver: bridge
```

## 5. Questionário

1.  Qual comando você usaria para enviar uma imagem local chamada `meu-app:1.0` para o seu repositório no Docker Hub, assumindo que seu nome de usuário é `joao_silva`? (Mostre o comando `tag` e o `push`).
2.  O que o comando `docker system prune -a --volumes` faz? Por que ele deve ser usado com cautela?
3.  Você tem um contêiner chamado `api_servico` rodando em modo detached. Como você executaria o comando `env` dentro deste contêiner para ver suas variáveis de ambiente, sem parar o contêiner?
4.  Por que o Docker Compose é útil para aplicações que consistem em múltiplos contêineres?
5.  Se você tem uma imagem `nginx:latest` e também uma `nginx:1.25-alpine` localmente, e ambas não são usadas por nenhum contêiner, qual delas seria removida por `docker image prune` e qual por `docker image prune -a`?

## 6. Respostas

1.  **Enviar imagem para Docker Hub (`joao_silva/meu-app:1.0`):**
    Primeiro, faça o login: `docker login`
    Depois, marque a imagem:
    ```bash
    docker tag meu-app:1.0 joao_silva/meu-app:1.0
    ```
    Então, envie a imagem:
    ```bash
    docker push joao_silva/meu-app:1.0
    ```
2.  **`docker system prune -a --volumes`:**
    Este comando remove:
    *   Todos os contêineres parados.
    *   Todas as redes não utilizadas por pelo menos um contêiner.
    *   **Todas** as imagens não utilizadas por pelo menos um contêiner (não apenas as dangling).
    *   **Todos** os volumes não utilizados por pelo menos um contêiner.
    *   Todo o cache de build.
    Deve ser usado com cautela porque a flag `-a` para imagens e a inclusão de `--volumes` podem remover dados e imagens que você ainda pode querer usar, mesmo que não estejam atualmente associados a um contêiner em execução.
3.  **Executar `env` em `api_servico`:**
    ```bash
    docker exec api_servico env
    ```
    (Se precisar de um terminal interativo para explorar mais, seria `docker exec -it api_servico bash` e depois rodar `env` dentro do shell).
4.  **Utilidade do Docker Compose:**
    Docker Compose simplifica o gerenciamento de aplicações multi-contêiner ao permitir que você defina todos os serviços, redes, volumes e suas interdependências em um único arquivo YAML. Com comandos simples como `docker-compose up` e `docker-compose down`, você pode iniciar, parar e gerenciar toda a pilha da aplicação de forma coesa, em vez de executar múltiplos comandos `docker run`, `docker network create`, etc., manualmente.
5.  **Remoção de `nginx:latest` vs `nginx:1.25-alpine` com `prune`:**
    *   `docker image prune`: Este comando remove apenas imagens "dangling" (imagens sem tags que não são referenciadas por nenhuma imagem marcada e não são usadas por contêineres). Se `nginx:latest` e `nginx:1.25-alpine` são imagens regularmente marcadas (não dangling), nenhuma delas seria removida por `docker image prune` (a menos que fossem camadas intermediárias de um build falho que se tornaram dangling).
    *   `docker image prune -a`: Este comando remove **todas** as imagens que não estão sendo usadas por pelo menos um contêiner (parado ou em execução). Portanto, se nem `nginx:latest` nem `nginx:1.25-alpine` estiverem sendo usadas por algum contêiner, **ambas** seriam removidas por `docker image prune -a`.

Parabéns por concluir este laboratório introdutório de Docker! Você agora tem uma base sólida para continuar explorando o vasto ecossistema de contêineres. Próximos passos podem incluir aprender Docker Compose em detalhes, explorar orquestradores como Kubernetes, ou aprofundar-se em tópicos de segurança e otimização de imagens.
