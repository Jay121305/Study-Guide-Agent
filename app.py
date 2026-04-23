import hashlib
import os
import shutil
import tempfile
from pathlib import Path

import streamlit as st

from agent import run_agent
from ingest import VECTORSTORE_DIR, ingest_file

st.set_page_config(page_title="AI Study Guide Generator", page_icon="📚", layout="wide")
st.title("📚 AI Study Guide Generator")

with st.sidebar:
    st.header("Settings")
    difficulty = st.selectbox(
        "Difficulty Level",
        ["Beginner", "Intermediate", "Advanced"],
    )
    output_type = st.selectbox(
        "Output Type",
        ["Summary", "Q&A Pairs", "Flashcards"],
    )
    query = st.text_input(
        "Focus Topic (optional)",
        placeholder="e.g. Machine Learning",
    )

uploaded_file = st.file_uploader("Upload a .csv or .pdf file", type=["csv", "pdf"])

if "vectordb" not in st.session_state:
    st.session_state.vectordb = None
if "uploaded_file_hash" not in st.session_state:
    st.session_state.uploaded_file_hash = None
if "generated_output" not in st.session_state:
    st.session_state.generated_output = ""


def _hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _reset_vectorstore() -> None:
    if os.path.isdir(VECTORSTORE_DIR):
        shutil.rmtree(VECTORSTORE_DIR)
    os.makedirs(VECTORSTORE_DIR, exist_ok=True)


if st.button("Generate Study Guide"):
    if uploaded_file is None:
        st.error("Please upload a CSV or PDF file before generating a study guide.")
    else:
        file_bytes = uploaded_file.getvalue()
        file_hash = _hash_bytes(file_bytes)
        suffix = Path(uploaded_file.name).suffix.lower() or ".tmp"

        try:
            with st.spinner("Ingesting document and generating..."):
                is_new_upload = file_hash != st.session_state.uploaded_file_hash
                if is_new_upload or st.session_state.vectordb is None:
                    _reset_vectorstore()
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                        tmp_file.write(file_bytes)
                        tmp_path = tmp_file.name

                    try:
                        st.session_state.vectordb = ingest_file(tmp_path)
                        st.session_state.uploaded_file_hash = file_hash
                    finally:
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)

                focus_query = query.strip() or "Comprehensive study guide from the uploaded material"
                st.session_state.generated_output = run_agent(
                    vectordb=st.session_state.vectordb,
                    output_type=output_type,
                    query=focus_query,
                    difficulty=difficulty,
                )

            st.success("Done!")
        except Exception as exc:
            st.error(f"Processing failed: {exc}")

if st.session_state.generated_output:
    st.subheader("📄 Generated Output")
    st.markdown(st.session_state.generated_output)

st.caption(
    "Powered by Ollama (Llama 3) + LangChain + ChromaDB — 100% local, no API keys needed"
)
