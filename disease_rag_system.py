"""
Disease Symptom Checker - RAG + LLM System
Uses Retrieval-Augmented Generation with embeddings and LLM for intelligent disease diagnosis
"""

import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import pickle

from sentence_transformers import SentenceTransformer
import faiss


class DiseaseRAGSystem:
    """RAG system for disease symptom checking using embeddings and vector search"""

    def __init__(self, knowledge_base_path: str = 'data/disease_knowledge_base.json',
                 model_name: str = 'paraphrase-MiniLM-L3-v2'):
        """
        Initialize the RAG system

        Args:
            knowledge_base_path: Path to the disease knowledge base JSON file
            model_name: Name of the sentence-transformer model to use
        """
        print(f"Initializing Disease RAG System...")
        print(f"Loading embedding model: {model_name}")

        # Load sentence transformer model for embeddings
        self.encoder = SentenceTransformer(model_name)
        self.embedding_dim = self.encoder.get_sentence_embedding_dimension()

        # Load knowledge base
        self.knowledge_base = self._load_knowledge_base(knowledge_base_path)
        self.disease_names = [doc['disease'] for doc in self.knowledge_base]

        # Initialize FAISS index
        self.index = None
        self.index_path = Path('data/faiss_index.bin')
        self.embeddings_path = Path('data/disease_embeddings.pkl')

        # Build or load index
        if self.index_path.exists() and self.embeddings_path.exists():
            print("Loading existing FAISS index...")
            self._load_index()
        else:
            print("Building FAISS index from scratch...")
            self._build_index()

        print(f"✓ RAG System initialized with {len(self.knowledge_base)} diseases\n")

    def _load_knowledge_base(self, path: str) -> List[Dict]:
        """Load the disease knowledge base from JSON"""
        with open(path, 'r', encoding='utf-8') as f:
            kb = json.load(f)
        print(f"Loaded {len(kb)} disease documents")
        return kb

    def _build_index(self):
        """Build FAISS index from disease documents"""
        print("Encoding disease documents...")

        # Create embeddings for all disease documents
        texts = [doc['text_document'] for doc in self.knowledge_base]
        embeddings = self.encoder.encode(texts, show_progress_bar=True,
                                          convert_to_numpy=True)

        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)

        # Create FAISS index (using Inner Product for normalized vectors = cosine similarity)
        self.index = faiss.IndexFlatIP(self.embedding_dim)
        self.index.add(embeddings)

        # Save index and embeddings
        self._save_index(embeddings)

        print(f"✓ FAISS index built with {self.index.ntotal} vectors")

    def _save_index(self, embeddings: np.ndarray):
        """Save FAISS index and embeddings to disk"""
        self.index_path.parent.mkdir(exist_ok=True)

        # Save FAISS index
        faiss.write_index(self.index, str(self.index_path))

        # Save embeddings for reference
        with open(self.embeddings_path, 'wb') as f:
            pickle.dump(embeddings, f)

        print(f"Index saved to {self.index_path}")

    def _load_index(self):
        """Load FAISS index from disk"""
        self.index = faiss.read_index(str(self.index_path))
        print(f"Loaded FAISS index with {self.index.ntotal} vectors")

    def retrieve_relevant_diseases(self, symptoms: List[str],
                                     top_k: int = 5) -> List[Dict]:
        """
        Retrieve most relevant diseases based on symptoms

        Args:
            symptoms: List of symptom strings
            top_k: Number of top results to return

        Returns:
            List of disease documents with similarity scores
        """
        # Create query from symptoms
        symptom_text = "Patient symptoms: " + ", ".join(symptoms)

        # Encode query
        query_embedding = self.encoder.encode([symptom_text], convert_to_numpy=True)
        faiss.normalize_L2(query_embedding)

        # Search in FAISS index
        similarities, indices = self.index.search(query_embedding, top_k)

        # Prepare results with metadata
        results = []
        for idx, similarity in zip(indices[0], similarities[0]):
            disease_doc = self.knowledge_base[idx].copy()
            disease_doc['similarity_score'] = float(similarity)
            disease_doc['confidence_percentage'] = round(float(similarity) * 100, 1)

            # Calculate symptom overlap
            reported_symptoms = set(s.lower().replace('_', ' ') for s in symptoms)
            disease_symptoms = set(disease_doc['symptoms'])
            overlap = reported_symptoms.intersection(disease_symptoms)
            disease_doc['symptom_overlap'] = list(overlap)
            disease_doc['symptom_overlap_count'] = len(overlap)
            disease_doc['symptom_overlap_percentage'] = round(
                len(overlap) / len(reported_symptoms) * 100, 1
            ) if reported_symptoms else 0

            results.append(disease_doc)

        return results

    def get_emergency_symptoms(self) -> Dict[str, int]:
        """Return a mapping of emergency symptoms with severity >= 7"""
        emergency = {}
        for doc in self.knowledge_base:
            for symptom_detail in doc['symptom_details']:
                if symptom_detail['severity'] >= 7:
                    emergency[symptom_detail['symptom']] = symptom_detail['severity']
        return emergency

    def check_emergency_symptoms(self, symptoms: List[str]) -> Tuple[bool, List[str]]:
        """
        Check if any reported symptoms are emergency symptoms

        Returns:
            (is_emergency, list_of_emergency_symptoms)
        """
        emergency_symptoms = self.get_emergency_symptoms()
        reported_symptoms = set(s.lower().replace('_', ' ') for s in symptoms)

        found_emergency = []
        for symptom in reported_symptoms:
            if symptom in emergency_symptoms:
                found_emergency.append(symptom)

        return len(found_emergency) > 0, found_emergency

    def format_retrieval_context(self, retrieved_docs: List[Dict]) -> str:
        """Format retrieved documents into a context string for LLM"""
        context_parts = []

        for i, doc in enumerate(retrieved_docs, 1):
            context = f"""
Disease #{i}: {doc['disease'].title()}
Confidence: {doc['confidence_percentage']}%
Symptom Match: {doc['symptom_overlap_count']} symptoms overlap ({doc['symptom_overlap_percentage']}%)

Description:
{doc['description']}

Typical Symptoms:
{', '.join(doc['symptoms'][:10])}

Severity: {doc['urgency']}

Recommended Precautions:
{chr(10).join([f"• {p}" for p in doc['precautions']])}

Matching Symptoms: {', '.join(doc['symptom_overlap']) if doc['symptom_overlap'] else 'None'}
---
"""
            context_parts.append(context.strip())

        return "\n\n".join(context_parts)

    def get_disease_by_name(self, disease_name: str) -> Dict:
        """Retrieve full information for a specific disease"""
        disease_name_lower = disease_name.lower()
        for doc in self.knowledge_base:
            if doc['disease'] == disease_name_lower:
                return doc
        return None

    def get_all_symptoms(self) -> List[str]:
        """Get a list of all unique symptoms in the knowledge base"""
        all_symptoms = set()
        for doc in self.knowledge_base:
            all_symptoms.update(doc['symptoms'])
        return sorted(list(all_symptoms))


def main():
    """Test the RAG system"""
    print("=== Disease RAG System Test ===\n")

    # Initialize RAG system
    rag = DiseaseRAGSystem()

    # Test query
    test_symptoms = [
        "itching",
        "skin_rash",
        "nodal_skin_eruptions",
        "dischromic_patches"
    ]

    print(f"Test Query: {', '.join(test_symptoms)}\n")

    # Check for emergency symptoms
    is_emergency, emergency_symptoms = rag.check_emergency_symptoms(test_symptoms)
    if is_emergency:
        print(f"⚠️  EMERGENCY SYMPTOMS DETECTED: {', '.join(emergency_symptoms)}")
        print("🚨 Seek immediate medical attention!\n")

    # Retrieve relevant diseases
    print("Retrieving relevant diseases...\n")
    results = rag.retrieve_relevant_diseases(test_symptoms, top_k=3)

    # Display results
    for i, result in enumerate(results, 1):
        print(f"\n{'='*60}")
        print(f"Result #{i}: {result['disease'].upper()}")
        print(f"{'='*60}")
        print(f"Confidence: {result['confidence_percentage']}%")
        print(f"Symptom Match: {result['symptom_overlap_count']}/{len(test_symptoms)} symptoms")
        print(f"\nDescription:\n{result['description']}")
        print(f"\nUrgency: {result['urgency']}")
        print(f"\nMatching Symptoms:")
        for symptom in result['symptom_overlap']:
            print(f"  ✓ {symptom}")
        print(f"\nPrecautions:")
        for prec in result['precautions']:
            print(f"  • {prec}")

    print("\n" + "="*60)
    print("✓ RAG System test complete!")


if __name__ == "__main__":
    main()
