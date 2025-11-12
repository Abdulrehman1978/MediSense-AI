"""
LLM Interface for Disease Diagnosis
Supports multiple LLM providers: OpenAI, Anthropic, Ollama (FREE), and Hugging Face (FREE)
"""

import os
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
import warnings
warnings.filterwarnings('ignore')


class LLMInterface(ABC):
    """Abstract base class for LLM interfaces"""

    @abstractmethod
    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate a response from the LLM"""
        pass


class OpenAIInterface(LLMInterface):
    """Interface for OpenAI GPT models"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize OpenAI interface

        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env variable)
            model: Model name (gpt-3.5-turbo, gpt-4, etc.)
        """
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "OpenAI package not installed. Install with: pip install openai"
            )

        self.api_key = api_key or os.environ.get('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError(
                "OpenAI API key not provided. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter"
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        print(f"✓ Initialized OpenAI interface with model: {model}")

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a medical AI assistant helping with disease diagnosis based on symptoms. Provide accurate, helpful information with appropriate disclaimers."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating response: {str(e)}"


class AnthropicInterface(LLMInterface):
    """Interface for Anthropic Claude models"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        """
        Initialize Anthropic interface

        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env variable)
            model: Model name
        """
        try:
            import anthropic
        except ImportError:
            raise ImportError(
                "Anthropic package not installed. Install with: pip install anthropic"
            )

        self.api_key = api_key or os.environ.get('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Anthropic API key not provided. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter"
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
        print(f"✓ Initialized Anthropic interface with model: {model}")

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using Anthropic API"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                system="You are a medical AI assistant helping with disease diagnosis based on symptoms. Provide accurate, helpful information with appropriate disclaimers."
            )
            return message.content[0].text
        except Exception as e:
            return f"Error generating response: {str(e)}"


class OllamaInterface(LLMInterface):
    """Interface for Ollama local models (FREE - no API key needed)"""

    def __init__(self, model: str = "llama3.2", base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama interface

        Args:
            model: Model name (llama3.2, mistral, phi, etc.)
            base_url: Ollama server URL (default: http://localhost:11434)

        Note: Requires Ollama to be installed and running locally
        Install from: https://ollama.ai
        """
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError(
                "Requests package not installed. Install with: pip install requests"
            )

        self.model = model
        self.base_url = base_url.rstrip('/')
        self.api_url = f"{self.base_url}/api/generate"

        # Check if Ollama is running
        try:
            response = self.requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                print(f"✓ Connected to Ollama server")
                print(f"✓ Using model: {model} (FREE - No API key needed!)")
            else:
                print(f"⚠️  Ollama server returned status {response.status_code}")
        except Exception as e:
            print(f"⚠️  Warning: Cannot connect to Ollama at {base_url}")
            print(f"   Make sure Ollama is installed and running.")
            print(f"   Download from: https://ollama.ai")
            print(f"   Then run: ollama run {model}")

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using Ollama"""
        try:
            system_prompt = "You are a medical AI assistant helping with disease diagnosis based on symptoms. Provide accurate, helpful information with appropriate disclaimers."

            full_prompt = f"{system_prompt}\n\n{prompt}"

            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.7
                }
            }

            response = self.requests.post(
                self.api_url,
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                return response.json()['response']
            else:
                return f"Error: Ollama returned status {response.status_code}"

        except Exception as e:
            return f"Error generating response with Ollama: {str(e)}\n\nMake sure Ollama is running: ollama serve"


class HuggingFaceInterface(LLMInterface):
    """Interface for Hugging Face models (FREE - runs locally)"""

    def __init__(self, model: str = "google/flan-t5-small"):
        """
        Initialize Hugging Face interface

        Args:
            model: Model name from Hugging Face Hub
                   Recommended free models:
                   - google/flan-t5-small (80M params, LIGHTWEIGHT - 300MB)
                   - google/flan-t5-base (250M params, fast - 1GB)
                   - google/flan-t5-large (780M params, better quality - 3GB)
                   - facebook/opt-1.3b (1.3B params, good balance)

        Note: First run will download the model (~300MB-3GB depending on size)
        """
        try:
            from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, AutoModelForCausalLM, pipeline
            import torch
        except ImportError:
            raise ImportError(
                "Transformers package not installed. Install with: pip install transformers torch"
            )

        self.model_name = model
        print(f"Loading Hugging Face model: {model}")
        print("(First run will download the model - please wait...)")

        try:
            # Try Seq2Seq models first (like FLAN-T5)
            self.tokenizer = AutoTokenizer.from_pretrained(model)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(model)
            self.model_type = "seq2seq"
            print(f"✓ Loaded Seq2Seq model: {model} (FREE - No API key needed!)")
        except:
            try:
                # Fall back to Causal LM models
                self.tokenizer = AutoTokenizer.from_pretrained(model)
                self.model = AutoModelForCausalLM.from_pretrained(model)
                self.model_type = "causal"
                print(f"✓ Loaded Causal LM model: {model} (FREE - No API key needed!)")
            except Exception as e:
                raise RuntimeError(f"Could not load model {model}: {e}")

        # Set device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        print(f"✓ Running on: {self.device.upper()}")

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate response using Hugging Face model"""
        try:
            system_prompt = "You are a medical AI assistant. Provide accurate diagnosis information.\n\n"
            full_prompt = system_prompt + prompt

            # Tokenize
            inputs = self.tokenizer(
                full_prompt,
                return_tensors="pt",
                truncation=True,
                max_length=512
            ).to(self.device)

            # Generate
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
                num_beams=2
            )

            # Decode
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            # For causal models, remove the prompt from response
            if self.model_type == "causal" and response.startswith(full_prompt):
                response = response[len(full_prompt):].strip()

            return response

        except Exception as e:
            return f"Error generating response: {str(e)}"


class DiseaseLLMAnalyzer:
    """Analyzes symptoms and generates disease suggestions using LLM with RAG"""

    def __init__(self, rag_system, llm_interface: LLMInterface):
        """
        Initialize the analyzer

        Args:
            rag_system: Instance of DiseaseRAGSystem
            llm_interface: Instance of an LLM interface
        """
        self.rag = rag_system
        self.llm = llm_interface
        print("✓ Disease LLM Analyzer initialized\n")

    def analyze_symptoms(self, symptoms: List[str], top_k: int = 5) -> Dict:
        """
        Analyze symptoms and generate comprehensive diagnosis

        Args:
            symptoms: List of symptom strings
            top_k: Number of top diseases to retrieve

        Returns:
            Dictionary containing diagnosis, references, and recommendations
        """
        print(f"Analyzing symptoms: {', '.join(symptoms)}\n")

        # Check for emergency symptoms
        is_emergency, emergency_symptoms = self.rag.check_emergency_symptoms(symptoms)

        # Retrieve relevant diseases
        retrieved_docs = self.rag.retrieve_relevant_diseases(symptoms, top_k=top_k)

        # Format context for LLM
        context = self.rag.format_retrieval_context(retrieved_docs)

        # Create prompt for LLM
        prompt = self._create_diagnosis_prompt(symptoms, context, is_emergency, emergency_symptoms)

        # Generate LLM response
        print("Generating LLM analysis...")
        llm_response = self.llm.generate_response(prompt, max_tokens=1500)

        # Compile results
        result = {
            'symptoms': symptoms,
            'is_emergency': is_emergency,
            'emergency_symptoms': emergency_symptoms,
            'retrieved_diseases': [
                {
                    'disease': doc['disease'],
                    'confidence': doc['confidence_percentage'],
                    'symptom_match': doc['symptom_overlap_count'],
                    'urgency': doc['urgency']
                }
                for doc in retrieved_docs
            ],
            'llm_analysis': llm_response,
            'references': self._format_references(retrieved_docs)
        }

        return result

    def _create_diagnosis_prompt(self, symptoms: List[str], context: str,
                                  is_emergency: bool, emergency_symptoms: List[str]) -> str:
        """Create a detailed prompt for the LLM"""

        emergency_warning = ""
        if is_emergency:
            emergency_warning = f"""
⚠️  CRITICAL: The patient has reported EMERGENCY symptoms: {', '.join(emergency_symptoms)}
This requires IMMEDIATE medical attention. Begin your response with an urgent warning.
"""

        prompt = f"""You are a medical AI assistant analyzing patient symptoms. Based on the retrieved medical information below, provide a comprehensive analysis.

PATIENT SYMPTOMS:
{', '.join(symptoms)}
{emergency_warning}

RETRIEVED MEDICAL INFORMATION:
{context}

Please provide a detailed analysis in the following format:

1. URGENCY ASSESSMENT
   - Rate the urgency level
   - Whether immediate medical attention is needed

2. MOST LIKELY CONDITIONS (Top 3)
   - List the most probable diseases with confidence levels
   - Explain WHY each condition matches the symptoms
   - Reference the medical information retrieved

3. SYMPTOM ANALYSIS
   - Which symptoms are most concerning
   - Any symptom patterns or combinations to note

4. RECOMMENDATIONS
   - Immediate actions to take
   - When to seek medical help
   - Precautions and self-care measures

5. IMPORTANT DISCLAIMERS
   - This is NOT a substitute for professional medical advice
   - Encourage consulting with healthcare providers

Be clear, concise, and reference specific information from the retrieved medical texts.
Use a compassionate but professional tone."""

        return prompt

    def _format_references(self, retrieved_docs: List[Dict]) -> List[Dict]:
        """Format retrieved documents as references"""
        references = []
        for i, doc in enumerate(retrieved_docs, 1):
            ref = {
                'ref_number': i,
                'disease': doc['disease'].title(),
                'description': doc['description'],
                'confidence': doc['confidence_percentage'],
                'matching_symptoms': doc['symptom_overlap'],
                'all_symptoms': doc['symptoms'][:10],  # Top 10 symptoms
                'precautions': doc['precautions']
            }
            references.append(ref)
        return references

    def display_analysis(self, result: Dict):
        """Display the analysis results in a formatted way"""
        print("\n" + "="*80)
        print("DISEASE SYMPTOM ANALYSIS REPORT")
        print("="*80)

        # Emergency warning
        if result['is_emergency']:
            print("\n🚨 EMERGENCY ALERT 🚨")
            print(f"Emergency symptoms detected: {', '.join(result['emergency_symptoms'])}")
            print("⚠️  SEEK IMMEDIATE MEDICAL ATTENTION!")
            print("="*80)

        # Patient symptoms
        print(f"\nReported Symptoms:")
        for symptom in result['symptoms']:
            print(f"  • {symptom}")

        # Retrieved diseases
        print(f"\n\nTop Matching Diseases (from knowledge base):")
        for i, disease in enumerate(result['retrieved_diseases'], 1):
            print(f"\n  {i}. {disease['disease'].title()}")
            print(f"     Confidence: {disease['confidence']}%")
            print(f"     Symptom Match: {disease['symptom_match']} symptoms")
            print(f"     {disease['urgency']}")

        # LLM Analysis
        print("\n" + "="*80)
        print("AI MEDICAL ANALYSIS")
        print("="*80)
        print(result['llm_analysis'])

        # References
        print("\n" + "="*80)
        print("MEDICAL REFERENCES")
        print("="*80)
        for ref in result['references']:
            print(f"\n[{ref['ref_number']}] {ref['disease']}")
            print(f"    Confidence: {ref['confidence']}%")
            print(f"    Description: {ref['description'][:150]}...")
            print(f"    Matching Symptoms: {', '.join(ref['matching_symptoms'][:5])}")

        print("\n" + "="*80)
        print("DISCLAIMER: This analysis is for informational purposes only.")
        print("Always consult with qualified healthcare professionals for medical advice.")
        print("="*80 + "\n")


def create_llm_interface(provider: str = "ollama", **kwargs) -> LLMInterface:
    """
    Factory function to create an LLM interface

    Args:
        provider: 'ollama' (FREE), 'huggingface' (FREE), 'openai', or 'anthropic'
        **kwargs: Additional arguments for the interface

    Returns:
        LLM interface instance

    FREE OPTIONS (No API key needed):
        - 'ollama': Fast local models (requires Ollama installed)
        - 'huggingface': Runs models directly from Hugging Face

    PAID OPTIONS (Require API keys):
        - 'openai': OpenAI GPT models
        - 'anthropic': Anthropic Claude models
    """
    provider = provider.lower()

    if provider == "ollama":
        return OllamaInterface(**kwargs)
    elif provider == "huggingface" or provider == "hf":
        return HuggingFaceInterface(**kwargs)
    elif provider == "openai":
        return OpenAIInterface(**kwargs)
    elif provider == "anthropic":
        return AnthropicInterface(**kwargs)
    else:
        raise ValueError(
            f"Unsupported provider: {provider}. "
            f"Use 'ollama', 'huggingface', 'openai', or 'anthropic'"
        )


if __name__ == "__main__":
    print("LLM Interface module - import this in your main application")
