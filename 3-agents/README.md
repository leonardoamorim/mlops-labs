# Laboratório: Depurando e Evoluindo uma API com LLM

**Pré-requisitos:** Conclusão do laboratório `2-api`, Docker e Docker Compose instalados.

Neste laboratório, você vai consertar e turbinar uma API! A missão é pegar uma aplicação com bugs, que usa IA para analisar fotos de comida, e deixá-la 100% funcional e com novos superpoderes.

## O Projeto: Um "Shazam" para Comida

A ideia é construir uma API que funciona como um "Shazam" para pratos de comida. Você envia uma foto e a IA (Google Gemini, orquestrado com LangChain) te conta tudo sobre ela.

No final, a aplicação será capaz de:
-   **Fazer uma Análise Nutricional:** Dizer o nome do prato, ingredientes, calorias e se é uma escolha saudável (ou não!).
-   **Medir a Dificuldade:** Estimar se a receita é fácil, média ou difícil de preparar.
-   **Apresentar Tudo Numa Página Web:** Uma interface simples para fazer o upload da imagem e ver o resultado na hora.

Pelo caminho, vamos esbarrar em problemas reais do dia a dia de dev: chaves de API que sumiram, bibliotecas que não se conversam e como pedir exatamente o que queremos para uma IA.

## Objetivos de Aprendizagem

-   Analisar e depurar um stack de aplicação com FastAPI, Docker e LangChain.
-   Corrigir erros comuns de configuração de ambiente e dependências.
-   Compreender o fluxo de dados em uma aplicação multimodal.
-   Evoluir uma aplicação existente adicionando novas funcionalidades a um prompt de LLM e a um parser de Pydantic.

## Arquitetura da Aplicação

Antes de mergulhar nos erros, vamos entender como a aplicação foi projetada para funcionar. O diagrama abaixo mostra o fluxo completo, desde o usuário até a resposta da IA.

```mermaid
graph TD
    subgraph "Ambiente Local"
        User["👨‍💻 Usuário"] --|1. Acessa http:\/\/localhost:8000|--> Browser["🌐 Navegador"]
        Browser --|2. Faz upload da imagem|--> Docker["🐳 Docker"]
    end

    subgraph "Container Docker (agent-api)"
        Docker --|3. Requisição POST para a API|--> FastAPI["🚀 App FastAPI"]
        
        subgraph "Lógica da Aplicação (main.py)"
            FastAPI --|Bytes da imagem|--> Chain["🔗 LangChain Chain"]
            
            Chain --|Imagem + Instruções|--> Prompt["📝 Prompt Template"]
            Prompt --|Prompt formatado com imagem|--> Model["🧠 Gemini 1.5 Flash"]
            Model --|Resposta em string JSON|--> Parser["📜 Pydantic Parser"]
            Parser --|Objeto Python (RecipeAnalysis)|--> FastAPI
        end
        
        FastAPI --|6. Renderiza HTML com resultados|--> Browser
    end

    subgraph "Serviços Externos"
        Model --|5. Chamada de API com Chave|--> Google["☁️ Google AI Platform"]
    end

    style User fill:#f9f,stroke:#333,stroke-width:2px
    style Browser fill:#ccf,stroke:#333,stroke-width:2px
    style Docker fill:#f9d,stroke:#333,stroke-width:2px
    style Google fill:#cfc,stroke:#333,stroke-width:2px
```

## Cenário Inicial

A aplicação usa Docker Compose para orquestrar o ambiente. Ao executar `docker-compose up --build` no diretório `src/infra`, a aplicação falha ao iniciar.

**❓ Pergunta:** Por que estamos usando `Dockerfile` e `docker-compose.yml`? Que problema eles resolvem?

**💡 Resposta:** Eles resolvem o clássico problema do "funciona na minha máquina".
-   O **`Dockerfile`** define um ambiente de execução reproduzível, especificando o sistema operacional, as dependências do sistema e os pacotes Python necessários. Ele cria uma imagem autocontida da nossa aplicação.
-   O **`docker-compose.yml`** orquestra os serviços. Ele facilita a execução da nossa imagem, gerenciando a rede, as portas e, crucialmente, as variáveis de ambiente (como as chaves de API), tudo com um único comando (`docker-compose up`). Isso garante consistência entre diferentes máquinas de desenvolvimento e o ambiente de produção.

---

## Parte 1: Análise e Correção de Erros

Sua primeira tarefa é fazer a aplicação funcionar.

### 1.1: O Erro `DefaultCredentialsError`

O erro mais crítico no log é `google.auth.exceptions.DefaultCredentialsError: Your default credentials were not found.`

**❓ Pergunta:** O que esse erro significa? Por que uma API do Google precisa de "credenciais"?

**💡 Resposta:** Este erro indica que o SDK do Google não encontrou nenhuma forma de se autenticar. APIs na nuvem, como a do Gemini, são serviços protegidos. Para usá-los, sua aplicação precisa provar que tem permissão, geralmente através de uma chave de API (`API Key`). A aplicação está tentando o método "Application Default Credentials" (ADC), que busca credenciais em locais padrão, mas não encontrou nenhuma.

**Sua Missão:**
1.  **Configure o Arquivo de Ambiente:** O `docker-compose.yml` tenta carregar o arquivo `.env.dev`. O erro ocorre porque este arquivo não existe ou a chave nele está incorreta. Certifique-se de que o arquivo `minimlops/3-agents/src/infra/.env.dev` existe e contém sua chave de API válida:
    ```
    GOOGLE_API_KEY="SUA_CHAVE_DE_API_AQUI"
    ```
2.  **Entenda o Código:** A versão atual do código já passa a chave explicitamente para `ChatGoogleGenerativeAI`, o que é a abordagem correta. O erro persistia porque `os.getenv("GOOGLE_API_KEY")` retornava `None` quando o arquivo `.env.dev` estava ausente.

### 1.2: O Erro de Incompatibilidade do Pydantic

Além do erro de credenciais, a aplicação falha ao iniciar devido a uma incompatibilidade de versões da biblioteca Pydantic. Você encontrará um erro relacionado ao `pydantic_v1`.

**❓ Pergunta:** O que causa esse erro?

**💡 Resposta:** O ecossistema Python evolui rapidamente. A biblioteca `langchain` atualizou suas dependências para usar Pydantic V2, mas nosso código (`main.py`) ainda tenta importar `BaseModel` de `langchain_core.pydantic_v1`, um módulo de compatibilidade que não resolve mais o problema com as versões atuais. Isso causa um conflito que impede a aplicação de funcionar.

**Sua Missão (a ser feita em um passo futuro):**
A correção para este problema será abordada mais tarde, mas envolverá modificar `main.py` para importar `BaseModel` de `pydantic` em vez de `langchain_core.pydantic_v1`.

Após configurar seu arquivo `minimlops/3-agents/src/infra/.env.dev`, inicie a aplicação novamente.

```bash
# No diretório minimlops/3-agents/src/infra
docker-compose up --build
```
Mesmo com a chave de API correta, a aplicação ainda não irá iniciar por conta do erro do Pydantic. A correção deste será o próximo passo.

**❓ Pergunta:** Em `main.py`, vemos `chain = prompt | model | parser`. O que o operador `|` (pipe) está fazendo?

**💡 Resposta:** Esta é a sintaxe da **LangChain Expression Language (LCEL)**. O operador `|` encadeia componentes, criando um pipeline onde a saída do componente à esquerda se torna a entrada para o componente à direita. Neste caso:
1.  O `prompt` recebe os dados de entrada e formata a mensagem para o LLM.
2.  O resultado é passado para o `model` (Gemini).
3.  A resposta do modelo (uma string de texto) é passada para o `parser`, que a converte em um objeto Python Pydantic.
É uma forma limpa e legível de construir fluxos de trabalho com LLMs.

---

## Parte 2: Evoluindo a API

Com a API funcionando, é hora de adicionar um novo recurso.

**Desafio:** Além da análise nutricional, queremos que nossa IA estime o **nível de dificuldade** de preparo do prato (Fácil, Médio, Difícil).

**Sua Missão:**
1.  **Modifique a Estrutura de Saída:** Em `src/app/main.py`, adicione um novo campo à classe Pydantic `RecipeAnalysis`.
2.  **Atualize o Prompt:** Modifique o `prompt_template` em `main.py` para pedir explicitamente ao LLM que forneça o nível de dificuldade.
3.  **Atualize a Interface (Opcional):** Edite `src/app/templates/index.html` para exibir o novo campo "Dificuldade" nos resultados.

**❓ Pergunta:** Por que precisamos modificar a classe Pydantic? Não poderíamos apenas pedir a dificuldade no prompt e extrair a informação da resposta?

**💡 Resposta:** Embora seja possível, é uma abordagem frágil. LLMs podem ser inconsistentes no formato de suas respostas. Ao definir a estrutura com Pydantic e usar um `PydanticOutputParser`, criamos um "contrato" robusto. O parser injeta instruções de formatação detalhadas no prompt, aumentando drasticamente a chance de o LLM retornar um JSON válido que corresponde exatamente à nossa estrutura. Se a resposta não estiver no formato correto, o parser levantará um erro, impedindo que dados malformados se propaguem pela aplicação.

Parabéns! Você não apenas consertou uma aplicação quebrada, mas também a evoluiu com um novo recurso, praticando um ciclo de desenvolvimento realista.

