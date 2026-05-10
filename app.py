"""
MediSense -- Streamlit web interface.

Provides a polished, dark-themed UI for symptom analysis powered by
the RAG retrieval engine and pluggable LLM backends.
"""

import logging
import os
from pathlib import Path

import streamlit as st

from disease_rag_system import DiseaseRAGSystem
from llm_interface import DiseaseLLMAnalyzer, create_llm_interface
import prepare_knowledge_base

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════
# Page config  (must be first Streamlit call)
# ═══════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="MediSense",
    page_icon="M",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════════════════════════════════
# Design system -- injected CSS
# ═══════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
/* ---------- base palette ---------- */
:root {
    --bg-primary: #0e1117;
    --bg-card: #161b22;
    --bg-card-hover: #1c2333;
    --accent: #58a6ff;
    --accent-dim: rgba(88,166,255,.12);
    --text-primary: #e6edf3;
    --text-secondary: #8b949e;
    --border: #30363d;
    --success: #3fb950;
    --warning: #d29922;
    --danger: #f85149;
}

/* ---------- header ---------- */
.medisense-header {
    text-align: center;
    padding: 2.5rem 0 0.5rem;
}
.medisense-header h1 {
    font-size: 2.6rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    background: linear-gradient(135deg, #58a6ff 0%, #3fb950 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.medisense-header p {
    color: var(--text-secondary);
    font-size: 1.05rem;
    margin-top: 0.3rem;
}

/* ---------- metric cards ---------- */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1.5rem 0;
}
.metric-card {
    flex: 1;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem;
    text-align: center;
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: var(--accent); }
.metric-card .value {
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--accent);
}
.metric-card .label {
    font-size: 0.82rem;
    color: var(--text-secondary);
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ---------- result card ---------- */
.result-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s;
}
.result-card:hover { border-color: var(--accent); }
.result-card h4 {
    margin: 0 0 0.5rem;
    color: var(--text-primary);
}
.result-card .conf-badge {
    display: inline-block;
    background: var(--accent-dim);
    color: var(--accent);
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 600;
}

/* ---------- alert boxes ---------- */
.alert-box {
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin: 1rem 0;
    font-size: 0.92rem;
    line-height: 1.5;
}
.alert-emergency {
    background: rgba(248,81,73,.1);
    border-left: 4px solid var(--danger);
    color: var(--danger);
}
.alert-warn {
    background: rgba(210,153,34,.08);
    border-left: 4px solid var(--warning);
    color: var(--warning);
}
.alert-info {
    background: var(--accent-dim);
    border-left: 4px solid var(--accent);
    color: var(--accent);
}
.alert-success {
    background: rgba(63,185,80,.08);
    border: 1px solid rgba(63,185,80,.25);
    border-radius: 10px;
    padding: 1.25rem;
    margin: 1rem 0;
    color: var(--text-primary);
    line-height: 1.65;
}

/* ---------- symptom pill ---------- */
.symptom-pill {
    display: inline-block;
    background: var(--accent-dim);
    color: var(--accent);
    border: 1px solid rgba(88,166,255,.2);
    padding: 4px 14px;
    border-radius: 20px;
    margin: 3px;
    font-size: 0.85rem;
}

/* ---------- misc overrides ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 0; }
.stTabs [data-baseweb="tab"] {
    padding: 10px 24px;
    font-weight: 500;
}

/* hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
# Cached initialisation
# ═══════════════════════════════════════════════════════════════════════════

@st.cache_resource
def _init_system(provider: str):
    """Initialise RAG + LLM (cached across re-runs)."""
    kb_path = Path("data/disease_knowledge_base.json")
    if not kb_path.exists():
        prepare_knowledge_base.main()
    rag = DiseaseRAGSystem()
    llm = create_llm_interface(provider=provider)
    analyser = DiseaseLLMAnalyzer(rag, llm)
    return rag, analyser


def _detect_providers() -> list[tuple[str, str, bool]]:
    """Return list of (code, label, available) for each LLM backend."""
    providers: list[tuple[str, str, bool]] = []
    # Ollama
    try:
        import requests
        r = requests.get("http://localhost:11434/api/tags", timeout=2)
        providers.append(("ollama", "Ollama (Local)", r.status_code == 200))
    except Exception:
        providers.append(("ollama", "Ollama (Not Running)", False))
    # HuggingFace
    try:
        import transformers, torch  # noqa: F401
        providers.append(("huggingface", "HuggingFace (Local)", True))
    except ImportError:
        providers.append(("huggingface", "HuggingFace (N/A)", False))
    # OpenAI
    ok = bool(os.environ.get("OPENAI_API_KEY"))
    providers.append(("openai", "OpenAI GPT", ok))
    # Anthropic
    ok = bool(os.environ.get("ANTHROPIC_API_KEY"))
    providers.append(("anthropic", "Anthropic Claude", ok))
    return providers


# ═══════════════════════════════════════════════════════════════════════════
# Layout
# ═══════════════════════════════════════════════════════════════════════════

def main() -> None:
    # Header
    st.markdown(
        '<div class="medisense-header">'
        "<h1>MediSense</h1>"
        "<p>Symptom Analysis Powered by RAG + LLM</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    # Sidebar ---------------------------------------------------------------
    with st.sidebar:
        st.markdown("### Configuration")
        providers = _detect_providers()
        available = [p for p in providers if p[2]]

        if not available:
            st.error("No LLM provider found.")
            st.markdown(
                "Install [Ollama](https://ollama.ai) or run "
                "`pip install transformers torch`."
            )
            st.stop()

        provider = st.selectbox(
            "LLM Provider",
            options=[p[0] for p in available],
            format_func=lambda x: next(p[1] for p in available if p[0] == x),
        )

        st.divider()
        st.caption(
            "**Disclaimer** -- This tool is for informational purposes only. "
            "Always consult qualified healthcare professionals."
        )

    # Tabs ------------------------------------------------------------------
    tab_check, tab_demo, tab_browse, tab_about = st.tabs(
        ["Symptom Checker", "Demo Cases", "Browse Diseases", "About"]
    )
    with tab_check:
        _tab_checker(provider)
    with tab_demo:
        _tab_demos(provider)
    with tab_browse:
        _tab_browse(provider)
    with tab_about:
        _tab_about()


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Symptom Checker
# ═══════════════════════════════════════════════════════════════════════════

def _tab_checker(provider: str) -> None:
    try:
        rag, analyser = _init_system(provider)
    except Exception as exc:
        st.error(f"System initialisation failed: {exc}")
        return

    all_symptoms = list(rag.get_all_symptoms())

    mode = st.radio(
        "Input method", ["Select from list", "Type manually"], horizontal=True
    )
    symptoms: list[str] = []
    if mode == "Select from list":
        symptoms = st.multiselect(
            f"Choose symptoms ({len(all_symptoms)} available)",
            options=all_symptoms,
            help="Start typing to filter",
        )
    else:
        raw = st.text_area(
            "Enter symptoms (comma-separated)",
            placeholder="e.g. fever, cough, headache, fatigue",
        )
        if raw:
            symptoms = [s.strip().replace(" ", "_").lower() for s in raw.split(",") if s.strip()]

    if st.button("Analyse Symptoms", type="primary", use_container_width=True):
        if not symptoms:
            st.warning("Enter at least one symptom.")
        else:
            _run_analysis(symptoms, analyser, rag)


def _run_analysis(
    symptoms: list[str], analyser: DiseaseLLMAnalyzer, rag: DiseaseRAGSystem
) -> None:
    st.divider()

    # Symptom pills
    pills_html = " ".join(
        f'<span class="symptom-pill">{s.replace("_", " ")}</span>' for s in symptoms
    )
    st.markdown(f"**Reported symptoms:** {pills_html}", unsafe_allow_html=True)

    # Emergency check
    is_emerg, emerg_list = rag.check_emergency_symptoms(symptoms)
    if is_emerg:
        st.markdown(
            '<div class="alert-box alert-emergency">'
            f"<strong>Emergency symptoms detected:</strong> {', '.join(emerg_list)}<br>"
            "Seek immediate medical attention."
            "</div>",
            unsafe_allow_html=True,
        )

    # Retrieval
    with st.spinner("Searching knowledge base..."):
        docs = rag.retrieve_relevant_diseases(symptoms, top_k=5)

    st.markdown("#### Top Matching Conditions")
    for i, doc in enumerate(docs[:3], 1):
        conf = doc["confidence_percentage"]
        overlap = doc["symptom_overlap_count"]
        with st.expander(
            f"{i}. {doc['disease'].title()} -- {conf}% confidence", expanded=(i == 1)
        ):
            c1, c2 = st.columns([2, 1])
            with c1:
                st.write(doc["description"])
                if doc["symptom_overlap"]:
                    st.markdown("**Matching symptoms:**")
                    for s in doc["symptom_overlap"]:
                        st.markdown(f"- {s.replace('_', ' ')}")
            with c2:
                st.metric("Confidence", f"{conf}%")
                st.metric("Overlap", f"{overlap}/{len(symptoms)}")
                st.caption(doc["urgency"])
                if doc["precautions"]:
                    st.markdown("**Precautions:**")
                    for p in doc["precautions"][:3]:
                        st.caption(f"- {p}")

    # LLM generation
    with st.spinner("Generating analysis..."):
        try:
            result = analyser.analyze_symptoms(symptoms, top_k=5)
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")
            return

    st.divider()
    st.markdown("#### Medical Analysis")
    st.markdown(
        f'<div class="alert-success">{result["llm_analysis"].replace(chr(10), "<br>")}</div>',
        unsafe_allow_html=True,
    )

    with st.expander("References"):
        for ref in result["references"]:
            st.markdown(
                f"**[{ref['ref_number']}] {ref['disease']}** -- "
                f"{ref['confidence']}% confidence"
            )
            st.caption(ref["description"][:200])
            if ref["matching_symptoms"]:
                st.caption(f"Matching: {', '.join(ref['matching_symptoms'][:5])}")
            st.divider()

    st.markdown(
        '<div class="alert-box alert-warn">'
        "<strong>Disclaimer:</strong> This analysis is for informational purposes only. "
        "It does not replace professional medical advice, diagnosis, or treatment."
        "</div>",
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Demo Cases
# ═══════════════════════════════════════════════════════════════════════════

_DEMO_CASES = [
    {
        "name": "Fungal Infection",
        "symptoms": ["itching", "skin_rash", "nodal_skin_eruptions", "dischromic_patches"],
        "desc": "Common dermatological symptoms",
    },
    {
        "name": "Common Cold",
        "symptoms": ["continuous_sneezing", "chills", "fatigue", "cough", "headache"],
        "desc": "Typical upper-respiratory symptoms",
    },
    {
        "name": "Diabetes Indicators",
        "symptoms": ["fatigue", "weight_loss", "excessive_hunger", "increased_appetite", "polyuria"],
        "desc": "Metabolic warning signs",
    },
]


def _tab_demos(provider: str) -> None:
    st.markdown("#### Pre-configured Cases")
    cols = st.columns(len(_DEMO_CASES))
    for idx, case in enumerate(_DEMO_CASES):
        with cols[idx]:
            st.markdown(
                f'<div class="result-card">'
                f'<h4>{case["name"]}</h4>'
                f'<p style="color:var(--text-secondary);font-size:.88rem">{case["desc"]}</p>'
                + "".join(f'<span class="symptom-pill">{s.replace("_"," ")}</span>' for s in case["symptoms"])
                + "</div>",
                unsafe_allow_html=True,
            )
            if st.button("Run", key=f"demo_{idx}", use_container_width=True):
                st.session_state["_demo_case"] = case
                st.session_state["_run_demo"] = True

    if st.session_state.get("_run_demo"):
        case = st.session_state["_demo_case"]
        st.divider()
        st.markdown(f"#### Analysing: {case['name']}")
        try:
            rag, analyser = _init_system(provider)
            _run_analysis(case["symptoms"], analyser, rag)
        except Exception as exc:
            st.error(str(exc))
        st.session_state["_run_demo"] = False


# ═══════════════════════════════════════════════════════════════════════════
# Tab: Browse
# ═══════════════════════════════════════════════════════════════════════════

def _tab_browse(provider: str) -> None:
    try:
        rag, _ = _init_system(provider)
    except Exception as exc:
        st.error(str(exc))
        return

    search = st.text_input("Search diseases", placeholder="Type to filter...")
    diseases = rag.knowledge_base
    if search:
        diseases = [d for d in diseases if search.lower() in d["disease"].lower()]

    st.caption(f"Showing {len(diseases)} of {len(rag.knowledge_base)} diseases")

    for d in diseases:
        with st.expander(d["disease"].title()):
            c1, c2 = st.columns([2, 1])
            with c1:
                st.write(d["description"])
                st.markdown("**Symptoms:**")
                for s in d["symptoms"][:10]:
                    st.caption(f"- {s.replace('_', ' ')}")
            with c2:
                st.metric("Symptom count", d["num_symptoms"])
                st.metric("Avg severity", f"{d['avg_severity']}/7")
                st.caption(d["urgency"])
                if d["precautions"]:
                    st.markdown("**Precautions:**")
                    for p in d["precautions"]:
                        st.caption(f"- {p}")


# ═══════════════════════════════════════════════════════════════════════════
# Tab: About
# ═══════════════════════════════════════════════════════════════════════════

def _tab_about() -> None:
    st.markdown("#### About MediSense")
    st.markdown(
        "MediSense combines **Retrieval-Augmented Generation** with "
        "**Large Language Models** to analyse patient-reported symptoms against "
        "a curated medical knowledge base of **41 diseases** and **133 symptoms**."
    )

    st.divider()

    # Metrics row
    st.markdown(
        '<div class="metric-row">'
        '<div class="metric-card"><div class="value">41</div><div class="label">Diseases</div></div>'
        '<div class="metric-card"><div class="value">133</div><div class="label">Symptoms</div></div>'
        '<div class="metric-card"><div class="value">4,920</div><div class="label">Mappings</div></div>'
        '<div class="metric-card"><div class="value">4</div><div class="label">LLM Providers</div></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            "**Architecture**\n\n"
            "1. User reports symptoms\n"
            "2. Emergency symptom screening\n"
            "3. Sentence-transformer encoding\n"
            "4. FAISS cosine-similarity search\n"
            "5. Top-K disease retrieval\n"
            "6. LLM contextual analysis\n"
            "7. Structured output with citations\n"
        )
    with c2:
        st.markdown(
            "**Tech Stack**\n\n"
            "| Component | Library |\n"
            "|---|---|\n"
            "| Embeddings | sentence-transformers |\n"
            "| Vector DB | FAISS (Meta) |\n"
            "| LLM | Ollama / HF / OpenAI / Anthropic |\n"
            "| Web UI | Streamlit |\n"
            "| Data | pandas, NumPy |\n"
        )

    st.divider()
    st.markdown(
        "**Privacy** -- When using local providers (Ollama / HuggingFace), "
        "all processing happens on your machine. No data is sent externally."
    )
    st.divider()
    st.markdown(
        '<div class="alert-box alert-warn">'
        "<strong>Medical Disclaimer:</strong> This system is for educational and "
        "informational purposes only. It is not a substitute for professional "
        "medical advice, diagnosis, or treatment. Always consult qualified "
        "healthcare providers for medical concerns."
        "</div>",
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════════════
# Run
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    main()
