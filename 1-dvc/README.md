# Laboratório Completo de DVC: Do Básico aos Pipelines

Bem-vindo ao laboratório prático de DVC! Este tutorial foi desenhado para ser uma jornada completa, desde os conceitos fundamentais até a automação de pipelines de Machine Learning.

Ao final deste laboratório, você será capaz de:

-   Versionar grandes conjuntos de dados e modelos de ML.
-   Entender e utilizar o fluxo de trabalho integrado do DVC com o Git.
-   Navegar entre diferentes versões de seus dados e código de forma síncrona.
-   Automatizar seu fluxo de trabalho com DVC Pipelines.
-   Colaborar de forma eficiente em projetos de ciência de dados.

## O Fluxo de Trabalho DVC + Git

O DVC não substitui o Git; ele o complementa. O Git é perfeito para código, mas não para arquivos grandes. O DVC resolve isso:

-   **Git** rastreia o código e os **meta-arquivos** do DVC (pequenos arquivos de texto com informações sobre os dados).
-   **DVC** gerencia os arquivos grandes (datasets, modelos) e os envia para um **armazenamento remoto** (S3, Google Drive, ou até mesmo uma pasta local).

```mermaid
graph TD
    subgraph "Ambiente Local"
        A[Workspace] -->|git add, git commit| B(Histórico Git)
        A -->|dvc add| D(Cache DVC Local)
    end
    subgraph "Ambientes Remotos"
        C(Repositório Git Remoto)
        E(Armazenamento Remoto DVC)
    end

    B -->|git push| C
    D -->|dvc push| E
    C -->|git pull / git clone| A
    E -->|dvc pull| D
```

---

## Parte 1: Configuração Inicial e Primeiro Versionamento

Nesta etapa, configuraremos o projeto, versionaremos nosso primeiro conjunto de dados e o enviaremos para um "armazenamento remoto" local.

**Passos:**

1.  **Inicialize o Git e o DVC** no diretório do seu projeto:
    ```bash
    git init
    dvc init
    ```
    Isso cria os diretórios `.git` e `.dvc`. O DVC também adicionará automaticamente sua pasta de cache (`.dvc/cache`) ao `.gitignore`.

2.  **Crie o script de geração de dados**. Crie um arquivo `mycode.py` com o seguinte conteúdo. Ele gerará a primeira versão dos nossos dados.

3.  **Execute o script** para criar o arquivo `data/sample_data.csv`:
    ```bash
    python mycode.py
    ```

4.  **Configure um armazenamento remoto local**. Para simplificar, usaremos um diretório local chamado `s3_storage` como nosso "bucket S3".
    ```bash
    mkdir s3_storage
    dvc remote add -d myremote ../s3_storage
    ```
    -   `myremote` é o nome que demos ao nosso remoto.
    -   `-d` define este como o remoto padrão.
    -   O caminho `../s3_storage` é relativo ao diretório `.dvc/` dentro do projeto.
    -   Certifique-se que `s3_storage/` está no seu `.gitignore` para não ser enviado ao seu repositório Git.

5.  **Adicione os dados ao DVC**:
    ```bash
    dvc add data
    ```
    Este comando começa a rastrear o diretório `data`. Ele cria o meta-arquivo `data.dvc` e copia os dados para o cache do DVC.

6.  **Adicione as alterações ao Git**. Versionamos o meta-arquivo `data.dvc` e o `.gitignore` que o DVC criou dentro da pasta `data`.
    ```bash
    git add data.dvc data/.gitignore
    git commit -m "v1: Adiciona dados iniciais"
    ```

7.  **Envie tudo para os remotos**:
    ```bash
    dvc push  # Envia os dados do cache DVC para o armazenamento remoto (s3_storage)
    git push   # Envia o código e meta-arquivos para o repositório Git
    ```

Parabéns! Você versionou seu primeiro conjunto de dados.

---

## Parte 2: Modificando Dados e Rastreando Alterações

Vamos simular uma atualização no nosso conjunto de dados.

**Passos:**

1.  **Modifique `mycode.py`**. Descomente a seção "Versão 2" para adicionar uma nova linha ao DataFrame e execute-o novamente.
    ```bash
    python mycode.py
    ```

2.  **Verifique o status do DVC**. O DVC detecta que os dados mudaram.
    ```bash
    dvc status
    # Saída esperada:
    # data:
    #       modified:
    #               data/sample_data.csv
    ```

3.  **Visualize as diferenças**. Para ver o que mudou nos dados, use `dvc diff`.
    ```bash
    dvc diff data
    ```
    Isso mostrará o hash antigo e o novo do arquivo modificado.

4.  **Adicione a nova versão dos dados**:
    ```bash
    dvc add data
    ```
    Isso atualiza o meta-arquivo `data.dvc` com o novo hash.

5.  **Faça o commit no Git**:
    ```bash
    git add data.dvc
    git commit -m "v2: Adiciona linha de David aos dados"
    ```

6.  **Envie as alterações**:
    ```bash
    dvc push
    git push
    ```

---

## Parte 3: Navegando Entre Versões

A mágica do DVC é poder alternar entre as versões dos dados de forma sincronizada com o código.

**Passos:**

1.  **Visualize o histórico de commits** para encontrar o hash da V1.
    ```bash
    git log --oneline
    ```

2.  **Volte para a primeira versão**. Substitua `<hash_v1>` pelo hash do commit "v1: Adiciona dados iniciais".
    ```bash
    git checkout <hash_v1>
    ```
    Isso restaura o `data.dvc` para a sua versão V1. Seus dados, no entanto, ainda não mudaram.

3.  **Sincronize os dados com o DVC**:
    ```bash
    dvc checkout
    ```

4.  **Verifique o arquivo `data/sample_data.csv`**. Ele agora deve conter apenas os dados originais da V1!

5.  Para voltar à versão mais recente, use o nome do seu branch principal (ex: `main` ou `master`):
    ```bash
    git checkout main
    dvc checkout
    ```

---

## Parte 4: Automatizando o Fluxo com DVC Pipelines

Pipelines permitem definir um fluxo de trabalho de várias etapas (ex: processar dados -> treinar modelo), onde o DVC gerencia as dependências e saídas.

**Passos:**

1.  **Crie os scripts e o arquivo de parâmetros**. Para este laboratório, você precisará dos arquivos `src/process.py`, `src/train.py` e `params.yaml`. Crie o diretório `src`:
    ```bash
    mkdir -p src
    ```

2.  **Defina a primeira etapa: `process`**. Esta etapa usará `src/process.py` para processar `data/sample_data.csv` e gerar `data_processed/processed_data.csv`.
    ```bash
    dvc stage add -n process \
                  -p params.yaml:process \
                  -d src/process.py -d data/sample_data.csv \
                  -o data_processed \
                  python src/process.py
    ```
    -   `-n process`: Nome da etapa.
    -   `-p params.yaml:process`: Dependência de um parâmetro. O DVC rastreará a seção `process` do arquivo `params.yaml`.
    -   `-d`: Dependências (scripts, dados de entrada).
    -   `-o data_processed`: Saída (um diretório). O DVC passará a rastrear esta pasta e a adicionará ao `.gitignore`.
    -   `python src/process.py`: O comando a ser executado.

3.  **Defina a segunda etapa: `train`**. Esta etapa depende da saída da anterior.
    ```bash
    dvc stage add -n train \
                  -p params.yaml:train \
                  -d src/train.py -d data_processed \
                  -o models \
                  -M metrics.json \
                  python src/train.py
    ```
    -   `-o models`: O modelo treinado será salvo aqui e rastreado pelo DVC.
    -   `-M metrics.json`: Define um arquivo de métrica. Ele não será versionado pelo DVC, mas pelo Git.

4.  **Inspecione o `dvc.yaml`**. As duas etapas que você definiu estão agora no arquivo `dvc.yaml`. Este arquivo define seu pipeline.

5.  **Execute o pipeline**:
    ```bash
    dvc repro
    ```
    O DVC executará as etapas na ordem correta.

6.  **Commit do pipeline**:
    ```bash
    git add dvc.yaml dvc.lock metrics.json .gitignore
    git commit -m "Cria pipeline de processamento e treino"
    dvc push
    git push
    ```
    `dvc.lock` é gerado pelo DVC para fixar as versões exatas das dependências e saídas.

7.  **A mágica do `dvc repro`**:
    -   Modifique o `mycode.py` para gerar a V3 dos dados (descomente a seção "Versão 3" e a adição da coluna 'Salary').
    -   Execute `python mycode.py`.
    -   Adicione a nova versão dos dados: `dvc add data`.
    -   Agora, execute `dvc repro` novamente.
    -   O DVC detecta que `data/sample_data.csv` mudou e re-executa **automaticamente** todas as etapas dependentes (`process` e `train`). Você não precisa se lembrar do que executar!

---

## Parte 5: Colaboração e Compartilhamento de Dados

Vamos ver como o DVC facilita o trabalho em equipe.

**Cenário 1: Novo Membro da Equipe**

Um novo colega entra no projeto. O que ele faz?

1.  Clona o repositório Git: `git clone <seu_repositorio_git>`
2.  Entra na pasta: `cd <nome_do_repositorio>`
3.  Baixa os dados: `dvc pull`

É só isso! O comando `dvc pull` usa os arquivos `.dvc` e o `dvc.lock` para baixar a versão correta dos dados e modelos do armazenamento remoto DVC.

**Cenário 2: Trabalhando com Branches**

O DVC é totalmente compatível com branches do Git.

1.  Crie um novo branch para um experimento:
    ```bash
    git checkout -b experimento-novo-modelo
    ```
2.  Faça alterações no código (ex: `src/train.py`) ou nos parâmetros (`params.yaml`).
3.  Execute `dvc repro`. As novas saídas (modelo, métricas) serão geradas.
4.  Faça o commit e o push das suas alterações no branch:
    ```bash
    git add .
    git commit -m "Experimento com novo modelo"
    dvc push
    git push --set-upstream origin experimento-novo-modelo
    ```
Quando você ou um colega alternar entre branches (`git checkout main` e depois `git checkout experimento-novo-modelo`), basta executar `dvc checkout` para que os dados e modelos correspondentes a cada branch sejam restaurados no seu workspace.

---

## Perguntas e Respostas (Q&A)

**P1: Por que não usar Git LFS em vez de DVC?**
**R:** Git LFS é uma melhoria sobre o Git, mas o DVC foi construído para o fluxo de trabalho de ML. DVC oferece pipelines, gerenciamento de métricas e experimentos, que o Git LFS não possui. Além disso, o DVC desacopla o armazenamento dos dados do Git, dando mais flexibilidade.

**P2: O que é o cache do DVC?**
**R:** É um diretório oculto (`.dvc/cache`) onde o DVC armazena todas as versões de todos os arquivos que você rastreia. Ele funciona com base no conteúdo (hashing), então não há duplicação de dados se o mesmo arquivo for usado em diferentes partes do projeto.

**P3: Qual a diferença entre `dvc get` e `dvc import`?**
**R:** Ambos baixam dados de outro repositório.
-   `dvc get`: Apenas baixa o arquivo ou diretório. É uma cópia única.
-   `dvc import`: Baixa os dados E cria um arquivo `.dvc` para rastreá-los. Isso cria uma dependência, e você pode usar `dvc update` para baixar novas versões do original.

**P4: O que é o `dvc.lock` e por que devo versioná-lo?**
**R:** O `dvc.lock` é como um `package-lock.json` ou `poetry.lock`. Ele "trava" as versões exatas (hashes) de todas as dependências e saídas do seu pipeline (`dvc.yaml`). Versioná-lo no Git garante que qualquer pessoa que execute `dvc repro` obtenha exatamente os mesmos resultados, garantindo 100% de reprodutibilidade.
