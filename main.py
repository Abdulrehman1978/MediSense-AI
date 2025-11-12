"""
Disease Symptom Checker - Main Application
RAG + LLM System for intelligent disease diagnosis

Usage:
    python main.py --symptoms "fever,cough,headache" --provider openai
    python main.py --interactive
"""

import argparse
import os
import sys
from pathlib import Path

from disease_rag_system import DiseaseRAGSystem
from llm_interface import create_llm_interface, DiseaseLLMAnalyzer


def setup_knowledge_base():
    """Check if knowledge base exists, if not, create it"""
    kb_path = Path('data/disease_knowledge_base.json')

    if not kb_path.exists():
        print("Knowledge base not found. Creating it now...")
        print("This may take a moment...\n")

        try:
            import prepare_knowledge_base
            prepare_knowledge_base.main()
            print("\n✓ Knowledge base created successfully!\n")
        except Exception as e:
            print(f"Error creating knowledge base: {e}")
            print("\nPlease run: python prepare_knowledge_base.py")
            sys.exit(1)


def detect_best_provider():
    """Detect the best available LLM provider (prioritizes FREE options)"""

    # First, check for FREE local options
    print("Detecting available LLM providers...\n")

    # Option 1: Check if Ollama is running (BEST FREE OPTION)
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=3)
        if response.status_code == 200:
            print("✓ Ollama detected and running (FREE - Recommended!)")
            print("  Using local Ollama models - No API costs!")
            return "ollama"
    except:
        print("✗ Ollama not detected")
        print("  Install from: https://ollama.ai (Recommended for FREE local LLM)")

    # Option 2: Hugging Face (Always available, downloads models)
    try:
        import transformers
        import torch
        print("✓ Transformers library detected (FREE)")
        print("  Will use Hugging Face models - No API costs!")
        print("  (First run will download model ~1GB)")
        return "huggingface"
    except ImportError:
        print("✗ Transformers not installed")
        print("  Install with: pip install transformers torch")

    # Option 3 & 4: Check for paid API keys (fallback)
    has_openai = os.environ.get('OPENAI_API_KEY') is not None
    has_anthropic = os.environ.get('ANTHROPIC_API_KEY') is not None

    if has_openai:
        print("✓ OpenAI API key found (PAID)")
        return "openai"
    elif has_anthropic:
        print("✓ Anthropic API key found (PAID)")
        return "anthropic"

    # No options available
    print("\n" + "="*80)
    print("ERROR: No LLM provider available!")
    print("="*80)
    print("\nTo use this system, choose one of these FREE options:\n")
    print("OPTION 1 (RECOMMENDED): Install Ollama")
    print("  1. Download from: https://ollama.ai")
    print("  2. Install and run: ollama run llama3.2")
    print("  3. Keep it running in background")
    print()
    print("OPTION 2: Use Hugging Face models")
    print("  1. Install: pip install transformers torch")
    print("  2. Run: python main.py --provider huggingface")
    print()
    print("OPTION 3 (PAID): Use API services")
    print("  • Set OPENAI_API_KEY or ANTHROPIC_API_KEY environment variable")
    print("="*80 + "\n")

    return None


def run_demo():
    """Run predefined demo cases"""
    print("\n" + "="*80)
    print("RUNNING DEMO CASES")
    print("="*80 + "\n")

    demo_cases = [
        {
            'name': 'Fungal Infection',
            'symptoms': ['itching', 'skin_rash', 'nodal_skin_eruptions', 'dischromic_patches']
        },
        {
            'name': 'Common Cold',
            'symptoms': ['continuous_sneezing', 'chills', 'fatigue', 'cough', 'headache']
        },
        {
            'name': 'Diabetes Indicators',
            'symptoms': ['fatigue', 'weight_loss', 'excessive_hunger', 'increased_appetite', 'polyuria']
        }
    ]

    # Setup
    setup_knowledge_base()
    default_provider = detect_best_provider()

    if default_provider is None:
        print("Cannot run demo without an LLM provider. Please see instructions above.")
        return

    # Initialize system
    print("\nInitializing system...")
    rag = DiseaseRAGSystem()
    llm = create_llm_interface(provider=default_provider)
    analyzer = DiseaseLLMAnalyzer(rag, llm)

    # Run each demo case
    for i, case in enumerate(demo_cases, 1):
        print("\n" + "="*80)
        print(f"DEMO CASE {i}: {case['name']}")
        print("="*80)

        result = analyzer.analyze_symptoms(case['symptoms'], top_k=3)
        analyzer.display_analysis(result)

        if i < len(demo_cases):
            input("\nPress Enter to continue to next demo case...")


def run_interactive():
    """Run interactive mode"""
    print("\n" + "="*80)
    print("INTERACTIVE MODE - Disease Symptom Checker")
    print("="*80 + "\n")

    # Setup
    setup_knowledge_base()
    default_provider = detect_best_provider()

    if default_provider is None:
        print("Cannot run without an LLM provider. Please see instructions above.")
        return

    # Initialize system
    print("\nInitializing system...")
    rag = DiseaseRAGSystem()
    llm = create_llm_interface(provider=default_provider)
    analyzer = DiseaseLLMAnalyzer(rag, llm)

    print("\n✓ System ready!\n")
    print("Available symptoms:")
    all_symptoms = rag.get_all_symptoms()
    print(f"Total: {len(all_symptoms)} symptoms")
    print("Examples:", ", ".join(all_symptoms[:10]), "...\n")

    while True:
        print("\n" + "-"*80)
        print("Enter symptoms (comma-separated) or 'quit' to exit:")
        print("Example: itching, skin_rash, fever")
        print("-"*80)

        user_input = input("\nSymptoms: ").strip()

        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nThank you for using Disease Symptom Checker!")
            break

        if not user_input:
            print("Please enter at least one symptom.")
            continue

        # Parse symptoms
        symptoms = [s.strip().replace(' ', '_') for s in user_input.split(',')]
        symptoms = [s for s in symptoms if s]  # Remove empty strings

        if not symptoms:
            print("No valid symptoms entered.")
            continue

        # Analyze
        try:
            result = analyzer.analyze_symptoms(symptoms, top_k=5)
            analyzer.display_analysis(result)
        except Exception as e:
            print(f"\nError during analysis: {e}")
            print("Please try again with different symptoms.")


def run_single_query(symptoms_str: str, provider: str = None):
    """Run a single symptom query"""
    # Setup
    setup_knowledge_base()

    if provider is None:
        provider = detect_best_provider()
        if provider is None:
            print("Cannot run without an LLM provider. Please see instructions above.")
            return

    # Parse symptoms
    symptoms = [s.strip().replace(' ', '_') for s in symptoms_str.split(',')]
    symptoms = [s for s in symptoms if s]

    if not symptoms:
        print("No valid symptoms provided.")
        return

    # Initialize system
    print("\nInitializing system...")
    rag = DiseaseRAGSystem()
    llm = create_llm_interface(provider=provider)
    analyzer = DiseaseLLMAnalyzer(rag, llm)

    # Analyze
    result = analyzer.analyze_symptoms(symptoms, top_k=5)
    analyzer.display_analysis(result)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Disease Symptom Checker - RAG + LLM System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run demo cases
  python main.py --demo

  # Interactive mode
  python main.py --interactive

  # Single query
  python main.py --symptoms "fever,cough,headache"

  # Specify LLM provider (FREE options available!)
  python main.py --symptoms "itching,skin_rash" --provider ollama
  python main.py --symptoms "fever,cough" --provider huggingface

FREE Options (No API keys needed):
  ollama         - Local Ollama models (install from https://ollama.ai)
  huggingface    - Hugging Face models (downloads automatically)

PAID Options (Require API keys):
  openai         - OpenAI GPT (set OPENAI_API_KEY)
  anthropic      - Anthropic Claude (set ANTHROPIC_API_KEY)
        """
    )

    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run predefined demo cases'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run in interactive mode'
    )

    parser.add_argument(
        '--symptoms',
        type=str,
        help='Comma-separated list of symptoms (e.g., "fever,cough,headache")'
    )

    parser.add_argument(
        '--provider',
        type=str,
        choices=['ollama', 'huggingface', 'openai', 'anthropic'],
        help='LLM provider: ollama (FREE), huggingface (FREE), openai, anthropic (default: auto-detect)'
    )

    args = parser.parse_args()

    # Show header
    print("\n" + "="*80)
    print("DISEASE SYMPTOM CHECKER")
    print("RAG + LLM System for Intelligent Disease Diagnosis")
    print("="*80)

    # Run appropriate mode
    if args.demo:
        run_demo()
    elif args.interactive:
        run_interactive()
    elif args.symptoms:
        run_single_query(args.symptoms, args.provider)
    else:
        # Default: show help and run demo
        parser.print_help()
        print("\n\nNo arguments provided. Running demo mode...\n")
        run_demo()


if __name__ == "__main__":
    main()
