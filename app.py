import streamlit as st
from uuid import uuid4
from langchain.messages import HumanMessage
from langgraph.errors import GraphRecursionError
from agent import agente

# CONFIGURAÇÃO DA PÁGINA
st.set_page_config(
    page_title="Agente Pessoal de Estudos com Langchain",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# CSS CUSTOMIZADO — FONTES, CORES, BOLHAS, SCROLLBAR, SOMBRAS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ---------- Base ---------- */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, sans-serif;
}
code, pre, code * {
    font-family: 'JetBrains Mono', monospace !important;
}

.stApp {
    background: radial-gradient(circle at 20% 0%, #161c2b 0%, #0e1117 45%, #0a0c12 100%);
}

/* ---------- Scrollbar customizada ---------- */
::-webkit-scrollbar {
    width: 10px;
    height: 10px;
}
::-webkit-scrollbar-track {
    background: #0e1117;
}
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #38bdf8, #a78bfa);
    border-radius: 8px;
}
::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(180deg, #60cbfa, #b794fa);
}

/* ---------- Header sticky ---------- */
.header-wrapper {
    position: sticky;
    top: 0;
    z-index: 999;
    background: linear-gradient(180deg, #0e1117 85%, transparent 100%);
    padding-top: 0.5rem;
    padding-bottom: 0.8rem;
}
.main-header {
    text-align: center;
}
.logo-mark {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 46px;
    height: 46px;
    border-radius: 14px;
    background: linear-gradient(135deg, #38bdf8, #a78bfa);
    box-shadow: 0 6px 18px rgba(124, 58, 237, 0.35);
    font-weight: 700;
    font-size: 1.3rem;
    color: #0e1117;
    vertical-align: middle;
    margin-right: 0.6rem;
}
.main-header h1 {
    display: inline-block;
    font-size: 2.1rem;
    font-weight: 700;
    background: linear-gradient(90deg, #38bdf8, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    vertical-align: middle;
}
.main-header p {
    color: #8b93a7;
    font-size: 0.92rem;
    margin-top: 0.3rem;
    letter-spacing: 0.02em;
}

/* ---------- Bolhas de chat assimétricas ---------- */
/* Requer Streamlit com suporte a `key=` em st.container (>= 1.28 aprox).
   Se as bolhas não alinharem, confirme a versão instalada. */
div[class*="st-key-chat-user"] {
    display: flex;
    justify-content: flex-end;
}
div[class*="st-key-chat-assistant"] {
    display: flex;
    justify-content: flex-start;
}
div[class*="st-key-chat-user"] [data-testid="stChatMessage"] {
    flex-direction: row-reverse;
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    border-radius: 18px 18px 4px 18px;
    max-width: 78%;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.25);
    border: none;
}
div[class*="st-key-chat-user"] [data-testid="stChatMessage"] p {
    color: #f1f5f9;
}
div[class*="st-key-chat-assistant"] [data-testid="stChatMessage"] {
    background: #161b28;
    border: 1px solid #262c3d;
    border-radius: 18px 18px 18px 4px;
    max-width: 78%;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.3);
}

/* ---------- Status de tools (st.status) ---------- */
[data-testid="stExpander"] {
    border-radius: 12px !important;
    border: 1px solid #2d3348 !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

/* ---------- Input de chat ---------- */
[data-testid="stChatInput"] {
    border-radius: 14px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
}
[data-testid="stChatInput"]:focus-within {
    box-shadow: 0 0 0 2px #38bdf8;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background-color: #0b0e14;
    border-right: 1px solid #1f2430;
}
.stButton > button {
    width: 100%;
    border-radius: 10px;
    border: 1px solid #2d3348;
    background-color: #1a1f2e;
    color: #e2e8f0;
    transition: all 0.15s ease-in-out;
}
.stButton > button:hover {
    border-color: #38bdf8;
    color: #38bdf8;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.25);
}

hr {
    border-color: #1f2430;
}
</style>
""", unsafe_allow_html=True)


# ÍCONES POR TOOL
ICONES_TOOLS = {
    "web_search": "🔍",
    "sql_usp": "🗄️",
}


def extrair_texto(content) -> str:
    """
    Normaliza o campo .content de uma mensagem do LangChain.
    Modelos Anthropic podem retornar str simples ou uma lista de
    content blocks (ex: [{"type": "text", "text": "..."}]).
    """
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        partes = []
        for bloco in content:
            if isinstance(bloco, dict) and bloco.get("type") == "text":
                partes.append(bloco.get("text", ""))
        return "".join(partes)
    return ""


def resetar_thread():
    st.session_state.thread_id = str(uuid4())
    st.session_state.messages = []


def render_mensagem(role: str, content: str, idx):
    """Renderiza uma mensagem dentro de um container com key estável,
    usado pelo CSS para alinhar a bolha à esquerda/direita."""
    avatar = "🧑‍💻" if role == "user" else "🤖"
    with st.container(key=f"chat-{role}-{idx}"):
        with st.chat_message(role, avatar=avatar):
            st.write(content)


# ESTADO DA SESSÃO
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []


# SIDEBAR
with st.sidebar:
    st.markdown("### 🤖 Agente Pessoal")
    st.caption("Assistente pessoal com ferramentas de busca web e SQL")

    st.divider()

    if st.button("🔄 Nova conversa"):
        resetar_thread()
        st.rerun()

    st.divider()

    st.caption(f"**Thread ativa:**\n`{st.session_state.thread_id[:8]}...`")
    st.caption(f"**Mensagens na sessão:** {len(st.session_state.messages)}")

    st.divider()
    st.caption("🔧 Ferramentas disponíveis: `web_search`, `sql_usp`")


# CABEÇALHO (STICKY + LOGO)
st.markdown("""
<div class="header-wrapper">
    <div class="main-header">
        <span class="logo-mark">S</span><h1>Agente Pessoal</h1>
        <p>Seu assistente pessoal com acesso a busca web e banco de dados</p>
    </div>
</div>
""", unsafe_allow_html=True)


# HISTÓRICO DE MENSAGENS JÁ CONCLUÍDAS
for i, msg in enumerate(st.session_state.messages):
    render_mensagem(msg["role"], msg["content"], i)


# INPUT E INVOCAÇÃO DO AGENTE (COM STREAMING + TOOL VISIBILITY)
pergunta = st.chat_input("Insira sua pergunta...")

if pergunta:
    idx_user = len(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": pergunta})
    render_mensagem("user", pergunta, idx_user)

    idx_assistant = len(st.session_state.messages)
    with st.container(key=f"chat-assistant-{idx_assistant}"):
        with st.chat_message("assistant", avatar="🤖"):
            texto_placeholder = st.empty()
            resposta_acumulada = ""
            status_tools = {}

            try:
                for stream_mode, chunk in agente.stream(
                    {"messages": [HumanMessage(content=pergunta)]},
                    config={
                        "configurable": {"thread_id": st.session_state.thread_id},
                        "recursion_limit": 15,
                    },
                    stream_mode=["updates", "messages"],
                ):
                    if stream_mode == "updates":
                        for node_output in chunk.values():
                            if not isinstance(node_output, dict):
                                continue
                            for m in node_output.get("messages", []):
                                tool_calls = getattr(m, "tool_calls", None)
                                if tool_calls:
                                    for tc in tool_calls:
                                        nome = tc.get("name", "ferramenta")
                                        if nome not in status_tools:
                                            icone = ICONES_TOOLS.get(nome, "🔧")
                                            status_tools[nome] = st.status(
                                                f"{icone} Usando `{nome}`...",
                                                state="running",
                                            )
                                if type(m).__name__ == "ToolMessage":
                                    nome = getattr(m, "name", None)
                                    if nome in status_tools:
                                        icone = ICONES_TOOLS.get(nome, "🔧")
                                        status_tools[nome].update(
                                            label=f"{icone} `{nome}` concluído",
                                            state="complete",
                                        )

                    elif stream_mode == "messages":
                        msg_chunk, _metadata = chunk
                        token = extrair_texto(getattr(msg_chunk, "content", ""))
                        if token:
                            resposta_acumulada += token
                            texto_placeholder.markdown(resposta_acumulada + "▌")

                texto_placeholder.markdown(resposta_acumulada)
                resposta = resposta_acumulada or "⚠️ O agente não retornou conteúdo de texto."

            except GraphRecursionError:
                resposta = (
                    "⚠️ O agente entrou em loop e excedeu o limite de passos. "
                    "Thread reiniciada — tente reformular a pergunta."
                )
                texto_placeholder.markdown(resposta)
                resetar_thread()

            except Exception as e:
                erro_str = str(e)
                if "tool_use" in erro_str and "tool_result" in erro_str:
                    resposta = (
                        "⚠️ Estado da conversa corrompido (tool call incompleta). "
                        "Thread reiniciada, tente de novo."
                    )
                    resetar_thread()
                else:
                    resposta = f"⚠️ Erro ao processar sua pergunta: `{e}`"
                texto_placeholder.markdown(resposta)

    st.session_state.messages.append({"role": "assistant", "content": resposta})