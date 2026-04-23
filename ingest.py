import os

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import CSVLoader, PyPDFLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

VECTORSTORE_DIR = "./vectorstore"


def _load_documents(file_path: str):
    lower_path = file_path.lower()
    if lower_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    else:
        loader = CSVLoader(file_path=file_path)
    return loader.load()


def ingest_file(file_path: str) -> Chroma:
    os.makedirs(VECTORSTORE_DIR, exist_ok=True)

    documents = _load_documents(file_path)
    if not documents:
        raise ValueError("No readable content was found in the uploaded file.")

    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=100)
    chunks = splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=VECTORSTORE_DIR,
    )
    # Chroma 0.4+ persists automatically, but keep explicit persist for compatibility.
    try:
        vectordb.persist()
    except AttributeError:
        pass
    return vectordb
