# Agent Experiment — LangChain + Tools

Estudo prático de criação de um **agente de IA com LangChain**, equipado com ferramentas (*tools*) para consultar um banco de dados MySQL local e realizar buscas na internet via API da Tavily.

O objetivo é experimentar o padrão `create_agent` do LangChain, com memória de sessão via checkpointer e um conjunto simples de tools plugáveis.

## Arquitetura conceitual

![Arquitetura conceitual do agente](img/arquitetura_conceitual.png)

feito no [www.drawio.com](https://www.drawio.com) 

O usuário interage com o **Agente**, que é orientado por um **LLM** (Claude) e decide, quando necessário, acionar suas **Tools**:

- **MySQL** — consultas SQL em um banco de dados local.
- **Web / Tavily API** — buscas de informações na internet.

## Funcionalidades

- Agente conversacional com memória de sessão (`MemorySaver`), mantendo o contexto da conversa entre perguntas.
- Duas formas de uso: **CLI** (`agent.py`) e **interface web em Streamlit** (`app.py`), com streaming de resposta e visibilidade das tools sendo chamadas.
- **Tool de busca na web** (`web_search`): usa a API da [Tavily](https://tavily.com/) para buscar informações atualizadas na internet.
- **Tool de banco de dados** (`sql_usp`): usa um sub-agente SQL (`create_sql_agent`) para consultar um banco MySQL local, traduzindo perguntas em linguagem natural para queries SQL.

## Estrutura do projeto

```
01_agent-experiment/
├── agent.py                     # Monta o agente (create_agent) e roda o loop de chat via CLI
├── app.py                       # Interface web em Streamlit, com streaming e status das tools
├── src/
│   ├── mysql_usp_databse.py     # Tool de acesso ao banco MySQL (sub-agente SQL)
│   └── tavily_web_search.py     # Tool de busca na web via Tavily
├── img/
│   ├── arquitetura_conceitual.png
│   └── streamlit_rodando.png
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

### CLI

```bash
uv run agent.py
```

O agente inicia um loop no terminal:

```
💬 Insira sua pergunta ou digite QUIT para encerrar:
```

Digite `QUIT` para encerrar a sessão.

### Interface web (Streamlit)

```bash
uv run streamlit run app.py
```

Abre um chat no navegador com streaming de resposta token a token, indicação visual de quando o agente está usando as tools (`web_search`, `sql_usp`) e opção de iniciar uma nova conversa (nova `thread_id`) pela sidebar.

![Interface Streamlit rodando](img/streamlit_rodando.png)

## Stack

- [LangChain](https://python.langchain.com/) (`create_agent`, `create_sql_agent`)
- [LangGraph](https://langchain-ai.github.io/langgraph/) (`MemorySaver` para persistência de sessão)
- [Anthropic Claude](https://www.anthropic.com/) como LLM
- [Tavily](https://tavily.com/) para busca na web
- MySQL (via `pymysql` / `SQLDatabase`)
- [Streamlit](https://streamlit.io/) para a interface web

---

> Projeto de estudo — parte de uma série de experimentos com LangChain e LangGraph.
