# MediSense

A medical symptom analysis system that combines **Retrieval-Augmented Generation (RAG)** with **Large Language Models** to suggest possible conditions from patient-reported symptoms.

Built with FAISS vector search, sentence-transformer embeddings, and a pluggable LLM backend supporting Ollama, HuggingFace, OpenAI, and Anthropic.

---

## Architecture

```
Symptoms ──► Sentence-Transformer ──► FAISS Index ──► Top-K Diseases ──► LLM ──► Analysis
                (encoding)            (retrieval)     (context)        (generation)
```

```mermaid
flowchart LR
    A[User Symptoms] --> B[Sentence Encoder]
    B --> C[FAISS Vector Search]
    C --> D[Top-K Retrieval]
    D --> E[LLM Analysis]
    E --> F[Structured Report]
    G[(Knowledge Base\n41 diseases\n133 symptoms)] --> C
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install a local LLM (recommended)
#    Download Ollama from https://ollama.ai, then:
ollama run llama3.2

# 3. Launch
streamlit run app.py
```

The knowledge base is built automatically on first run from the CSV datasets in `Datasets/`.

## Project Structure

```
MediSense-AI/
├── app.py                     # Streamlit web interface
├── disease_rag_system.py      # RAG engine (FAISS + embeddings)
├── llm_interface.py           # LLM provider abstraction layer
├── prepare_knowledge_base.py  # CSV → JSON pipeline
├── main.py                    # CLI interface
├── run_app.py                 # Streamlit launcher wrapper
├── Datasets/                  # Raw medical CSV data
│   ├── dataset.csv            # Disease-symptom mappings
│   ├── symptom_Description.csv
│   ├── symptom_precaution.csv
│   └── Symptom-severity.csv
├── requirements.txt
├── .env.example
└── .gitignore
```

## LLM Providers

| Provider | Type | Setup |
|---|---|---|
| **Ollama** | Local | `ollama run llama3.2` |
| **HuggingFace** | Local | `pip install transformers torch` |
| **OpenAI** | Cloud | Set `OPENAI_API_KEY` |
| **Anthropic** | Cloud | Set `ANTHROPIC_API_KEY` |

The system auto-detects the best available provider. Use `--provider <name>` to override.

## CLI Usage

```bash
# Interactive mode
python main.py --interactive

# Single query
python main.py --symptoms "fever,cough,headache"

# Demo cases
python main.py --demo

# Verbose logging
python main.py --demo -v
```

## Tech Stack

| Component | Technology |
|---|---|
| Vector search | FAISS (Meta) |
| Embeddings | sentence-transformers (`paraphrase-MiniLM-L3-v2`) |
| Web UI | Streamlit |
| Data processing | pandas, NumPy |
| LLM orchestration | Custom provider abstraction |

## Knowledge Base

- **41** diseases with medical descriptions
- **133** unique symptoms with severity weights (1-7)
- **4,920** disease-symptom mappings
- Emergency symptom detection (severity ≥ 7)
- Urgency classification (Mild / Moderate / Urgent)

## Disclaimer

This system is for **educational and informational purposes only**. It is not a substitute for professional medical advice, diagnosis, or treatment. Always consult qualified healthcare providers for medical concerns.
