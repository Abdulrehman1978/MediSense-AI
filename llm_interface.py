"""
LLM provider interfaces for medical symptom analysis.

Provides a unified abstract interface (`LLMInterface`) and concrete
implementations for Ollama, HuggingFace Transformers, OpenAI, and Anthropic.
A factory function (`create_llm_interface`) handles provider selection.
"""

import logging
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# System prompt shared across all providers
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "Analyse the patient symptoms and provide accurate, evidence-based "
    "medical information using the retrieved reference data. "
    "Structure your response clearly and include appropriate caveats."
)


# ═══════════════════════════════════════════════════════════════════════════
# Abstract base
# ═══════════════════════════════════════════════════════════════════════════

class LLMInterface(ABC):
    """Abstract base class that every LLM provider must implement."""

    @abstractmethod
    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate a text response for the given prompt."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"


# ═══════════════════════════════════════════════════════════════════════════
# OpenAI
# ═══════════════════════════════════════════════════════════════════════════

class OpenAIInterface(LLMInterface):
    """OpenAI GPT provider (requires ``OPENAI_API_KEY``)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
    ) -> None:
        try:
            from openai import OpenAI  # noqa: WPS433
        except ImportError:
            raise ImportError("Install the OpenAI SDK:  pip install openai")

        self._api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        if not self._api_key:
            raise ValueError("Set OPENAI_API_KEY or pass api_key=")

        self._client = OpenAI(api_key=self._api_key)
        self.model = model
        logger.info("OpenAI interface ready  (model=%s)", model)

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        try:
            resp = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            return resp.choices[0].message.content
        except Exception as exc:
            logger.exception("OpenAI generation failed")
            return f"Error: {exc}"

    def __repr__(self) -> str:
        return f"OpenAIInterface(model={self.model!r})"


# ═══════════════════════════════════════════════════════════════════════════
# Anthropic
# ═══════════════════════════════════════════════════════════════════════════

class AnthropicInterface(LLMInterface):
    """Anthropic Claude provider (requires ``ANTHROPIC_API_KEY``)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-3-5-sonnet-20241022",
    ) -> None:
        try:
            import anthropic  # noqa: WPS433
        except ImportError:
            raise ImportError("Install Anthropic SDK:  pip install anthropic")

        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        if not self._api_key:
            raise ValueError("Set ANTHROPIC_API_KEY or pass api_key=")

        self._client = anthropic.Anthropic(api_key=self._api_key)
        self.model = model
        logger.info("Anthropic interface ready  (model=%s)", model)

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        try:
            msg = self._client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
            return msg.content[0].text
        except Exception as exc:
            logger.exception("Anthropic generation failed")
            return f"Error: {exc}"

    def __repr__(self) -> str:
        return f"AnthropicInterface(model={self.model!r})"


# ═══════════════════════════════════════════════════════════════════════════
# Ollama  (local, no API key)
# ═══════════════════════════════════════════════════════════════════════════

class OllamaInterface(LLMInterface):
    """Ollama local-model provider.  Requires a running ``ollama serve``."""

    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str = "http://localhost:11434",
    ) -> None:
        try:
            import requests  # noqa: WPS433
            self._requests = requests
        except ImportError:
            raise ImportError("Install requests:  pip install requests")

        self.model = model
        self._base_url = base_url.rstrip("/")
        self._api_url = f"{self._base_url}/api/generate"

        # Verify server is reachable
        try:
            resp = self._requests.get(f"{self._base_url}/api/tags", timeout=5)
            if resp.status_code == 200:
                logger.info("Ollama connected  (model=%s)", model)
            else:
                logger.warning("Ollama returned HTTP %d", resp.status_code)
        except Exception:
            logger.warning(
                "Cannot reach Ollama at %s -- make sure 'ollama serve' is running",
                base_url,
            )

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        try:
            payload = {
                "model": self.model,
                "prompt": f"{SYSTEM_PROMPT}\n\n{prompt}",
                "stream": False,
                "options": {"num_predict": max_tokens, "temperature": 0.7},
            }
            resp = self._requests.post(self._api_url, json=payload, timeout=120)
            if resp.status_code == 200:
                return resp.json()["response"]
            return f"Error: Ollama returned HTTP {resp.status_code}"
        except Exception as exc:
            logger.exception("Ollama generation failed")
            return f"Error: {exc}"

    def __repr__(self) -> str:
        return f"OllamaInterface(model={self.model!r})"


# ═══════════════════════════════════════════════════════════════════════════
# HuggingFace Transformers  (local, no API key)
# ═══════════════════════════════════════════════════════════════════════════

class HuggingFaceInterface(LLMInterface):
    """Local HuggingFace Transformers provider.

    Supports both Seq2Seq (e.g. FLAN-T5) and CausalLM architectures.
    The model is downloaded on first use (~300 MB -- 3 GB depending on size).
    """

    def __init__(self, model: str = "google/flan-t5-small") -> None:
        try:
            from transformers import (  # noqa: WPS433
                AutoModelForCausalLM,
                AutoModelForSeq2SeqLM,
                AutoTokenizer,
            )
            import torch  # noqa: WPS433
        except ImportError:
            raise ImportError(
                "Install transformers + torch:  pip install transformers torch"
            )

        self.model_name = model
        logger.info("Loading HuggingFace model: %s", model)

        try:
            self._tokenizer = AutoTokenizer.from_pretrained(model)
            self._model = AutoModelForSeq2SeqLM.from_pretrained(model)
            self._model_type = "seq2seq"
        except (OSError, ValueError):
            self._tokenizer = AutoTokenizer.from_pretrained(model)
            self._model = AutoModelForCausalLM.from_pretrained(model)
            self._model_type = "causal"

        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model.to(self._device)
        logger.info(
            "HuggingFace model ready  (type=%s, device=%s)",
            self._model_type,
            self._device,
        )

    def generate_response(self, prompt: str, max_tokens: int = 1000) -> str:
        try:
            full_prompt = f"{SYSTEM_PROMPT}\n\n{prompt}"
            inputs = self._tokenizer(
                full_prompt,
                return_tensors="pt",
                truncation=True,
                max_length=512,
            ).to(self._device)

            outputs = self._model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
            )
            text = self._tokenizer.decode(outputs[0], skip_special_tokens=True)

            # For causal models strip the echoed prompt
            if self._model_type == "causal" and text.startswith(full_prompt):
                text = text[len(full_prompt):].strip()
            return text
        except Exception as exc:
            logger.exception("HuggingFace generation failed")
            return f"Error: {exc}"

    def __repr__(self) -> str:
        return f"HuggingFaceInterface(model={self.model_name!r})"


# ═══════════════════════════════════════════════════════════════════════════
# Analyser  (RAG + LLM orchestrator)
# ═══════════════════════════════════════════════════════════════════════════

class DiseaseLLMAnalyzer:
    """Orchestrates the RAG retrieval and LLM analysis pipeline.

    Attributes:
        rag: The ``DiseaseRAGSystem`` instance used for retrieval.
        llm: The ``LLMInterface`` provider used for generation.
    """

    def __init__(self, rag_system: Any, llm_interface: LLMInterface) -> None:
        self.rag = rag_system
        self.llm = llm_interface
        logger.info("Analyser initialised  (llm=%r)", llm_interface)

    def analyze_symptoms(self, symptoms: List[str], top_k: int = 5) -> Dict[str, Any]:
        """Run the full retrieval + generation pipeline.

        Args:
            symptoms: Patient-reported symptom strings.
            top_k: Number of candidate diseases to retrieve.

        Returns:
            Dict with keys: symptoms, is_emergency, emergency_symptoms,
            retrieved_diseases, llm_analysis, references.
        """
        logger.info("Analysing symptoms: %s", ", ".join(symptoms))

        is_emergency, emergency_symptoms = self.rag.check_emergency_symptoms(symptoms)
        retrieved_docs = self.rag.retrieve_relevant_diseases(symptoms, top_k=top_k)
        context = self.rag.format_retrieval_context(retrieved_docs)
        prompt = self._build_prompt(symptoms, context, is_emergency, emergency_symptoms)

        logger.info("Generating LLM response")
        llm_response = self.llm.generate_response(prompt, max_tokens=1500)

        return {
            "symptoms": symptoms,
            "is_emergency": is_emergency,
            "emergency_symptoms": emergency_symptoms,
            "retrieved_diseases": [
                {
                    "disease": d["disease"],
                    "confidence": d["confidence_percentage"],
                    "symptom_match": d["symptom_overlap_count"],
                    "urgency": d["urgency"],
                }
                for d in retrieved_docs
            ],
            "llm_analysis": llm_response,
            "references": self._build_references(retrieved_docs),
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _build_prompt(
        symptoms: List[str],
        context: str,
        is_emergency: bool,
        emergency_symptoms: List[str],
    ) -> str:
        emergency_block = ""
        if is_emergency:
            emergency_block = (
                f"\nCRITICAL: Emergency symptoms reported: "
                f"{', '.join(emergency_symptoms)}. "
                f"Begin with an urgent warning.\n"
            )

        return (
            f"Based on the retrieved medical data below, provide a structured analysis.\n\n"
            f"PATIENT SYMPTOMS:\n{', '.join(symptoms)}\n"
            f"{emergency_block}\n"
            f"RETRIEVED MEDICAL DATA:\n{context}\n\n"
            f"Respond with the following sections:\n\n"
            f"1. URGENCY ASSESSMENT\n"
            f"   - Urgency level and whether immediate attention is needed\n\n"
            f"2. MOST LIKELY CONDITIONS (Top 3)\n"
            f"   - Disease name, confidence, and reasoning\n\n"
            f"3. SYMPTOM ANALYSIS\n"
            f"   - Most concerning symptoms and notable patterns\n\n"
            f"4. RECOMMENDATIONS\n"
            f"   - Immediate actions, when to seek help, precautions\n\n"
            f"5. DISCLAIMER\n"
            f"   - This is not a substitute for professional medical advice\n\n"
            f"Be concise and reference the retrieved data."
        )

    @staticmethod
    def _build_references(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {
                "ref_number": i,
                "disease": d["disease"].title(),
                "description": d["description"],
                "confidence": d["confidence_percentage"],
                "matching_symptoms": d["symptom_overlap"],
                "all_symptoms": d["symptoms"][:10],
                "precautions": d["precautions"],
            }
            for i, d in enumerate(docs, 1)
        ]


# ═══════════════════════════════════════════════════════════════════════════
# Factory
# ═══════════════════════════════════════════════════════════════════════════

_PROVIDERS = {
    "ollama": OllamaInterface,
    "huggingface": HuggingFaceInterface,
    "hf": HuggingFaceInterface,
    "openai": OpenAIInterface,
    "anthropic": AnthropicInterface,
}


def create_llm_interface(provider: str = "ollama", **kwargs: Any) -> LLMInterface:
    """Factory: instantiate an LLM provider by name.

    Args:
        provider: One of 'ollama', 'huggingface'/'hf', 'openai', 'anthropic'.
        **kwargs: Forwarded to the provider constructor.

    Returns:
        A concrete ``LLMInterface`` instance.

    Raises:
        ValueError: If the provider name is not recognised.
    """
    cls = _PROVIDERS.get(provider.lower())
    if cls is None:
        raise ValueError(
            f"Unknown provider '{provider}'. "
            f"Choose from: {', '.join(sorted(_PROVIDERS))}"
        )
    return cls(**kwargs)
