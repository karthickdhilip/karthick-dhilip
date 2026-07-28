from __future__ import annotations

import json

import streamlit as st

from src.app.chat_service import answer_question, ensure_database

EXAMPLES = [
    "What is the total order amount today?",
    "How many orders were created yesterday?",
    "Who are the top 5 customers by revenue?",
    "Show orders by status for last week.",
    "Show revenue by region this month.",
    "Show customer order history for Aarav Sharma.",
    "Delete all orders.",
]


def initialize_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "context" not in st.session_state:
        st.session_state.context = {}


def render_sidebar() -> tuple[str, str, bool]:
    with st.sidebar:
        st.header("Runtime")
        st.caption("Everything runs inside the devcontainer.")
        role = st.selectbox("User role", ["analyst", "manager", "admin"], index=0)
        model = st.selectbox("Ollama model", ["mistral", "phi3:mini", "qwen2.5:7b"], index=0)
        use_llm = st.toggle("Use Ollama intent parser", value=True)
        if st.button("Prepare demo database", use_container_width=True):
            ensure_database()
            st.success("Synthetic data loaded into data/analytics.db")
        st.divider()
        st.write("Demo checklist")
        st.markdown(
            "- Ask order and revenue questions\n"
            "- Try a follow-up question\n"
            "- Switch roles to test access\n"
            "- Try an unsafe request"
        )
    return role, model, use_llm


def render_messages() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def render_result_details(result: dict[str, object]) -> None:
    with st.expander("Execution details", expanded=False):
        left, right = st.columns(2)
        with left:
            st.subheader("Parsed intent")
            st.json(result["parsed"])
            st.subheader("Parameters")
            st.json(result["params"])
        with right:
            st.subheader("SQL")
            st.code(result["sql"] or "No SQL executed", language="sql")
            st.subheader("Retrieved context")
            contexts = [context.__dict__ for context in result["retrieved_context"]]
            st.code(json.dumps(contexts, indent=2), language="json")


def render() -> None:
    st.set_page_config(page_title="Conversational Analytics Bot", page_icon="CA", layout="wide")
    initialize_state()
    role, model, use_llm = render_sidebar()

    st.title("Conversational Analytics Bot")
    st.caption(
        "Ask customer and order analytics questions through this UI. "
        "The frontend, backend, database, Ollama service, and models run inside the devcontainer."
    )

    selected_example = st.selectbox("Try a demo question", [""] + EXAMPLES)
    typed_question = st.chat_input("Ask a customer/order analytics question")
    question = typed_question or selected_example

    render_messages()

    if not question:
        st.info("Choose a demo question or type your own analytics question to begin.")
        return

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    result = answer_question(
        question,
        role=role,
        model=model,
        conversation_context=st.session_state.context,
        use_llm=use_llm,
    )
    st.session_state.context["last_parsed"] = result["parsed"]
    st.session_state.messages.append({"role": "assistant", "content": result["answer"]})

    with st.chat_message("assistant"):
        st.markdown(result["answer"])
        render_result_details(result)
