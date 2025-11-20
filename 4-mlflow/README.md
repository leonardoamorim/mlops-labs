# Laboratório: Gerenciando o Ciclo de Vida de Modelos com MLflow

**Pré-requisitos:** Python, Docker, Docker Compose e conhecimentos básicos de Machine Learning.

Neste laboratório, você aprenderá a gerenciar todo o ciclo de vida de um modelo de Machine Learning usando MLflow. Vamos treinar um modelo de análise de sentimentos (usando uma versão simplificada do BERT, como o `distilbert`), registrar nossos experimentos, versionar o modelo e controlar sua promoção para diferentes ambientes (Staging, Production).

## O Projeto: Um Ciclo de Vida Completo

A missão é pegar um script de treinamento simples e adicioná-lo a um fluxo de MLOps robusto, onde cada passo é rastreável e reproduzível.

No final, você será capaz de:
-   **Rastrear Experimentos:** Registrar parâmetros, métricas e artefatos de cada execução de treinamento.
-   **Empacotar o Modelo:** Salvar o modelo treinado em um formato padronizado que o MLflow entende.
-   **Registrar e Versionar:** Adicionar o modelo a um registro central, criando novas versões a cada treinamento significativo.
-   **Gerenciar Estágios:** Promover um modelo do estágio de "Staging" para "Production".
-   **Carregar para Inferência:** Escrever um script que carrega a versão de produção do modelo para fazer previsões.

Pelo caminho, vamos entender por que o rastreamento manual (ou a falta dele) é um problema e como o MLflow resolve isso de forma elegante.

## Objetivos de Aprendizagem

-   Compreender os componentes do MLflow: Tracking, Projects e Model Registry.
-   Utilizar o MLflow Tracking para registrar execuções de forma programática.
-   Entender o conceito de "runs", "artifacts" e o "MLflow UI".
-   Registrar um modelo e entender o conceito de versionamento.
-   Gerenciar o ciclo de vida de um modelo através de estágios (Staging, Production, Archived).
-   Carregar um modelo do registro para inferência usando a sintaxe de URI do MLflow.

## Arquitetura da Solução

Vamos usar o Docker Compose para orquestrar nosso ambiente. Ele irá iniciar o MLflow Tracking Server e também nos permitirá executar nossos scripts Python em um container isolado, garantindo que o ambiente seja consistente e reproduzível.

```mermaid
graph TD
    User["👨‍💻 Desenvolvedor"] --|Acessa UI|--> Browser["🌐 Navegador"]
    Browser --|Consulta dados|--> MLflowServer
    User --|Executa comandos|--> DockerCompose["🐳 Docker Compose"]
    
    subgraph "Containers Docker"
        DockerCompose --|Inicia|--> MLflowServer["🐘 MLflow Tracking Server"]
        DockerCompose --|Executa `run app python train.py`|--> AppContainer["🐍 Container da Aplicação"]
        AppContainer --|Comunicação via Rede Docker|--> MLflowServer
    end

    style User fill:#f9f,stroke:#333,stroke-width:2px
    style Browser fill:#ccf,stroke:#333,stroke-width:2px
    style MLflowServer fill:#f9d,stroke:#333,stroke-width:2px
    style AppContainer fill:#cfc,stroke:#333,stroke-width:2px
```

## Cenário Inicial

Você receberá um diretório `src` com:
-   `train.py`, `register.py`, `predict.py`: Nossos scripts Python.
-   `requirements.txt`: Dependências do projeto.
-   `Dockerfile`: Define o ambiente para nossos scripts.
-   `infra/docker-compose.yml`: Um arquivo para orquestrar nossos containers.

Primeiro, inicie o servidor MLflow. A partir do diretório `minimlops/4-mlflow/src/infra`, execute:
```bash
docker-compose up --build -d
```
Isso irá construir a imagem do nosso container de aplicação (se ainda não existir) e iniciar o servidor MLflow em background. Agora, acesse `http://localhost:5000` no seu navegador para ver a UI do MLflow.

**❓ Pergunta:** Por que usar um servidor MLflow centralizado em vez de apenas salvar os arquivos localmente (no diretório `mlruns`)?

**💡 Resposta:** Usar um servidor de rastreamento oferece um backend centralizado e persistente para os dados de ML.
-   **Colaboração:** Múltiplos desenvolvedores e jobs automatizados (CI/CD) podem registrar experimentos em um único local.
-   **Acessibilidade:** A UI e os artefatos ficam acessíveis via rede, não apenas na máquina onde o treinamento ocorreu.
-   **Governança:** Facilita o controle de acesso e o gerenciamento de modelos em um ambiente de equipe ou produção.
-   **Backends Robustos:** O servidor pode usar armazenamentos mais robustos para artefatos (como S3, Google Cloud Storage) e para metadados (como PostgreSQL), em vez do sistema de arquivos local.

---

## Parte 1: Rastreando Experimentos

Sua primeira tarefa é modificar o script de treinamento para que ele se comunique com o servidor MLflow.

### 1.1: Conectando e Registrando em uma `run`

Atualmente, `train.py` não sabe da existência do MLflow.

**Sua Missão:**
1.  **Configurar o Tracking URI:** No início de `train.py`, adicione `mlflow.set_tracking_uri("http://localhost:5000")` para que o script saiba para onde enviar os dados.
2.  **Iniciar uma `run`:** Envolva a lógica de treinamento com `with mlflow.start_run():`. Tudo que for registrado dentro deste bloco será associado a uma única execução.
3.  **Registrar Parâmetros:** Use `mlflow.log_param()` para registrar hiperparâmetros importantes, como `learning_rate` e `epochs`.
4.  **Registrar Métricas:** Use `mlflow.log_metric()` para registrar métricas de avaliação, como `accuracy` e `loss`.

Execute o script de treinamento de dentro de um container usando o Docker Compose. No diretório `minimlops/4-mlflow/src/infra`, execute:
```bash
docker-compose run --rm app python train.py
```
O comando `docker-compose run` inicia um novo container usando a configuração do serviço `app`, executa o comando `python train.py` dentro dele, e o `--rm` garante que o container seja removido após a execução.

Execute o comando algumas vezes, talvez alterando um parâmetro em `train.py`. Observe como cada execução aparece na UI do MLflow.

**❓ Pergunta:** Qual a diferença entre `log_param` e `log_metric`?

**💡 Resposta:**
-   **`mlflow.log_param()`** registra uma entrada chave-valor que é **imutável** para uma dada `run`. É usado para configurações de entrada do seu modelo, como taxa de aprendizado, tamanho do batch ou número de camadas.
-   **`mlflow.log_metric()`** registra uma métrica numérica que **pode mudar ao longo do tempo** (dentro de uma mesma `run`). É ideal para registrar valores como perda ou acurácia a cada época de treinamento, pois o MLflow permite visualizar a evolução desses valores em gráficos.

---

## Parte 2: Empacotando e Registrando o Modelo

Com o experimento rastreado, o próximo passo é salvar o modelo treinado de uma forma que o MLflow possa gerenciar.

**Desafio:** O modelo e o tokenizador existem apenas na memória ao final do script. Precisamos salvá-los como um artefato e, em seguida, registrá-los como uma versão de modelo gerenciável.

**Sua Missão:**
1.  **Salvar o Modelo:** Dentro da `run` do MLflow em `train.py`, use a integração `mlflow.transformers.log_model()`. Isso salvará o modelo, o tokenizador e as dependências (como o `requirements.txt`) em um formato padronizado.
    ```python
    # Exemplo
    mlflow.transformers.log_model(
        transformers_model={"model": model, "tokenizer": tokenizer},
        artifact_path="sentiment_model",
        input_example=["This is a great movie!"],
    )
    ```
2.  **Registrar o Modelo:** Após salvar, registre-o no Model Registry. A forma mais fácil é passar o parâmetro `registered_model_name` para a função `log_model`.
    ```python
    mlflow.transformers.log_model(
        # ...
        registered_model_name="bert-sentiment-analysis"
    )
    ```

Execute `train.py` novamente usando `docker-compose run --rm app python train.py`. Na UI do MLflow, vá para a aba "Models". Você verá um novo modelo chamado `bert-sentiment-analysis` com a `Version 1`.

**❓ Pergunta:** O que é um "artefato" no contexto do MLflow? E por que usar `mlflow.transformers.log_model()` em vez de um `pickle.dump()`?

**💡 Resposta:**
-   **Artefato:** É qualquer arquivo gerado e associado a uma `run` de MLflow. Pode ser o peso de um modelo, um arquivo de dados (`data.csv`), uma imagem de resultados (`confusion_matrix.png`) ou um arquivo de texto.
-   **`mlflow.<flavor>.log_model()`:** Usar uma integração (ou "flavor") do MLflow como `transformers`, `sklearn` ou `pytorch` é muito mais poderoso que um simples pickle. O MLflow não apenas salva o objeto do modelo, mas também:
    -   **`MLmodel` file:** Um arquivo de metadados que descreve o modelo, como carregá-lo e suas dependências.
    -   **Dependências:** Ele pode salvar o `conda.yaml` ou `requirements.txt`, garantindo que o ambiente para executar o modelo possa ser recriado.
    -   **Assinatura:** Define o esquema de entrada e saída do modelo, o que ajuda a validar as chamadas de inferência.

---

## Parte 3: Gerenciando o Ciclo de Vida e Consumindo o Modelo

Agora que o modelo está no registro, vamos usar o sistema de estágios para gerenciar seu ciclo de vida.

**Desafio:** Nosso script `predict.py` precisa carregar o modelo certo para fazer previsões. Não queremos "hardcodar" o caminho para uma `run` específica. Queremos sempre usar o modelo que está em "Produção".

**Sua Missão:**
1.  **Registrar o Modelo (se ainda não o fez):** O script `train.py` apenas salva o modelo como um *artefato*. Para gerenciá-lo no registro, precisamos de um passo explícito. Use `register.py` com o `RUN_ID` da sua última execução de treinamento.
    ```bash
    # Substitua <SEU_RUN_ID> pelo ID da sua execução de treinamento
    docker-compose run --rm app python register.py --run_id <SEU_RUN_ID>
    ```
2.  **Promover o Modelo:** Vá para a página do modelo `bert-sentiment-analysis` na UI do MLflow. Encontre a `Version 1` e use o menu "Stage" para movê-la de `None` para `Staging` e depois para `Production`. Adicione comentários sobre a transição.
3.  **Carregar o Modelo por Estágio:** O script `predict.py` já está configurado para carregar o modelo de produção.
4.  Execute `predict.py` dentro do container para ver o resultado:
    ```bash
    docker-compose run --rm app python predict.py
    ```

Parabéns! Você completou um ciclo de vida de MLOps: treinou, rastreou, registrou, gerenciou e consumiu um modelo de forma robusta e reproduzível.
