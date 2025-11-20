# Guia do Laboratório: Parte 2 - CI com GitHub Actions

Bem-vindo à segunda parte do nosso guia. Aqui, vamos automatizar o processo de verificação da qualidade do nosso código e garantir que nossa aplicação possa ser construída com sucesso toda vez que enviarmos uma alteração. Esta é a base da Integração Contínua (CI).

## Parte 2: Construindo um Pipeline de Integração Contínua (CI)

**Objetivo:** Automatizar o processo de verificação da qualidade do nosso código e garantir que nossa aplicação possa ser construída com sucesso toda vez que enviarmos uma alteração.

### Contexto: O que é Integração Contínua?

CI é uma prática de desenvolvimento onde os desenvolvedores integram suas alterações de código a um repositório central com frequência, após o qual builds e testes automatizados são executados. Os objetivos principais são encontrar e corrigir bugs mais rapidamente, melhorar a qualidade do software e reduzir o tempo necessário para validar e lançar novas atualizações.

Nosso pipeline de CI terá duas tarefas principais:
1.  **Linting:** Verificar automaticamente nosso código em busca de erros de estilo e bugs potenciais.
2.  **Build:** Construir uma imagem Docker pronta para produção para garantir que nossa aplicação e suas dependências sejam empacotadas corretamente.

---

### Tarefa 2.1: Entendendo o Workflow de CI (`.github/workflows/ci.yml`)

Nossa automação é definida em `2-api/src/.github/workflows/ci.yml`. Este é um arquivo de workflow do GitHub Actions. Vamos analisar seus componentes principais.

- **`on: ...`**: Esta seção define os gatilhos para o workflow. Ele está configurado para ser executado a cada `push` para a branch `main` e em qualquer `pull_request` direcionado à branch `main`.
- **`jobs: ...`**: Esta seção define as tarefas a serem executadas. Temos dois jobs: `lint` e `build`.
- **`jobs.lint`**:
  - `runs-on: ubuntu-latest`: Especifica que o job será executado em uma máquina virtual fornecida pelo GitHub, usando a versão mais recente do Ubuntu.
  - `steps`: Lista a sequência de ações para o job.
    1. `actions/checkout@v4`: Baixa uma cópia do código do seu repositório para o executor.
    2. `actions/setup-python@v5`: Instala uma versão específica do Python.
    3. `run: pip install uv ...`: Instala as dependências do nosso projeto, incluindo `ruff`, nosso linter.
    4. `run: ruff format --check .`: Verifica se o código está formatado corretamente.
    5. `run: ruff check .`: Executa o linter para encontrar possíveis problemas.
- **`jobs.build`**:
  - `needs: lint`: Isso é crucial. Garante que o job `build` só começará se o job `lint` for concluído com sucesso. Isso nos impede de perder tempo construindo uma imagem se as verificações de qualidade do código falharem.
  - `steps`:
    1. `docker/setup-qemu-action` & `docker/setup-buildx-action`: Essas ações configuram recursos avançados do Docker que permitem builds mais eficientes.
    2. `docker/build-push-action@v6`: Esta é a ação principal para construir nossa imagem Docker.
       - `context: ./2-api/src`: Especifica que o build deve ser executado a partir deste diretório.
       - `file: ./2-api/src/Dockerfile`: Aponta para o nosso Dockerfile.
       - `target: main`: **Importante!** Isso diz ao Docker para construir o estágio `main` do nosso `Dockerfile` multi-stage, criando uma imagem menor e otimizada para produção, sem as ferramentas de desenvolvimento.
       - `push: false`: Por enquanto, estamos apenas *construindo* a imagem para verificar se funciona. Ainda não estamos *enviando* para um registro.

---

### Tarefa 2.2: Enviar Código para Acionar o Pipeline de CI

Toda vez que você faz um commit e envia (`push`) as alterações para seu repositório no GitHub, você pode navegar até a aba "Actions" do seu repositório para ver este workflow em execução.

- **Marca de Verificação Verde:** Todos os jobs passaram. Seu código está bem formatado e a imagem Docker foi construída com sucesso.
- **X Vermelho:** Um job falhou. Você pode clicar no job para ver os logs e descobrir o que deu errado (por exemplo, um erro de linting ou um problema no `Dockerfile`).

Com seu pipeline de CI configurado, você tem uma rede de segurança automatizada. Prossiga para o próximo guia para estender seu pipeline para a Implantação Contínua.
