"""
MediSense CLI -- command-line interface for symptom analysis.

Usage examples::

    python main.py --demo
    python main.py --interactive
    python main.py --symptoms "fever,cough,headache"
    python main.py --symptoms "itching,skin_rash" --provider ollama
"""

import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Optional

from disease_rag_system import DiseaseRAGSystem
from llm_interface import DiseaseLLMAnalyzer, create_llm_interface

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════

def _ensure_knowledge_base() -> None:
    """Build the knowledge base on first run if it does not exist yet."""
    kb_path = Path("data/disease_knowledge_base.json")
    if kb_path.exists():
        return
    logger.info("Knowledge base not found -- creating it now")
    import prepare_knowledge_base
    prepare_knowledge_base.main()
    logger.info("Knowledge base created")


def _detect_provider() -> Optional[str]:
    """Auto-detect the best available LLM provider.

    Priority: Ollama > HuggingFace > OpenAI > Anthropic.
    Returns ``None`` if nothing is available.
    """
    logger.info("Detecting available LLM providers")

    # Ollama
    try:
        import requests
        resp = requests.get("http://localhost:11434/api/tags", timeout=3)
        if resp.status_code == 200:
            logger.info("  Ollama detected")
            return "ollama"
    except Exception:
        logger.debug("  Ollama not reachable")

    # HuggingFace
    try:
        import transformers, torch  # noqa: F401, WPS433
        logger.info("  HuggingFace/Transformers detected")
        return "huggingface"
    except ImportError:
        logger.debug("  transformers/torch not installed")

    # API keys
    if os.environ.get("OPENAI_API_KEY"):
        logger.info("  OpenAI API key found")
        return "openai"
    if os.environ.get("ANTHROPIC_API_KEY"):
        logger.info("  Anthropic API key found")
        return "anthropic"

    return None


def _init_system(provider: str):
    """Create the RAG system, LLM interface, and analyser."""
    rag = DiseaseRAGSystem()
    llm = create_llm_interface(provider=provider)
    analyser = DiseaseLLMAnalyzer(rag, llm)
    return rag, analyser


def _display(result: dict) -> None:
    """Pretty-print an analysis result to stdout."""
    sep = "=" * 72
    print(f"\n{sep}")
    print("  SYMPTOM ANALYSIS REPORT")
    print(sep)

    if result["is_emergency"]:
        print(f"\n  *** EMERGENCY: {', '.join(result['emergency_symptoms'])} ***")
        print("  Seek immediate medical attention.")
        print(sep)

    print("\n  Reported symptoms:")
    for s in result["symptoms"]:
        print(f"    - {s}")

    print("\n  Matching diseases:")
    for i, d in enumerate(result["retrieved_diseases"], 1):
        print(f"\n    {i}. {d['disease'].title()}")
        print(f"       Confidence: {d['confidence']}%")
        print(f"       Symptom match: {d['symptom_match']}")
        print(f"       {d['urgency']}")

    print(f"\n{sep}")
    print("  ANALYSIS")
    print(sep)
    print(result["llm_analysis"])

    print(f"\n{sep}")
    print("  REFERENCES")
    print(sep)
    for ref in result["references"]:
        print(f"\n  [{ref['ref_number']}] {ref['disease']}")
        print(f"      Confidence: {ref['confidence']}%")
        print(f"      {ref['description'][:120]}...")

    print(f"\n{sep}")
    print("  DISCLAIMER: For informational purposes only.")
    print("  Always consult qualified healthcare professionals.")
    print(f"{sep}\n")


# ═══════════════════════════════════════════════════════════════════════════
# Run modes
# ═══════════════════════════════════════════════════════════════════════════

DEMO_CASES = [
    {"name": "Fungal Infection", "symptoms": ["itching", "skin_rash", "nodal_skin_eruptions", "dischromic_patches"]},
    {"name": "Common Cold", "symptoms": ["continuous_sneezing", "chills", "fatigue", "cough", "headache"]},
    {"name": "Diabetes Indicators", "symptoms": ["fatigue", "weight_loss", "excessive_hunger", "increased_appetite", "polyuria"]},
]


def _run_demo(provider: str) -> None:
    _, analyser = _init_system(provider)
    for i, case in enumerate(DEMO_CASES, 1):
        print(f"\n{'=' * 72}\n  DEMO {i}: {case['name']}\n{'=' * 72}")
        result = analyser.analyze_symptoms(case["symptoms"], top_k=3)
        _display(result)
        if i < len(DEMO_CASES):
            input("  Press Enter for the next case...")


def _run_interactive(provider: str) -> None:
    rag, analyser = _init_system(provider)
    symptoms_list = rag.get_all_symptoms()
    print(f"\nSystem ready. {len(symptoms_list)} symptoms available.")
    print(f"Examples: {', '.join(symptoms_list[:8])}, ...\n")

    while True:
        raw = input("Symptoms (comma-separated, or 'q' to quit): ").strip()
        if raw.lower() in ("q", "quit", "exit"):
            print("Goodbye.")
            break
        parsed = [s.strip().replace(" ", "_") for s in raw.split(",") if s.strip()]
        if not parsed:
            print("Enter at least one symptom.")
            continue
        try:
            result = analyser.analyze_symptoms(parsed, top_k=5)
            _display(result)
        except Exception as exc:
            logger.exception("Analysis failed")
            print(f"Error: {exc}")


def _run_single(symptoms_str: str, provider: str) -> None:
    parsed = [s.strip().replace(" ", "_") for s in symptoms_str.split(",") if s.strip()]
    if not parsed:
        print("No valid symptoms provided.")
        return
    _, analyser = _init_system(provider)
    result = analyser.analyze_symptoms(parsed, top_k=5)
    _display(result)


# ═══════════════════════════════════════════════════════════════════════════
# Entry point
# ═══════════════════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(
        description="MediSense -- RAG + LLM symptom analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py --demo\n"
            "  python main.py --interactive\n"
            '  python main.py --symptoms "fever,cough,headache"\n'
            '  python main.py --symptoms "itching,skin_rash" --provider ollama\n'
        ),
    )
    parser.add_argument("--demo", action="store_true", help="Run demo cases")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--symptoms", type=str, help="Comma-separated symptoms")
    parser.add_argument(
        "--provider",
        choices=["ollama", "huggingface", "openai", "anthropic"],
        help="LLM provider (default: auto-detect)",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable debug logging"
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%H:%M:%S",
    )

    _ensure_knowledge_base()

    provider = args.provider or _detect_provider()
    if provider is None:
        print(
            "\nNo LLM provider found.\n\n"
            "Option 1 (recommended): Install Ollama from https://ollama.ai\n"
            "   then run:  ollama run llama3.2\n\n"
            "Option 2: pip install transformers torch\n\n"
            "Option 3: Set OPENAI_API_KEY or ANTHROPIC_API_KEY\n"
        )
        sys.exit(1)

    if args.demo:
        _run_demo(provider)
    elif args.interactive:
        _run_interactive(provider)
    elif args.symptoms:
        _run_single(args.symptoms, provider)
    else:
        parser.print_help()
        print("\nNo mode selected. Running demo...\n")
        _run_demo(provider)


if __name__ == "__main__":
    main()
