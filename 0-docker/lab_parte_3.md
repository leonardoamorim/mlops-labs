# Laboratório Docker - Parte 3: Volumes e Redes

Nas partes anteriores, aprendemos a executar contêineres e a construir nossas próprias imagens. Agora, vamos focar em dois aspectos cruciais para aplicações contêinerizadas: como persistir dados com **Volumes** e como permitir a comunicação entre contêineres e o mundo externo usando **Redes Docker**.

## Objetivos

*   Entender a necessidade de persistência de dados em contêineres.
*   Aprender sobre os diferentes tipos de Volumes Docker (Nomeados, Bind Mounts, Anônimos, `tmpfs`).
*   Praticar a criação e o gerenciamento de volumes.
*   Compreender os diferentes tipos de drivers de rede Docker (`bridge`, `host`, `none`).
*   Praticar a criação e o gerenciamento de redes Docker.
*   Conectar contêineres em redes personalizadas e realizar mapeamento de portas.

## 1. Volumes Docker: Persistindo Dados

Por padrão, o sistema de arquivos de um contêiner é efêmero. Isso significa que quaisquer dados gravados diretamente na camada gravável do contêiner são **perdidos** quando o contêiner é removido. Para aplicações que precisam armazenar dados de forma persistente (como bancos de dados, uploads de usuários, logs importantes), precisamos de uma solução: os **Volumes Docker**.

Volumes são o mecanismo preferencial para persistir dados gerados e usados por contêineres Docker. Eles são gerenciados pelo Docker e existem fora do ciclo de vida do contêiner.

```mermaid
graph TD
    subgraph Docker_Host ["Docker Host"]
        direction LR
        Docker_Managed_Area["/var/lib/docker/volumes"] --> Volume_Nomeado["Volume Nomeado (dados_app)"]
        Host_FS["/caminho/no/host"] --> Bind_Mount_Dir["Diretório Bind Mount"]
        RAM_Host["Memória RAM do Host"] --> Tmpfs_Mount["tmpfs Mount"]
    end

    subgraph Container_A ["Contêiner A"]
        direction TB
        App_A["Aplicação A"] --> Ponto_Montagem_A1["/app/data"]
        App_A --> Ponto_Montagem_A2["/app/config"]
        App_A --> Ponto_Montagem_A3["/app/temp"]
    end

    Volume_Nomeado -- "Montado em" --> Ponto_Montagem_A1
    Bind_Mount_Dir -- "Montado em" --> Ponto_Montagem_A2
    Tmpfs_Mount -- "Montado em" --> Ponto_Montagem_A3

    style Docker_Managed_Area fill:#lightgrey
    style Host_FS fill:#lightgrey
    style RAM_Host fill:#lightgrey
```

### 1.1 Tipos de Volumes

Existem principalmente três tipos de montagens para persistir ou disponibilizar dados para contêineres:

1.  **Volumes Nomeados (Named Volumes):**
    *   **Criação:** `docker volume create meu-volume` ou automaticamente com `docker run -v meu-volume:/caminho/no/container`.
    *   **Gerenciamento:** Totalmente gerenciados pelo Docker. Os dados são armazenados em uma parte do sistema de arquivos do host gerenciada pelo Docker (geralmente em `/var/lib/docker/volumes/` no Linux).
    *   **Persistência:** Os dados persistem mesmo se o contêiner for removido.
    *   **Uso:** **Recomendado para a maioria dos casos de uso** onde a aplicação precisa armazenar dados, como bancos de dados, arquivos de configuração que podem ser modificados pela aplicação, etc. São portáteis e fáceis de fazer backup ou migrar.

2.  **Bind Mounts:**
    *   **Criação:** `docker run -v /caminho/no/host:/caminho/no/container`.
    *   **Gerenciamento:** O arquivo ou diretório no host é montado diretamente no contêiner. O Docker não gerencia esses dados; eles são controlados pelo usuário ou processos no host.
    *   **Persistência:** Os dados persistem no sistema de arquivos do host.
    *   **Uso:**
        *   Compartilhar arquivos de configuração do host para o contêiner.
        *   Montar código-fonte do host no contêiner durante o desenvolvimento para live-reloading.
        *   Acessar arquivos de log ou outros dados gerados no host.
    *   **Cuidado:** Podem surgir problemas de permissão se o UID/GID do usuário no host não corresponder ao do usuário dentro do contêiner. Alterações no host refletem imediatamente no contêiner e vice-versa.

3.  **Volumes Anônimos (Anonymous Volumes):**
    *   **Criação:** Se você especificar um caminho no contêiner com `-v /caminho/no/container` (sem um nome de volume antes dos dois pontos) ou usar a instrução `VOLUME /caminho/no/container` no Dockerfile, e não montar um volume nomeado ou bind mount nesse caminho, o Docker cria um volume anônimo.
    *   **Gerenciamento:** Gerenciados pelo Docker, mas recebem um nome de hash aleatório.
    *   **Persistência:** Persistem após a remoção do contêiner, mas são mais difíceis de referenciar e gerenciar devido aos nomes aleatórios.
    *   **Uso:** Menos comuns para dados críticos devido à dificuldade de gerenciamento.

4.  **`tmpfs` Mounts (Não persistente):**
    *   **Criação:** `docker run --tmpfs /caminho/no/container` ou `--mount type=tmpfs,destination=/caminho/no/container`.
    *   **Funcionamento:** Monta um sistema de arquivos temporário na memória RAM do host, não no disco.
    *   **Persistência:** **Não persistente.** Os dados são perdidos quando o contêiner para.
    *   **Uso:** Para dados temporários, sensíveis que não devem ser escritos em disco, ou para operações de I/O de alta performance onde a perda de dados ao parar o contêiner é aceitável (ex: caches).

### 1.2 Comandos de Volume

*   `docker volume create <nome-do-volume>`: Cria um volume nomeado.
*   `docker volume ls`: Lista todos os volumes Docker.
*   `docker volume inspect <nome-do-volume>`: Exibe detalhes sobre um volume, incluindo seu ponto de montagem no host.
*   `docker volume rm <nome-do-volume>`: Remove um volume. (Um volume não pode ser removido se estiver em uso por um contêiner).
*   `docker volume prune`: Remove todos os volumes locais não utilizados.

## 2. Mão na Massa: Trabalhando com Volumes

### 2.1 Usando um Volume Nomeado com Nginx

Vamos criar um volume nomeado para persistir a página `index.html` de um servidor Nginx.

1.  **Crie um volume nomeado:**
    ```bash
    docker volume create nginx-data
    docker volume ls
    ```

2.  **Execute um contêiner Nginx montando este volume:**
    Vamos primeiro executar um Nginx para que ele popule o volume com seus arquivos padrão.
    ```bash
    docker run -d --name meu-nginx-volume -p 8081:80 -v nginx-data:/usr/share/nginx/html nginx:latest
    ```
    *   `-v nginx-data:/usr/share/nginx/html`: Monta o volume `nginx-data` no diretório `/usr/share/nginx/html` dentro do contêiner, que é onde o Nginx armazena seus arquivos web.

3.  **Acesse o Nginx:**
    Abra `http://localhost:8081` no seu navegador. Você verá a página padrão do Nginx.

4.  **Modifique o conteúdo do volume (indiretamente):**
    Vamos parar e remover o contêiner. Os dados no volume `nginx-data` permanecerão.
    ```bash
    docker stop meu-nginx-volume
    docker rm meu-nginx-volume
    ```
    Agora, vamos executar um contêiner temporário (como `ubuntu`) para modificar o `index.html` dentro do volume `nginx-data`.
    ```bash
    docker run --rm -it -v nginx-data:/mnt/nginx_html ubuntu bash
    ```
    Dentro do contêiner Ubuntu (você estará no prompt bash):
    ```bash
    # Navegue até o ponto de montagem do volume
    cd /mnt/nginx_html
    ls
    # Você verá os arquivos padrão do Nginx (index.html, 50x.html)
    # Vamos sobrescrever o index.html
    echo "<h1>Dados Persistidos com Volume!</h1>" > index.html
    cat index.html
    exit
    ```

5.  **Execute um novo contêiner Nginx usando o mesmo volume:**
    ```bash
    docker run -d --name meu-nginx-volume-2 -p 8082:80 -v nginx-data:/usr/share/nginx/html nginx:latest
    ```

6.  **Acesse o Nginx novamente:**
    Abra `http://localhost:8082` no seu navegador. Agora você deverá ver a mensagem "Dados Persistidos com Volume!". Isso demonstra que os dados foram persistidos no volume `nginx-data`.

7.  **Limpeza:**
    ```bash
    docker stop meu-nginx-volume-2
    docker rm meu-nginx-volume-2
    docker volume rm nginx-data
    ```

### 2.2 Usando um Bind Mount para Desenvolvimento

Bind mounts são úteis para desenvolvimento, permitindo que você edite código no seu host e veja as alterações refletidas imediatamente no contêiner.

1.  **Crie um diretório e um arquivo `index.html` no seu host:**
    ```bash
    mkdir meu-site-dev
    cd meu-site-dev
    echo "<h1>Desenvolvimento com Bind Mount!</h1>" > index.html
    ```

2.  **Execute um contêiner Nginx com um bind mount:**
    Ainda dentro do diretório `meu-site-dev`:
    ```bash
    # No Linux/macOS:
    docker run -d --name nginx-dev -p 8083:80 -v "$(pwd)":/usr/share/nginx/html nginx:latest
    # No Windows (PowerShell):
    # docker run -d --name nginx-dev -p 8083:80 -v "${PWD}:/usr/share/nginx/html" nginx:latest
    # No Windows (CMD):
    # docker run -d --name nginx-dev -p 8083:80 -v "%cd%:/usr/share/nginx/html" nginx:latest
    ```
    *   `"$(pwd)"` (ou `${PWD}` ou `%cd%`) refere-se ao diretório atual no host.
    *   Isso monta o diretório `meu-site-dev` do seu host em `/usr/share/nginx/html` dentro do contêiner.

3.  **Acesse e modifique:**
    *   Abra `http://localhost:8083`. Você verá "Desenvolvimento com Bind Mount!".
    *   Agora, no seu host, edite o arquivo `meu-site-dev/index.html`. Mude o texto para, por exemplo, "<h1>Alterado!</h1>".
    *   Atualize a página no navegador (`http://localhost:8083`). A alteração deve aparecer imediatamente!

4.  **Limpeza:**
    ```bash
    docker stop nginx-dev
    docker rm nginx-dev
    cd ..
    # rm -rf meu-site-dev # Cuidado ao remover diretórios
    ```

## 3. Redes Docker: Conectando Contêineres

Redes Docker permitem que contêineres se comuniquem entre si e com o mundo externo, mantendo o isolamento quando necessário.

```mermaid
graph TD
    subgraph Host_Machine ["Host (Sua Máquina)"]
        direction LR
        NIC_Host["Interface de Rede Física"]
        Docker0_Bridge["docker0 (Bridge Padrão)"]
        Custom_Bridge["Rede Bridge Custom (ex: minha_rede)"]
    end

    Internet -- "via NIC_Host & iptables NAT" --> Docker0_Bridge
    Internet -- "via NIC_Host & iptables NAT" --> Custom_Bridge

    subgraph Container_A ["Contêiner A"]
        App_A["App A"]
    end
    subgraph Container_B ["Contêiner B"]
        App_B["App B"]
    end

    Container_A -- "Conectado via IP" --> Docker0_Bridge
    Container_B -- "Conectado via IP/Nome" --> Custom_Bridge

    NIC_Host <--> Internet
    Docker0_Bridge -- Isola --> Container_A
    Custom_Bridge -- "Isola e permite DNS" --> Container_B
    Container_A <-. "Comunicação pode ser limitada na bridge padrão" .-> Container_B
```

### 3.1 Tipos de Drivers de Rede

*   **`bridge` (Padrão):**
    *   Quando o Docker é instalado, ele cria uma rede bridge padrão chamada `docker0` (ou similar). Contêineres conectados a esta rede recebem um IP de uma sub-rede privada.
    *   Eles podem se comunicar entre si usando seus IPs internos.
    *   Para acessar contêineres de fora do host, você precisa mapear portas (`-p`).
    *   **Resolução de Nomes:** A rede `bridge` padrão **não** suporta resolução de nomes automática entre contêineres pelo nome do contêiner. Você precisaria usar IPs.
    *   **Redes Bridge Personalizadas:** É **altamente recomendado** criar suas próprias redes bridge (`docker network create minha-rede`). Contêineres na mesma rede bridge personalizada **suportam** resolução de nomes automática pelo nome do contêiner.

*   **`host`:**
    *   O contêiner compartilha a pilha de rede do host diretamente. Não há isolamento de rede. O contêiner usa o IP e as portas do host.
    *   Não é necessário usar `-p`. Se a aplicação no contêiner escuta na porta 80, ela estará acessível na porta 80 do host.
    *   **Riscos:** Pode causar conflitos de porta com serviços do host. Remove o isolamento de rede. Geralmente não recomendado para produção.

*   **`none`:**
    *   O contêiner é criado sem interfaces de rede (exceto a de loopback). Fica completamente isolado da rede.

*   **`overlay`:**
    *   Usado em clusters Docker Swarm para permitir comunicação entre contêineres em diferentes hosts.

*   **`macvlan`:**
    *   Permite atribuir um endereço MAC a um contêiner, fazendo-o aparecer como um dispositivo físico na rede local do host.

### 3.2 Comandos de Rede

*   `docker network ls`: Lista todas as redes Docker.
*   `docker network create <nome-da-rede>`: Cria uma nova rede (bridge por padrão).
*   `docker network inspect <nome-da-rede>`: Exibe detalhes sobre uma rede.
*   `docker network connect <nome-da-rede> <nome-do-container>`: Conecta um contêiner em execução a uma rede.
*   `docker network disconnect <nome-da-rede> <nome-do-container>`: Desconecta um contêiner de uma rede.
*   `docker network rm <nome-da-rede>`: Remove uma rede (não pode estar em uso).

## 4. Mão na Massa: Trabalhando com Redes

### 4.1 Criando e Usando uma Rede Bridge Personalizada

1.  **Crie uma rede bridge personalizada:**
    ```bash
    docker network create minha-app-rede
    docker network ls
    ```

2.  **Execute dois contêineres Nginx nesta rede:**
    ```bash
    docker run -d --name srv1 --network minha-app-rede nginx:latest
    docker run -d --name srv2 --network minha-app-rede nginx:latest
    ```
    *   `--network minha-app-rede`: Conecta os contêineres à rede criada.

3.  **Teste a comunicação por nome:**
    Conecte-se ao `srv1` e tente pingar `srv2` pelo nome:
    ```bash
    docker exec -it srv1 bash
    ```
    Dentro do contêiner `srv1`:
    ```bash
    # Instalar ping (imagens alpine não vêm com ping por padrão)
    apt-get update && apt-get install -y iputils-ping
    ping srv2
    ```
    Você deverá ver respostas do ping, demonstrando que a resolução de nomes funciona na rede personalizada.
    Digite `exit` para sair do `srv1`.

4.  **Inspecione a rede:**
    ```bash
    docker network inspect minha-app-rede
    ```
    Você verá os contêineres `srv1` e `srv2` listados na seção "Containers", cada um com seu IP.

5.  **Limpeza:**
    ```bash
    docker stop srv1 srv2
    docker rm srv1 srv2
    docker network rm minha-app-rede
    ```

### 4.2 Mapeamento de Portas (Revisão)

Já usamos o mapeamento de portas na Parte 1 e nos exemplos de volumes. A flag `-p <porta_host>:<porta_container>` é crucial para expor serviços de contêineres.

Exemplo: Rodar um Nginx na rede padrão e expor sua porta 80 na porta 8080 do host.
```bash
docker run -d --name nginx-porta -p 8080:80 nginx:latest
```
Acesse `http://localhost:8080`.

Lembre-se:
*   A `<porta_host>` deve estar livre no seu host.
*   A `<porta_container>` é a porta que a aplicação dentro do contêiner está escutando.

Limpeza:
```bash
docker stop nginx-porta
docker rm nginx-porta
```

## 5. Questionário

1.  Por que os volumes são importantes ao trabalhar com contêineres Docker?
2.  Qual é a principal diferença entre um "Volume Nomeado" e um "Bind Mount"? Em que cenário você usaria um Bind Mount?
3.  Se você criar uma rede Docker personalizada do tipo `bridge`, qual benefício principal ela oferece em comparação com a rede `bridge` padrão em termos de comunicação entre contêineres?
4.  O que acontece se você executar um contêiner com `--network host`? Quais são as implicações?
5.  Como você conectaria um contêiner já em execução chamado `meu_container_existente` a uma rede chamada `minha_nova_rede`?

## 6. Respostas

1.  **Importância dos Volumes:** Volumes são importantes porque o sistema de arquivos de um contêiner é efêmero por padrão. Sem volumes, quaisquer dados gravados dentro do contêiner seriam perdidos quando o contêiner fosse removido. Volumes permitem persistir dados importantes (como bancos de dados, configurações, uploads) além do ciclo de vida do contêiner.
2.  **Volume Nomeado vs. Bind Mount:**
    *   **Volume Nomeado:** É gerenciado pelo Docker e armazenado em uma área específica do sistema de arquivos do host controlada pelo Docker. É a forma recomendada para persistir dados da aplicação.
    *   **Bind Mount:** Mapeia um arquivo ou diretório existente no sistema de arquivos do host diretamente para dentro do contêiner. O Docker não gerencia esses dados.
    *   **Cenário para Bind Mount:** Ideal para desenvolvimento (montar código-fonte do host no contêiner para live-reloading), compartilhar arquivos de configuração do host com o contêiner, ou acessar logs/dados que já existem no host.
3.  **Benefício da Rede Bridge Personalizada:** Uma rede bridge personalizada permite a **resolução de nomes automática** entre contêineres conectados a ela usando o nome do contêiner. A rede `bridge` padrão não oferece essa funcionalidade (você precisaria usar IPs).
4.  **`--network host`:**
    *   O contêiner compartilha a pilha de rede do host diretamente. Não há isolamento de rede entre o contêiner e o host.
    *   **Implicações:** O contêiner usa o endereço IP e as portas do host. Não é necessário mapear portas com `-p`. Pode haver conflitos de porta se outro serviço no host (ou outro contêiner em modo host) estiver usando a mesma porta. Remove o benefício do isolamento de rede, o que pode ser um risco de segurança.
5.  **Conectar contêiner existente a uma rede:**
    ```bash
    docker network connect minha_nova_rede meu_container_existente
    ```

Com isso, concluímos a Parte 3! Agora você sabe como gerenciar dados e configurar redes para seus contêineres. Na Parte 4, veremos o gerenciamento mais avançado de imagens, limpeza do sistema e uma introdução a aplicações multi-contêiner.
