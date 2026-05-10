"""
Disease RAG (Retrieval-Augmented Generation) System.

Encodes a structured medical knowledge base into a FAISS vector index
and retrieves the most semantically relevant diseases for a given set
of patient-reported symptoms.
"""

import json
import logging
import pickle
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DEFAULT_KB_PATH = Path("data/disease_knowledge_base.json")
DEFAULT_INDEX_PATH = Path("data/faiss_index.bin")
DEFAULT_EMBEDDINGS_PATH = Path("data/disease_embeddings.pkl")
DEFAULT_ENCODER_MODEL = "paraphrase-MiniLM-L3-v2"
EMERGENCY_SEVERITY_THRESHOLD = 7


class DiseaseRAGSystem:
    """RAG system for disease-symptom retrieval using FAISS and sentence embeddings.

    Attributes:
        knowledge_base: List of disease document dicts loaded from JSON.
        disease_names: Ordered list of disease name strings.
        index: FAISS inner-product index over normalised disease embeddings.
    """

    def __init__(
        self,
        knowledge_base_path: str | Path = DEFAULT_KB_PATH,
        model_name: str = DEFAULT_ENCODER_MODEL,
    ) -> None:
        """Initialise the RAG system.

        Args:
            knowledge_base_path: Path to the disease knowledge-base JSON.
            model_name: HuggingFace sentence-transformer model identifier.
        """
        logger.info("Initialising RAG system  (encoder=%s)", model_name)

        self._encoder = SentenceTransformer(model_name)
        self._embedding_dim: int = self._encoder.get_sentence_embedding_dimension()

        self.knowledge_base: List[Dict[str, Any]] = self._load_knowledge_base(
            Path(knowledge_base_path)
        )
        self.disease_names: List[str] = [doc["disease"] for doc in self.knowledge_base]

        self.index: Optional[faiss.Index] = None
        self._index_path = DEFAULT_INDEX_PATH
        self._embeddings_path = DEFAULT_EMBEDDINGS_PATH

        if self._index_path.exists() and self._embeddings_path.exists():
            logger.info("Loading cached FAISS index")
            self._load_index()
        else:
            logger.info("Building FAISS index from scratch")
            self._build_index()

        logger.info(
            "RAG system ready  (%d diseases, %d vectors)",
            len(self.knowledge_base),
            self.index.ntotal,
        )

    def __repr__(self) -> str:
        return (
            f"DiseaseRAGSystem(diseases={len(self.knowledge_base)}, "
            f"dim={self._embedding_dim})"
        )

    # ------------------------------------------------------------------
    # Index management
    # ------------------------------------------------------------------

    @staticmethod
    def _load_knowledge_base(path: Path) -> List[Dict[str, Any]]:
        """Load the disease knowledge base from a JSON file."""
        with open(path, "r", encoding="utf-8") as fh:
            kb: List[Dict[str, Any]] = json.load(fh)
        logger.info("Loaded %d disease documents from %s", len(kb), path)
        return kb

    def _build_index(self) -> None:
        """Encode all disease documents and build a FAISS inner-product index."""
        texts = [doc["text_document"] for doc in self.knowledge_base]
        embeddings: np.ndarray = self._encoder.encode(
            texts, show_progress_bar=True, convert_to_numpy=True
        )
        faiss.normalize_L2(embeddings)

        self.index = faiss.IndexFlatIP(self._embedding_dim)
        self.index.add(embeddings)
        self._save_index(embeddings)
        logger.info("Built FAISS index with %d vectors", self.index.ntotal)

    def _save_index(self, embeddings: np.ndarray) -> None:
        """Persist the FAISS index and raw embeddings to disk."""
        self._index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(self._index_path))
        with open(self._embeddings_path, "wb") as fh:
            pickle.dump(embeddings, fh)
        logger.debug("Index saved to %s", self._index_path)

    def _load_index(self) -> None:
        """Load a previously saved FAISS index."""
        self.index = faiss.read_index(str(self._index_path))
        logger.debug("Loaded FAISS index with %d vectors", self.index.ntotal)

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def retrieve_relevant_diseases(
        self, symptoms: List[str], top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve the *top_k* most relevant diseases for the given symptoms.

        Args:
            symptoms: Patient-reported symptom strings (underscore or space separated).
            top_k: Number of results to return.

        Returns:
            List of disease dicts augmented with similarity scores and overlap info.
        """
        query_text = "Patient symptoms: " + ", ".join(symptoms)
        query_vec: np.ndarray = self._encoder.encode(
            [query_text], convert_to_numpy=True
        )
        faiss.normalize_L2(query_vec)

        similarities, indices = self.index.search(query_vec, top_k)

        reported: Set[str] = {s.lower().replace("_", " ") for s in symptoms}
        results: List[Dict[str, Any]] = []

        for idx, sim in zip(indices[0], similarities[0]):
            doc = self.knowledge_base[idx].copy()
            doc["similarity_score"] = float(sim)
            doc["confidence_percentage"] = round(float(sim) * 100, 1)

            overlap = reported.intersection(set(doc["symptoms"]))
            doc["symptom_overlap"] = sorted(overlap)
            doc["symptom_overlap_count"] = len(overlap)
            doc["symptom_overlap_percentage"] = (
                round(len(overlap) / len(reported) * 100, 1) if reported else 0.0
            )
            results.append(doc)

        return results

    # ------------------------------------------------------------------
    # Emergency detection
    # ------------------------------------------------------------------

    @lru_cache(maxsize=1)
    def get_emergency_symptoms(self) -> Dict[str, int]:
        """Return a mapping of symptom -> severity for all high-severity symptoms."""
        emergency: Dict[str, int] = {}
        for doc in self.knowledge_base:
            for detail in doc["symptom_details"]:
                if detail["severity"] >= EMERGENCY_SEVERITY_THRESHOLD:
                    emergency[detail["symptom"]] = detail["severity"]
        return emergency

    def check_emergency_symptoms(
        self, symptoms: List[str]
    ) -> Tuple[bool, List[str]]:
        """Check whether any reported symptoms are flagged as emergency-level.

        Returns:
            Tuple of (is_emergency, list_of_matching_emergency_symptoms).
        """
        emergency_map = self.get_emergency_symptoms()
        reported = {s.lower().replace("_", " ") for s in symptoms}
        found = sorted(reported.intersection(emergency_map.keys()))
        return bool(found), found

    # ------------------------------------------------------------------
    # Context formatting
    # ------------------------------------------------------------------

    def format_retrieval_context(self, retrieved_docs: List[Dict[str, Any]]) -> str:
        """Build a text context block from retrieved documents for LLM consumption."""
        parts: List[str] = []
        for i, doc in enumerate(retrieved_docs, 1):
            matching = (
                ", ".join(doc["symptom_overlap"]) if doc["symptom_overlap"] else "None"
            )
            precautions = "\n".join(f"  - {p}" for p in doc["precautions"])
            block = (
                f"Disease #{i}: {doc['disease'].title()}\n"
                f"Confidence: {doc['confidence_percentage']}%\n"
                f"Symptom match: {doc['symptom_overlap_count']} "
                f"({doc['symptom_overlap_percentage']}%)\n\n"
                f"Description:\n{doc['description']}\n\n"
                f"Typical symptoms:\n{', '.join(doc['symptoms'][:10])}\n\n"
                f"Severity: {doc['urgency']}\n\n"
                f"Precautions:\n{precautions}\n\n"
                f"Matching symptoms: {matching}\n"
                f"---"
            )
            parts.append(block)
        return "\n\n".join(parts)

    # ------------------------------------------------------------------
    # Lookup helpers
    # ------------------------------------------------------------------

    def get_disease_by_name(self, disease_name: str) -> Optional[Dict[str, Any]]:
        """Look up a single disease document by name (case-insensitive)."""
        target = disease_name.lower()
        for doc in self.knowledge_base:
            if doc["disease"] == target:
                return doc
        return None

    @lru_cache(maxsize=1)
    def get_all_symptoms(self) -> Tuple[str, ...]:
        """Return a sorted tuple of every unique symptom in the knowledge base."""
        symptoms: Set[str] = set()
        for doc in self.knowledge_base:
            symptoms.update(doc["symptoms"])
        return tuple(sorted(symptoms))
