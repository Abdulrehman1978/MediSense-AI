# MediSense AI

## Intelligent Disease Symptom Analysis - 100% FREE

An advanced AI-powered medical diagnosis assistance system that uses **Retrieval-Augmented Generation (RAG)** with **Large Language Models (LLM)** to provide intelligent disease suggestions based on patient-reported symptoms.

### Cost: $0.00 - Completely Free!

This system now supports **FREE local LLM models**:
- **Ollama** - Fast local models (Recommended!)
- **Hugging Face** - Direct model loading
- ~~OpenAI~~ / ~~Anthropic~~ - (Optional paid services)

---

## **HOW TO RUN** - Choose Your Guide:

### **[COMPLETE_SETUP_STEPS.md](COMPLETE_SETUP_STEPS.md)** - **START HERE!**
   Complete walkthrough from zero to running app. Perfect for beginners!

### **[HOW_TO_RUN.txt](HOW_TO_RUN.txt)**
   Quick reference card with all commands in one place.

### **[QUICKSTART.md](QUICKSTART.md)**
   Fast setup guide for experienced users.

---

### Two Ways to Use:

1. **Web Interface (Recommended)** - Beautiful browser UI, no terminal needed!
   - Run: `streamlit run app.py` or `start_web_app.bat`
   - See [STREAMLIT_GUIDE.md](STREAMLIT_GUIDE.md)

2. **Command Line** - For advanced users
   - Run: `python main.py --demo`
   - See [FREE_SETUP_GUIDE.md](FREE_SETUP_GUIDE.md)

## Features

- **Beautiful Web Interface**: User-friendly browser UI with tabs, dropdowns, and visualizations
- **FREE Local LLMs**: Run on your computer with Ollama or Hugging Face - No API costs!
- **Privacy**: Your medical data never leaves your computer
- **Unlimited**: No rate limits or quotas
- **Semantic Search**: Uses sentence embeddings and FAISS vector database for accurate disease retrieval
- **LLM Integration**: Supports Ollama (FREE), Hugging Face (FREE), OpenAI, and Anthropic
- **Emergency Detection**: Automatically flags critical symptoms requiring immediate attention
- **Evidence-Based**: Provides references to medical descriptions, symptoms, and precautions
- **Confidence Scoring**: Shows match percentages and symptom overlap analysis
- **Multiple Modes**: Symptom checker, demo cases, and disease browser

## System Architecture

```
User Input (Symptoms)
        ↓
Emergency Symptom Detection
        ↓
RAG System:
  1. Encode symptoms using sentence-transformers
  2. Search FAISS vector index
  3. Retrieve top-k most relevant diseases
        ↓
LLM Analysis:
  - Contextualized diagnosis
  - Urgency assessment
  - Detailed recommendations
        ↓
Formatted Report with References
```

## Dataset

The system uses curated medical datasets containing:
- **41 diseases** with detailed descriptions
- **133 unique symptoms** with severity weights
- **4,920 disease-symptom mappings**
- **Precautionary measures** for each condition

### Dataset Files

- `symptom_Description.csv` - Disease descriptions
- `symptom_precaution.csv` - Recommended precautions
- `Symptom-severity.csv` - Symptom severity weights (1-7 scale)
- `dataset.csv` - Disease-symptom training data

## Quick Start (FREE - 5 Minutes)

### Option 1: Ollama (Recommended - Easiest)

**Step 1:** Install Ollama
- Download from: https://ollama.ai
- Install and it will start automatically

**Step 2:** Download a model (one time)
```bash
ollama run llama3.2
```

**Step 3:** Install Python dependencies
```bash
pip install -r requirements.txt
```

**Step 4:** Run the system
```bash
python main.py --demo
```

**That's it! No API keys, no costs!**

### Option 2: Hugging Face (No Installation Required)

```bash
# Install dependencies
pip install -r requirements.txt

# Run with Hugging Face models
python main.py --demo --provider huggingface
```

First run downloads the model (~1GB), then it's cached and fast!

**For detailed FREE setup instructions, see [FREE_SETUP_GUIDE.md](FREE_SETUP_GUIDE.md)**

---

## Installation Details

### 1. Clone or Download the Project

```bash
cd Gen-AI_project
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- pandas, numpy - Data processing
- sentence-transformers - Embedding generation
- faiss-cpu - Vector similarity search
- transformers, torch - FREE local LLM support
- requests - Ollama integration
- scikit-learn, nltk, tqdm - ML utilities

**Optional (for paid APIs):**
- openai - OpenAI API (comment out if not using)
- anthropic - Anthropic API (comment out if not using)

### 3. Choose Your LLM Provider

**FREE Options (Recommended):**

**A) Ollama** (Best experience)
```bash
# Install from https://ollama.ai
ollama run llama3.2
# Then run: python main.py --demo
```

**B) Hugging Face** (Always works)
```bash
# No setup needed, just run:
python main.py --demo --provider huggingface
```

**Paid Options (Optional):**

**C) OpenAI** (Requires API key)
```bash
export OPENAI_API_KEY='your-key'  # Linux/Mac
set OPENAI_API_KEY=your-key       # Windows
```

**D) Anthropic** (Requires API key)
```bash
export ANTHROPIC_API_KEY='your-key'  # Linux/Mac
set ANTHROPIC_API_KEY=your-key       # Windows
```

## Quick Start Examples

### Run Demo Cases

```bash
python main.py --demo
```

This runs 3 predefined demo cases showing the system's capabilities.

### Interactive Mode

```bash
python main.py --interactive
```

Enter symptoms interactively and get real-time analysis.

### Single Query

```bash
python main.py --symptoms "fever,cough,headache,fatigue"
```

### Specify LLM Provider

```bash
python main.py --symptoms "itching,skin_rash" --provider anthropic
```

## Usage Examples

### Example 1: Fungal Infection

```bash
python main.py --symptoms "itching,skin_rash,nodal_skin_eruptions,dischromic_patches"
```

**Output includes:**
- Confidence scores for each possible disease
- Symptom match percentages
- Detailed LLM analysis
- Precautionary measures
- Medical references

### Example 2: Emergency Symptoms

```bash
python main.py --symptoms "chest_pain,breathlessness,weakness_in_limbs"
```

**System will:**
- Detect emergency symptoms
- Issue urgent warnings
- Recommend immediate medical attention
- Provide emergency precautions

### Example 3: Interactive Diagnosis

```bash
python main.py --interactive
```

```
Symptoms: continuous_sneezing, chills, fatigue, cough, headache

# System analyzes and provides:
# - Top 5 matching diseases
# - Confidence percentages
# - LLM medical analysis
# - Recommendations
```

## System Components

### 1. Knowledge Base Preparation (`prepare_knowledge_base.py`)

Processes raw datasets into a structured knowledge base:
- Cleans and standardizes data
- Creates disease-symptom mappings
- Calculates severity scores
- Generates rich text documents for embedding

**Run manually:**
```bash
python prepare_knowledge_base.py
```

### 2. RAG System (`disease_rag_system.py`)

Core retrieval system:
- Loads sentence-transformer model (all-MiniLM-L6-v2)
- Builds/loads FAISS vector index
- Performs semantic similarity search
- Detects emergency symptoms
- Formats retrieval context for LLM

### 3. LLM Interface (`llm_interface.py`)

Handles LLM communication:
- Abstracts OpenAI and Anthropic APIs
- Creates diagnostic prompts
- Formats responses
- Manages analysis workflow

### 4. Main Application (`main.py`)

User-facing interface:
- Command-line argument parsing
- Demo, interactive, and single-query modes
- Automatic knowledge base setup
- API key detection

## Output Format

The system provides:

### 1. Urgency Assessment
- Emergency symptom detection
- Urgency level rating
- Immediate action recommendations

### 2. Top Matching Diseases
- Ranked by confidence score
- Symptom overlap analysis
- Evidence from knowledge base

### 3. LLM Analysis
- Detailed medical interpretation
- Reasoning for each diagnosis
- Symptom pattern analysis
- Comprehensive recommendations

### 4. Medical References
- Source disease descriptions
- Matching symptom lists
- Precautionary measures
- Confidence scores

## Advanced Usage

### Custom Knowledge Base

Modify datasets in `Datasets/` folder and regenerate:

```bash
python prepare_knowledge_base.py
```

### Different Embedding Models

Edit `disease_rag_system.py`:

```python
rag = DiseaseRAGSystem(model_name='all-mpnet-base-v2')  # More accurate but slower
```

### Adjust Retrieval

```python
# Retrieve more diseases
result = analyzer.analyze_symptoms(symptoms, top_k=10)
```

### Use as Library

```python
from disease_rag_system import DiseaseRAGSystem
from llm_interface import create_llm_interface, DiseaseLLMAnalyzer

# Initialize
rag = DiseaseRAGSystem()
llm = create_llm_interface(provider="openai")
analyzer = DiseaseLLMAnalyzer(rag, llm)

# Analyze
result = analyzer.analyze_symptoms(["fever", "cough", "headache"])
print(result['llm_analysis'])
```

## File Structure

```
Gen-AI_project/
├── Datasets/                      # Medical datasets (CSV files)
│   ├── dataset.csv
│   ├── symptom_Description.csv
│   ├── symptom_precaution.csv
│   └── Symptom-severity.csv
├── data/                          # Generated files
│   ├── disease_knowledge_base.json
│   ├── faiss_index.bin
│   └── disease_embeddings.pkl
├── prepare_knowledge_base.py      # Dataset processing
├── disease_rag_system.py          # RAG implementation
├── llm_interface.py               # LLM integration
├── main.py                        # Main application
├── requirements.txt               # Dependencies
└── README.md                      # This file
```

## How RAG Works in This System

### 1. Indexing Phase (One-time)
```
Medical Datasets → Clean & Structure → Rich Text Documents
                                              ↓
                                    Sentence Embeddings
                                              ↓
                                    FAISS Vector Index
```

### 2. Query Phase (Real-time)
```
User Symptoms → Encode to Vector → FAISS Search → Top-K Diseases
                                                         ↓
                                            Format Context + Retrieved Info
                                                         ↓
                                              LLM Prompt Engineering
                                                         ↓
                                            Intelligent Analysis + Citations
```

## Performance Notes

- **First run**: Downloads embedding model (~80MB) and builds FAISS index (~5 seconds)
- **Subsequent runs**: Loads cached index instantly
- **Query time**: 1-3 seconds per analysis (embedding + retrieval + LLM)
- **Memory usage**: ~500MB (model + index + LLM)

## Limitations & Disclaimers

**IMPORTANT:**
- This system is for **educational and informational purposes only**
- **NOT a substitute** for professional medical advice, diagnosis, or treatment
- Always consult qualified healthcare providers for medical concerns
- Emergency symptoms require immediate medical attention
- The system's suggestions are based on limited training data (41 diseases)

## Troubleshooting

### "Knowledge base not found"
```bash
python prepare_knowledge_base.py
```

### "No API keys found"
Set environment variables:
```bash
export OPENAI_API_KEY='your-key'
# or
export ANTHROPIC_API_KEY='your-key'
```

### FAISS installation issues
On Windows, you might need:
```bash
pip install faiss-cpu --no-cache
```

### Slow embedding generation
First run downloads the model. Subsequent runs are fast.

## Future Enhancements

- Web interface using Streamlit
- Support for more diseases and symptoms
- Multi-language support
- Integration with medical knowledge graphs
- Patient history tracking
- Severity prediction models
- Drug interaction checking

## License

This project uses open medical datasets for educational purposes.

## Credits

- **Datasets**: Curated medical symptom datasets
- **Embeddings**: sentence-transformers library
- **Vector Search**: FAISS by Meta AI
- **LLMs**: OpenAI GPT & Anthropic Claude

---

**Built with RAG + LLM for intelligent, evidence-based disease diagnosis**
