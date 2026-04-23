# Study Guide Agent

A fully local Generative AI application that converts uploaded learning material into structured study outputs:

- focused summaries
- question-answer pairs
- flashcards

The project is built with Streamlit, LangChain, ChromaDB, HuggingFace sentence embeddings, and Ollama Llama 3. It runs without any cloud API keys.

## What This Project Does

Study Guide Agent takes a CSV or PDF file, extracts its content, indexes it in a vector database, retrieves the most relevant chunks for a chosen topic, and asks a local LLM to produce study-ready output at the selected difficulty level.

### Supported Outputs

1. Summary
2. Q&A Pairs (exactly 5)
3. Flashcards (exactly 5)

### Difficulty Control

1. Beginner: simple language, minimal jargon
2. Intermediate: standard academic tone
3. Advanced: technical depth and precision

## Why This Is Useful

- converts raw notes into revision material quickly
- keeps all data on your machine
- supports both broad and topic-focused studying
- works offline after dependencies and model are installed

## Core Tech Stack

- Python 3.10+
- Streamlit UI
- LangChain orchestration
- langchain-community integrations (Ollama, Chroma, loaders, embeddings wrapper)
- ChromaDB persistent vector store
- sentence-transformers model: all-MiniLM-L6-v2
- Ollama local model runtime with llama3

## Project Structure

```text
study-guide-agent/
├── app.py
├── ingest.py
├── agent.py
├── README.md
├── requirements.txt
├── sample_data.csv
├── vectorstore/            # generated at runtime
└── tools/
    ├── __init__.py
    ├── summarizer.py
    ├── qa_generator.py
    └── flashcard.py
```

## System Architecture

```mermaid
flowchart TD
    U[User in Browser] --> S[Streamlit App\napp.py]
    S -->|Upload CSV/PDF| T[Temporary File]
    S -->|Settings: difficulty/output/topic| A[Agent Router\nagent.py]
    T --> I[Ingestion Pipeline\ningest.py]

    I --> L1[Document Loader\nCSVLoader or PyPDFLoader]
    L1 --> L2[Text Splitter\nRecursiveCharacterTextSplitter\nchunk_size=600 overlap=100]
    L2 --> E[Embeddings\nall-MiniLM-L6-v2]
    E --> V[(Chroma Vector Store\n./vectorstore)]

    A --> O[Ollama LLM\nllama3]
    A --> R[Retriever\nTop K=5 chunks]
    V --> R

    R --> TS[Summarizer Tool]
    R --> TQ[Q&A Tool]
    R --> TF[Flashcard Tool]
    O --> TS
    O --> TQ
    O --> TF

    TS --> OUT[Generated Study Output]
    TQ --> OUT
    TF --> OUT
    OUT --> S
    S --> U
```

## End-to-End Processing Flow

1. User uploads a CSV or PDF from the Streamlit interface.
2. App hashes file bytes and checks session state cache.
3. If file is new, app clears and recreates ./vectorstore.
4. Uploaded bytes are written to a temporary file path.
5. Ingestion loads documents:
   - PDF uses PyPDFLoader
   - CSV uses CSVLoader
6. Documents are chunked into overlapping segments (600/100).
7. Each chunk is embedded with all-MiniLM-L6-v2.
8. Chunk embeddings are persisted in Chroma at ./vectorstore.
9. Agent builds an Ollama client for llama3.
10. Retriever fetches top 5 relevant chunks for the topic query.
11. Selected tool builds a difficulty-aware prompt and invokes the LLM.
12. Output is rendered in Streamlit as markdown.

## Module Responsibilities

### app.py

- Defines UI layout and controls.
- Handles file upload and generation button event.
- Uses st.session_state to avoid unnecessary re-ingestion.
- Resets vectorstore only when uploaded file changes.
- Coordinates ingest_file and run_agent calls.
- Displays success and error states.

### ingest.py

- Selects proper loader by extension.
- Splits documents into retrieval-friendly chunks.
- Builds embeddings and stores vectors in Chroma.
- Persists index to disk and returns the vector DB object.

### agent.py

- Instantiates Ollama(model="llama3").
- Routes requests by output type:
  - Summary
  - Q&A Pairs
  - Flashcards

### tools/summarizer.py

- Retrieves top 5 chunks.
- Applies style instructions by difficulty.
- Produces concise, structured summaries grounded in retrieved context.

### tools/qa_generator.py

- Retrieves top 5 chunks.
- Enforces exactly 5 Q/A pairs.
- Uses difficulty-aware complexity constraints.

### tools/flashcard.py

- Retrieves top 5 chunks.
- Enforces exactly 5 flashcards in Front/Back format.
- Tunes phrasing depth to selected difficulty.

## Retrieval and Prompting Strategy

The application uses a retrieval-augmented generation pattern:

1. retrieve relevant context from vector DB
2. inject context into explicit prompts
3. constrain format and complexity
4. generate locally using llama3

This design improves grounding and reduces hallucinations compared with prompting without retrieval.

## Session and Storage Behavior

- st.session_state.vectordb stores the active in-memory vector DB object.
- st.session_state.uploaded_file_hash tracks whether the file changed.
- ./vectorstore is recreated for each newly uploaded file.
- Existing vectorstore is reused across reruns for the same uploaded content.

## Setup Instructions

## 1) Prerequisites

- Python 3.10 or newer
- Ollama installed and running
- Windows, macOS, or Linux

Recommended for best dependency compatibility:

- Python 3.10 or 3.11

## 2) Create and Activate a Virtual Environment

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3) Install Python Dependencies

```bash
pip install -r requirements.txt
```

## 4) Download the Local LLM

```bash
ollama pull llama3
```

Optional check:

```bash
ollama list
```

You should see llama3:latest in the output.

## 5) Run the Application

```bash
streamlit run app.py
```

If your environment has file watcher issues, run:

```bash
streamlit run app.py --server.fileWatcherType none
```

Open the Local URL shown by Streamlit.

## How To Use

1. Start the app.
2. Upload a CSV or PDF.
3. Choose difficulty level.
4. Choose output type.
5. Optionally enter a focus topic.
6. Click Generate Study Guide.
7. Review generated output in the main panel.

## Input Data Format

- CSV should contain meaningful textual columns. The included sample_data.csv has:
  - Topic
  - Content
- PDF should contain extractable text.

## Example Use Cases

- Turn lecture notes into quick revision flashcards.
- Generate oral exam Q&A drills from textbook pages.
- Produce beginner-to-advanced summaries from the same source.

## Troubleshooting

### Issue: No module named langchain_text_splitters

Cause: dependency not installed.
Fix:

```bash
pip install langchain-text-splitters
```

### Issue: Ollama model not found

Cause: llama3 is not downloaded.
Fix:

```bash
ollama pull llama3
```

### Issue: Port already in use

Cause: another Streamlit instance is running.
Fix:

```bash
streamlit run app.py --server.port 8502
```

### Issue: TLS timeout while pulling llama3

Cause: unstable network during model download.
Fix: rerun the same pull command; Ollama resumes partial downloads.

### Issue: Empty or weak output

Potential reasons:

- input file has too little text
- query is too narrow for available content
- extracted PDF text quality is poor

Fixes:

- use broader topic query
- upload richer source material
- verify PDF text can be copied manually

## Performance Notes

- First run may be slower due to embedding model initialization.
- Larger documents increase embedding and retrieval time.
- Generation speed depends on local hardware and llama3 inference speed.

## Privacy and Security

- No external LLM API keys are required.
- Data remains local to your machine and local Ollama runtime.
- Vector index is stored in ./vectorstore on disk.

## Limitations

- Single-document indexing per upload cycle (vectorstore resets on new file).
- No citation display for retrieved chunks in UI.
- No multi-user authentication layer.

## Possible Next Enhancements

- Multi-document corpus support with persistent collections.
- Source-citation rendering per generated statement.
- Export to PDF/Markdown/Anki formats.
- Prompt templates configurable from the UI.
- Optional answer quality scoring and self-check loops.

## Quick Start (One Block)

```bash
python -m venv .venv
# activate your venv
pip install -r requirements.txt
ollama pull llama3
streamlit run app.py
```

You now have a fully local study guide generation pipeline powered by retrieval + generation.
