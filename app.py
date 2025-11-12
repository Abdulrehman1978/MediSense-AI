"""
Disease Symptom Checker - Streamlit Web Interface
A user-friendly web app for disease diagnosis using RAG + LLM
"""

import streamlit as st
import sys
from pathlib import Path
import time

# Import our modules
from disease_rag_system import DiseaseRAGSystem
from llm_interface import create_llm_interface, DiseaseLLMAnalyzer
import prepare_knowledge_base


# Page configuration
st.set_page_config(
    page_title="MediSense AI",
    page_icon="⚕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .free-badge {
        background-color: #28a745;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-weight: bold;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_system(provider):
    """Initialize RAG system and LLM (cached)"""
    with st.spinner(f"Initializing system with {provider}..."):
        # Check if knowledge base exists
        kb_path = Path('data/disease_knowledge_base.json')
        if not kb_path.exists():
            st.info("Creating knowledge base for the first time...")
            prepare_knowledge_base.main()

        # Initialize RAG system
        rag = DiseaseRAGSystem()

        # Initialize LLM
        llm = create_llm_interface(provider=provider)

        # Create analyzer
        analyzer = DiseaseLLMAnalyzer(rag, llm)

    return rag, analyzer


def detect_providers():
    """Detect available LLM providers"""
    providers = []

    # Check Ollama
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            providers.append(("ollama", "Ollama (FREE - Local)", "✓", True))
    except:
        providers.append(("ollama", "Ollama (FREE - Not Running)", "!", False))

    # Check Hugging Face
    try:
        import transformers
        import torch
        providers.append(("huggingface", "Hugging Face (FREE - Local)", "✓", True))
    except:
        providers.append(("huggingface", "Hugging Face (Not Installed)", "X", False))

    # Check API keys
    import os
    if os.environ.get('OPENAI_API_KEY'):
        providers.append(("openai", "OpenAI GPT (PAID)", "✓", True))
    else:
        providers.append(("openai", "OpenAI (No API Key)", "-", False))

    if os.environ.get('ANTHROPIC_API_KEY'):
        providers.append(("anthropic", "Anthropic Claude (PAID)", "✓", True))
    else:
        providers.append(("anthropic", "Anthropic (No API Key)", "-", False))

    return providers


def main():
    """Main Streamlit application"""

    # Header
    st.markdown('<h1 class="main-header">MediSense AI</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Intelligent Disease Symptom Analysis</p>', unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.header("Settings")

        # Provider selection
        st.subheader("LLM Provider")
        providers = detect_providers()

        # Show provider status
        for code, name, icon, available in providers:
            if available:
                st.success(f"{icon} {name}")
            else:
                st.warning(f"{icon} {name}")

        # Select available provider
        available_providers = [p for p in providers if p[3]]

        if not available_providers:
            st.error("No LLM providers available!")
            st.markdown("""
            **To use this app, install one of these:**

            **Option 1 (Recommended):**
            - Install Ollama from [ollama.ai](https://ollama.ai)
            - Run: `ollama run llama3.2`

            **Option 2:**
            - Install: `pip install transformers torch`
            - Select Hugging Face as provider
            """)
            st.stop()

        provider_choice = st.selectbox(
            "Choose Provider",
            options=[p[0] for p in available_providers],
            format_func=lambda x: next(p[1] for p in available_providers if p[0] == x),
            help="Select which AI model to use for analysis"
        )

        st.divider()

        # About section
        st.subheader("About")
        st.markdown("""
        This tool uses:
        - **RAG** (Retrieval-Augmented Generation)
        - **41 diseases** in knowledge base
        - **133 symptoms** tracked
        - **Evidence-based** medical info

        **Disclaimer:** This is for informational
        purposes only. Always consult healthcare
        professionals for medical advice.
        """)

    # Main content area
    tab1, tab2, tab3, tab4 = st.tabs(["Symptom Checker", "Demo Cases", "Browse Diseases", "About"])

    with tab1:
        symptom_checker_tab(provider_choice)

    with tab2:
        demo_cases_tab(provider_choice)

    with tab3:
        browse_diseases_tab()

    with tab4:
        about_tab()


def symptom_checker_tab(provider):
    """Symptom checker interface"""
    st.header("Enter Your Symptoms")

    # Initialize system
    try:
        rag, analyzer = initialize_system(provider)
    except Exception as e:
        st.error(f"Error initializing system: {e}")
        return

    # Get all available symptoms
    all_symptoms = rag.get_all_symptoms()

    # Symptom input methods
    input_method = st.radio(
        "How would you like to enter symptoms?",
        ["Select from list", "Type manually"],
        horizontal=True
    )

    symptoms = []

    if input_method == "Select from list":
        st.info(f"Choose symptoms from {len(all_symptoms)} available options")
        symptoms = st.multiselect(
            "Select symptoms (you can select multiple)",
            options=all_symptoms,
            help="Start typing to filter symptoms"
        )
    else:
        symptom_input = st.text_area(
            "Enter symptoms (comma-separated)",
            placeholder="Example: fever, cough, headache, fatigue",
            help="Enter symptoms separated by commas"
        )
        if symptom_input:
            symptoms = [s.strip().replace(' ', '_').lower() for s in symptom_input.split(',')]
            symptoms = [s for s in symptoms if s]

    # Set default number of diseases to analyze
    top_k = 5

    # Analyze button
    if st.button("Analyze Symptoms", type="primary", use_container_width=True):
        if not symptoms:
            st.warning("Please enter at least one symptom!")
        else:
            analyze_symptoms(symptoms, analyzer, rag, top_k)


def analyze_symptoms(symptoms, analyzer, rag, top_k):
    """Analyze symptoms and display results"""

    st.divider()
    st.subheader("Analysis Results")

    # Show entered symptoms
    st.markdown("**Your Symptoms:**")
    cols = st.columns(min(len(symptoms), 4))
    for idx, symptom in enumerate(symptoms):
        with cols[idx % len(cols)]:
            st.info(f"• {symptom.replace('_', ' ')}")

    # Check for emergency
    is_emergency, emergency_symptoms = rag.check_emergency_symptoms(symptoms)

    if is_emergency:
        st.markdown("""
        <div class="error-box">
            <h3>EMERGENCY ALERT</h3>
            <p><strong>Emergency symptoms detected:</strong> {}</p>
            <p><strong>SEEK IMMEDIATE MEDICAL ATTENTION!</strong></p>
        </div>
        """.format(', '.join(emergency_symptoms)), unsafe_allow_html=True)

    # Progress bar
    progress_bar = st.progress(0, text="Starting analysis...")

    # Retrieve diseases
    progress_bar.progress(20, text="Retrieving relevant diseases from knowledge base...")
    time.sleep(0.3)
    retrieved_docs = rag.retrieve_relevant_diseases(symptoms, top_k=top_k)

    # Show matching diseases
    progress_bar.progress(40, text="Found matching diseases...")
    st.markdown("### Top Matching Diseases")

    for i, doc in enumerate(retrieved_docs[:3], 1):
        with st.expander(f"#{i}: {doc['disease'].title()} - {doc['confidence_percentage']}% confidence", expanded=(i==1)):
            col1, col2 = st.columns([2, 1])

            with col1:
                st.markdown(f"**Description:**")
                st.write(doc['description'])

                st.markdown(f"**Matching Symptoms:** ({doc['symptom_overlap_count']} match)")
                if doc['symptom_overlap']:
                    for symptom in doc['symptom_overlap']:
                        st.success(f"{symptom.replace('_', ' ')}")

            with col2:
                st.metric("Confidence", f"{doc['confidence_percentage']}%")
                st.metric("Symptom Match", f"{doc['symptom_overlap_count']}/{len(symptoms)}")

                st.markdown(f"**Urgency:**")
                st.caption(doc['urgency'])

                st.markdown("**Precautions:**")
                for prec in doc['precautions'][:3]:
                    st.caption(f"• {prec}")

    # LLM Analysis
    progress_bar.progress(60, text="Generating AI analysis...")
    time.sleep(0.3)

    try:
        result = analyzer.analyze_symptoms(symptoms, top_k=top_k)

        progress_bar.progress(100, text="Analysis complete!")
        time.sleep(0.3)
        progress_bar.empty()

        # Display LLM analysis
        st.divider()
        st.markdown("### AI Medical Analysis")

        st.markdown("""
        <div class="success-box">
        {}
        </div>
        """.format(result['llm_analysis'].replace('\n', '<br>')), unsafe_allow_html=True)

        # References
        with st.expander("Medical References"):
            for ref in result['references']:
                st.markdown(f"**[{ref['ref_number']}] {ref['disease']}** - {ref['confidence']}% confidence")
                st.caption(ref['description'][:200] + "...")
                st.caption(f"Matching symptoms: {', '.join(ref['matching_symptoms'][:5])}")
                st.divider()

    except Exception as e:
        progress_bar.empty()
        st.error(f"Error during AI analysis: {e}")

    # Disclaimer
    st.divider()
    st.markdown("""
    <div class="warning-box">
        <strong>Important Disclaimer:</strong><br>
        This analysis is for informational purposes only and should not replace professional
        medical advice, diagnosis, or treatment. Always consult qualified healthcare providers
        for medical concerns.
    </div>
    """, unsafe_allow_html=True)


def demo_cases_tab(provider):
    """Demo cases interface"""
    st.header("Demo Cases")
    st.markdown("Try these pre-configured cases to see the system in action")

    demo_cases = [
        {
            'name': 'Fungal Infection',
            'symptoms': ['itching', 'skin_rash', 'nodal_skin_eruptions', 'dischromic_patches'],
            'description': 'Common skin infection symptoms'
        },
        {
            'name': 'Common Cold',
            'symptoms': ['continuous_sneezing', 'chills', 'fatigue', 'cough', 'headache'],
            'description': 'Typical cold and flu symptoms'
        },
        {
            'name': 'Diabetes Indicators',
            'symptoms': ['fatigue', 'weight_loss', 'excessive_hunger', 'increased_appetite', 'polyuria'],
            'description': 'Classic diabetes warning signs'
        }
    ]

    # Display demo cases
    cols = st.columns(len(demo_cases))

    for idx, case in enumerate(demo_cases):
        with cols[idx]:
            st.markdown(f"### {case['name']}")
            st.caption(case['description'])
            st.markdown("**Symptoms:**")
            for symptom in case['symptoms']:
                st.caption(f"• {symptom.replace('_', ' ')}")

            if st.button(f"Analyze", key=f"demo_{idx}", use_container_width=True):
                st.session_state['demo_case'] = case
                st.session_state['run_demo'] = True

    # Run selected demo
    if st.session_state.get('run_demo', False):
        st.divider()
        case = st.session_state['demo_case']
        st.subheader(f"Analyzing: {case['name']}")

        try:
            rag, analyzer = initialize_system(provider)
            analyze_symptoms(case['symptoms'], analyzer, rag, 5)
        except Exception as e:
            st.error(f"Error: {e}")

        st.session_state['run_demo'] = False


def browse_diseases_tab():
    """Browse all diseases in knowledge base"""
    st.header("Browse Diseases")

    try:
        rag, _ = initialize_system("ollama")  # Just need RAG, provider doesn't matter

        st.info(f"Browse through {len(rag.knowledge_base)} diseases in our knowledge base")

        # Search/filter
        search = st.text_input("Search diseases", placeholder="Type to filter...")

        # Filter diseases
        diseases = rag.knowledge_base
        if search:
            diseases = [d for d in diseases if search.lower() in d['disease'].lower()]

        st.markdown(f"**Showing {len(diseases)} diseases**")

        # Display diseases
        for disease in diseases:
            with st.expander(f"{disease['disease'].title()}"):
                col1, col2 = st.columns([2, 1])

                with col1:
                    st.markdown("**Description:**")
                    st.write(disease['description'])

                    st.markdown("**Common Symptoms:**")
                    symptom_cols = st.columns(2)
                    for idx, symptom in enumerate(disease['symptoms'][:10]):
                        with symptom_cols[idx % 2]:
                            st.caption(f"• {symptom.replace('_', ' ')}")

                with col2:
                    st.markdown(f"**Urgency Level:**")
                    st.markdown(f"{disease['urgency']}")

                    st.markdown("**Precautions:**")
                    for prec in disease['precautions']:
                        st.caption(f"• {prec}")

                    st.metric("Total Symptoms", disease['num_symptoms'])
                    st.metric("Avg Severity", f"{disease['avg_severity']}/7")

    except Exception as e:
        st.error(f"Error loading diseases: {e}")


def about_tab():
    """About page with project information"""
    st.header("About MediSense AI")

    st.markdown("""
    ## Overview

    **MediSense AI** is an intelligent medical diagnosis assistance system that combines
    **Retrieval-Augmented Generation (RAG)** with **Large Language Models (LLMs)** to provide intelligent
    disease suggestions based on patient-reported symptoms.

    This system prioritizes **privacy**, **accessibility**, and **accuracy** by running entirely on local
    AI models - no API costs, no credit card required, and your data stays private on your computer.
    """)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### Key Technologies

        **RAG System:**
        - Retrieval-Augmented Generation architecture
        - FAISS vector database for semantic search
        - Sentence transformers for embeddings
        - Top-K disease retrieval algorithm

        **LLM Integration:**
        - Ollama (FREE - Local models)
        - Hugging Face (FREE - Direct loading)
        - OpenAI GPT (Optional paid)
        - Anthropic Claude (Optional paid)

        **Medical Knowledge Base:**
        - 41 diseases documented
        - 133 unique symptoms tracked
        - 4,920 disease-symptom mappings
        - Severity weights (1-7 scale)
        - Evidence-based precautionary measures
        """)

    with col2:
        st.markdown("""
        ### System Architecture

        **Data Flow:**
        1. User enters symptoms
        2. Emergency symptom detection
        3. Semantic encoding with transformers
        4. FAISS vector similarity search
        5. Retrieve top-K relevant diseases
        6. LLM contextualized analysis
        7. Formatted output with references

        **Core Components:**
        - `app.py` - Streamlit web interface
        - `disease_rag_system.py` - RAG engine
        - `llm_interface.py` - LLM abstractions
        - `prepare_knowledge_base.py` - Data processing
        - `main.py` - CLI interface
        """)

    st.divider()

    st.markdown("""
    ### Features & Capabilities
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        **Analysis Features:**
        - Semantic symptom matching
        - Confidence scoring (%)
        - Symptom overlap analysis
        - Urgency level assessment
        - Emergency detection
        """)

    with col2:
        st.markdown("""
        **AI-Powered:**
        - Contextualized diagnosis
        - Medical reasoning
        - Pattern recognition
        - Evidence-based recommendations
        - Citation and references
        """)

    with col3:
        st.markdown("""
        **User Experience:**
        - Multiple input methods
        - Demo cases
        - Disease browser
        - Real-time analysis
        - Progress indicators
        """)

    st.divider()

    st.markdown("""
    ### Privacy & Data Security

    **With Local Models (Ollama/Hugging Face):**
    - All processing happens on your computer
    - No data sent to external servers
    - No tracking or analytics
    - Completely offline capable
    - Unlimited free usage

    **With Cloud APIs (OpenAI/Anthropic):**
    - Data sent to provider servers for processing
    - Subject to provider's privacy policies
    - API costs apply
    - Internet connection required

    **Recommendation:** Use Ollama or Hugging Face for complete privacy and zero cost.
    """)

    st.divider()

    st.markdown("""
    ### Performance & Requirements

    **System Requirements:**
    - **Minimum:** 4GB RAM, modern browser
    - **Recommended:** 8GB+ RAM, Ollama installed
    - **Internet:** First-time model download only

    **Performance:**
    - **First run:** 5-10 seconds (model loading)
    - **Subsequent runs:** 1-3 seconds per query
    - **Memory usage:** ~500MB
    - **Disk space:** ~1GB for models
    """)

    st.divider()

    st.markdown("""
    ### Medical Datasets

    The system uses curated medical datasets:
    - **symptom_Description.csv** - Disease descriptions and medical information
    - **symptom_precaution.csv** - Recommended precautionary measures
    - **Symptom-severity.csv** - Symptom severity weights (1-7 scale)
    - **dataset.csv** - Comprehensive disease-symptom training data

    All data is processed into a structured knowledge base with rich text descriptions for optimal retrieval.
    """)

    st.divider()

    st.markdown("""
    ### How RAG Works

    **Indexing Phase (One-time):**
    1. Load medical datasets from CSV files
    2. Clean and standardize data
    3. Generate rich text documents for each disease
    4. Create sentence embeddings using transformers
    5. Build FAISS vector index for fast similarity search
    6. Cache index for instant subsequent loads

    **Query Phase (Real-time):**
    1. User enters symptoms (dropdown or text)
    2. Check for emergency symptoms
    3. Encode symptoms to vector embeddings
    4. Search FAISS index for semantic similarity
    5. Retrieve top-K most relevant diseases
    6. Format context with retrieved information
    7. Send to LLM with engineered prompt
    8. Receive intelligent analysis with citations
    9. Display results with confidence scores
    """)

    st.divider()

    st.markdown("""
    ### Supported LLM Providers

    **Ollama (Recommended - FREE):**
    - Install from: https://ollama.ai
    - Local execution on your machine
    - Fast response times
    - No API costs
    - Models: llama3.2, mistral, phi, etc.

    **Hugging Face (Backup - FREE):**
    - No installation required
    - Auto-downloads models (~1GB)
    - Runs locally
    - Models: google/flan-t5, facebook/opt, etc.

    **OpenAI (Optional - PAID):**
    - GPT-3.5-turbo, GPT-4
    - Cloud-based
    - Requires API key

    **Anthropic (Optional - PAID):**
    - Claude 3.5 Sonnet models
    - Cloud-based
    - Requires API key
    """)

    st.divider()

    st.markdown("""
    ### Important Disclaimers

    **MEDICAL DISCLAIMER:**

    This system is for **educational and informational purposes only**. It is **NOT a substitute**
    for professional medical advice, diagnosis, or treatment.

    **Key Points:**
    - Always consult qualified healthcare providers for medical concerns
    - Emergency symptoms require immediate medical attention
    - The system's suggestions are based on limited training data (41 diseases)
    - Not all medical conditions are covered
    - Individual medical history and context matter
    - This tool cannot replace a doctor's expertise and judgment

    **Emergency Warning:**

    If you experience any emergency symptoms (chest pain, difficulty breathing, severe bleeding, etc.),
    **SEEK IMMEDIATE MEDICAL ATTENTION**. Do not rely solely on this system for emergency situations.
    """)

    st.divider()

    st.markdown("""
    ### Version & Credits

    **Version:** 1.0
    **Built with:** Python, Streamlit, FAISS, Transformers

    **Credits:**
    - **Medical Datasets:** Curated open medical symptom datasets
    - **Embeddings:** sentence-transformers library (Hugging Face)
    - **Vector Search:** FAISS by Meta AI
    - **LLMs:** Ollama, Hugging Face, OpenAI, Anthropic
    - **Web Framework:** Streamlit

    **License:** Open source for educational purposes
    """)


if __name__ == "__main__":
    main()
