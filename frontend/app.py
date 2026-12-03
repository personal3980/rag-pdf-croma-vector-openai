"""Run from the project root: streamlit run frontend/app.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
from openai import OpenAIError

from backend.chat import answer_question

st.set_page_config(page_title="Company Policy Assistant", page_icon="📘")
st.title("📘 Company Policy Assistant")
st.caption("Answers from your indexed company PDFs, with page references.")
st.info("The included PDFs contain fictional policies for demonstration only.")
with st.sidebar:
    st.header("Quick start")
    st.write("1. Add your two OpenAI keys to `.env`.\n2. Run `python -m ingestion.ingest`.\n3. Ask a policy question.")
    st.caption("PDF text is sent to OpenAI for embeddings. Your question and retrieved passages are sent for answering.")
    if st.button("Clear chat"):
        st.session_state.messages = []

if "messages" not in st.session_state:
    st.session_state.messages = []


def show_sources(sources):
    if sources:
        with st.expander("PDF sources"):
            for source in sources:
                st.markdown(f"**[{source['id']}] {source['source']} - page {source['page']}**")
                st.write(source["text"])


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        show_sources(message.get("sources", []))

if question := st.chat_input("How many days of annual leave do employees receive?", max_chars=4000):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Checking company PDFs..."):
                result = answer_question(question)
            st.markdown(result["answer"])
            show_sources(result["sources"])
            st.session_state.messages.append({"role": "assistant", "content": result["answer"], "sources": result["sources"]})
        except ValueError as exc:
            st.error(str(exc))
        except OpenAIError:
            st.error("OpenAI request failed. Check your keys, model access, quota, and internet connection.")
        except Exception:
            st.error("Unable to read the policy index. Stop the app and rerun ingestion; check the terminal for details.")
            import logging
            logging.exception("Policy chatbot failed")
