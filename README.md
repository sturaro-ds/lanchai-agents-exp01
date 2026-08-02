# Agent Experiment — LangChain + Tools

Estudo prático de criação de um **agente de IA com LangChain**, equipado com ferramentas (*tools*) para consultar um banco de dados MySQL local e realizar buscas na internet via API da Tavily.

O objetivo é experimentar o padrão `create_agent` do LangChain, com memória de sessão via checkpointer e um conjunto simples de tools plugáveis.

## Arquitetura conceitual

![Arquitetura conceitual do agente](img/arquitetura_conceitual.png)

O usuário interage com o **Agente**, que é orientado por um **LLM** (Claude) e decide, quando necessário, acionar suas **Tools**:

- **MySQL** — consultas SQL em um banco de dados local.
- **Web / Tavily API** — buscas de informações na internet.

## Funcionalidades

- Agente conversacional via CLI, com memória de sessão (`MemorySaver`), mantendo o contexto da conversa entre perguntas.
- **Tool de busca na web** (`web_search`): usa a API da [Tavily](https://tavily.com/) para buscar informações atualizadas na internet.
- **Tool de banco de dados** (`sql_usp`): usa um sub-agente SQL (`create_sql_agent`) para consultar um banco MySQL local, traduzindo perguntas em linguagem natural para queries SQL.

## Estrutura do projeto

```
01_agent-experiment/
├── agent.py                     # Ponto de entrada: monta o agente e roda o loop de chat
├── src/
│   ├── mysql_usp_databse.py     # Tool de acesso ao banco MySQL (sub-agente SQL)
│   └── tavily_web_search.py     # Tool de busca na web via Tavily
├── img/
│   └── arquitetura_conceitual.png
├── pyproject.toml
└── uv.lock
```

## Pré-requisitos

- Python >= 3.13
- [uv](https://docs.astral.sh/uv/) para gerenciamento de dependências
- Um banco de dados MySQL local (schema `USP`, voce pode alterar para o seu schema alterando o final da db_url) 
- Chaves de API: Anthropic (Claude) e Tavily

## Configuração

1. Instale as dependências:

   ```bash
   uv sync
   ```

2. Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

   ```
   ANTHROPIC_API_KEY=sua_chave_aqui
   TAVILY_API_KEY=sua_chave_aqui
   MYSQL_PASS=sua_senha_mysql
   ```

## Uso

```bash
uv run agent.py
```

O agente inicia um loop no terminal:

```
💬 Insira sua pergunta ou digite QUIT para encerrar:
```

Digite `QUIT` para encerrar a sessão.

## Stack

- [LangChain](https://python.langchain.com/) (`create_agent`, `create_sql_agent`)
- [LangGraph](https://langchain-ai.github.io/langgraph/) (`MemorySaver` para persistência de sessão)
- [Anthropic Claude](https://www.anthropic.com/) como LLM
- [Tavily](https://tavily.com/) para busca na web
- MySQL (via `pymysql` / `SQLDatabase`)

---

> Projeto de estudo — parte de uma série de experimentos com LangChain e LangGraph.
