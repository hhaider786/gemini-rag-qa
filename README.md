# WWII Q&A System — Retrieval-Augmented Generation with Gemini API

**NLP Assignment** | KIT719 Natural Language Processing | University of Tasmania | 2025

A Question & Answer system about World War II history, built with a 4-mode query router, ChromaDB vector search, SentenceTransformer embeddings, and Google Gemini API for generation.

---

## Architecture

```
User Query
     │
     ▼
route_query()
     │
     ├── RAG_ONLY ──────────────► ChromaDB vector search
     │                            → SentenceTransformer embeddings
     │                            → Retrieve top-k chunks
     │                            → Gemini (context-grounded prompt)
     │
     ├── GEMINI_ONLY ───────────► Gemini API (open-ended generation)
     │                            (analysis, explanation, broad questions)
     │
     ├── TOOL_ONLY ─────────────► Calculator (ToolManager)
     │                            → Gemini (historical context for result)
     │
     └── RAG_AND_TOOLS ─────────► ChromaDB + Calculator combined
                                  → Gemini (unified prompt)
```

### Routing Logic

| Mode | Triggers |
|---|---|
| `RAG_ONLY` | Document-specific phrases ("according to", "the text says"), specific factual keywords (when, where, who) |
| `GEMINI_ONLY` | General knowledge phrases (explain, why did, what is, overview of), analysis keywords |
| `TOOL_ONLY` | Calculation detected (numbers + arithmetic operators), no WWII context keywords |
| `RAG_AND_TOOLS` | Calculation detected + WWII context keywords (battle, war, Hitler, Stalin) |

---

## Components

| File | Role |
|---|---|
| `main.py` | `WWIIQASystem` class — routing logic, Gemini calls, answer assembly |
| `rag_system.py` | `SimpleRAGSystem` — ChromaDB, SentenceTransformer, chunking, search |
| `tools.py` | `ToolManager` — calculator tool, needs_calculation() detection |
| `prompts.py` | Prompt templates for each routing mode |
| `app.py` | Gradio web UI |
| `script.py` | CLI batch testing script |

---

## RAG Pipeline Details

### Document Chunking

```python
# Overlapping window chunking
chunk_text(text, chunk_size=500, overlap=50)
```

Each chunk overlaps 50 characters with the previous, preserving context at boundaries.

### Vector Store

- **Backend:** ChromaDB (in-memory)
- **Embeddings:** `SentenceTransformer` (all-MiniLM-L6-v2 or equivalent)
- **Retrieval:** Top-k cosine similarity search

### Prompt Construction (RAG_ONLY example)

```
You are a World War II history expert. Answer based ONLY on the provided context.

Context from WWII documents:
{retrieved_chunks}

Question: {query}

Instructions:
- Use ONLY information from the provided context
- Cite the source documents when possible
- If context doesn't contain enough information, say so
```

---

## Setup

### 1. Clone and install dependencies

```bash
git clone https://github.com/hhaider786/gemini-rag-qa.git
cd gemini-rag-qa
pip install -r requirements.txt
```

### 2. Configure API key

```bash
cp config.example.yml config.yml
```

Edit `config.yml` and add your Google Gemini API key:

```yaml
llm:
  api_key: "YOUR_GEMINI_API_KEY_HERE"
  model_name: "gemini-pro"
  temperature: 0.7
  max_tokens: 1024

rag:
  chunk_size: 500
  overlap: 50
  top_k: 5
```

Get a free Gemini API key at [Google AI Studio](https://makersuite.google.com/app/apikey).

### 3. Add documents

Place WWII PDF or TXT files in a `documents/` folder (create it if it doesn't exist):

```
documents/
└── your-wwii-document.pdf
```

### 4. Run

```bash
# Web UI (Gradio)
python app.py

# Command line
python main.py

# Batch evaluation
python script.py
```

---

## Example Queries by Mode

```python
# RAG_ONLY — factual, document-specific
"What does the document say about Operation Barbarossa?"
"When did the Battle of Stalingrad end?"

# GEMINI_ONLY — analysis, explanation
"Explain why the Holocaust happened"
"What is the significance of D-Day?"

# TOOL_ONLY — pure calculation
"Calculate 1945 - 1939"

# RAG_AND_TOOLS — documents + calculation
"How long did the Battle of Stalingrad last and what happened?"
```

---

## Evaluation

The `Evaluation/` directory contains question sets used to assess system performance:

- `baseline_questions.json` — straightforward factual questions
- `difficult_questions.json` — multi-hop reasoning, ambiguous queries, edge cases

---

## Tech Stack

| Category | Technology |
|---|---|
| **LLM** | Google Gemini API (`google-generativeai`) |
| **Vector Store** | ChromaDB |
| **Embeddings** | SentenceTransformers |
| **PDF Parsing** | PyPDF2 |
| **Web UI** | Gradio |
| **Config** | PyYAML |
| **Language** | Python 3.10+ |

---

## Skills Demonstrated

- RAG pipeline design (chunking → embedding → retrieval → generation)
- Vector database usage (ChromaDB)
- LLM function calling and prompt engineering (Gemini API)
- Query routing architecture (4-mode dispatcher)
- Sentence embedding and semantic similarity search
- Gradio UI integration
- Evaluation dataset design for NLP systems
