"""
Knowledge-base preparation pipeline.

Reads raw CSV datasets (symptoms, descriptions, precautions, severity),
cleans and merges them into a single structured JSON knowledge base
consumed by the RAG system.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Set

import pandas as pd

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
DATASET_DIR = Path("Datasets")
OUTPUT_PATH = Path("data/disease_knowledge_base.json")


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_datasets() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load all CSV datasets and return (descriptions, precautions, severity, symptoms)."""
    logger.info("Loading datasets from %s", DATASET_DIR)
    descriptions = pd.read_csv(DATASET_DIR / "symptom_Description.csv")
    precautions = pd.read_csv(DATASET_DIR / "symptom_precaution.csv")
    severity = pd.read_csv(DATASET_DIR / "Symptom-severity.csv")
    symptoms = pd.read_csv(DATASET_DIR / "dataset.csv")
    return descriptions, precautions, severity, symptoms


# ---------------------------------------------------------------------------
# Cleaning helpers
# ---------------------------------------------------------------------------

def _clean_disease(name: Any) -> str | None:
    if pd.isna(name):
        return None
    return str(name).strip().lower()


def _clean_symptom(value: Any) -> str | None:
    if pd.isna(value) or str(value).strip() == "":
        return None
    return str(value).strip().replace("_", " ").lower()


# ---------------------------------------------------------------------------
# Mapping builders
# ---------------------------------------------------------------------------

def build_disease_symptom_map(symptoms_df: pd.DataFrame) -> Dict[str, List[str]]:
    """Map each disease to a sorted list of its unique symptoms."""
    logger.info("Building disease-symptom map")
    mapping: Dict[str, Set[str]] = {}

    for _, row in symptoms_df.iterrows():
        disease = _clean_disease(row["Disease"])
        if disease is None:
            continue
        if disease not in mapping:
            mapping[disease] = set()
        for col in row.index:
            if col.startswith("Symptom_"):
                symptom = _clean_symptom(row[col])
                if symptom:
                    mapping[disease].add(symptom)

    return {k: sorted(v) for k, v in mapping.items()}


def build_severity_map(severity_df: pd.DataFrame) -> Dict[str, int]:
    """Map each symptom name to its integer severity weight."""
    logger.info("Building symptom-severity map")
    smap: Dict[str, int] = {}
    for _, row in severity_df.iterrows():
        symptom = _clean_symptom(row["Symptom"])
        if symptom:
            smap[symptom] = int(row["weight"])
    return smap


# ---------------------------------------------------------------------------
# Knowledge-base construction
# ---------------------------------------------------------------------------

def build_knowledge_base(
    descriptions: pd.DataFrame,
    precautions: pd.DataFrame,
    disease_symptoms: Dict[str, List[str]],
    severity_map: Dict[str, int],
) -> List[Dict[str, Any]]:
    """Compile a structured knowledge base from the cleaned data."""
    logger.info("Building knowledge base")
    kb: List[Dict[str, Any]] = []

    for _, row in descriptions.iterrows():
        disease = _clean_disease(row["Disease"])
        if disease is None or disease not in disease_symptoms:
            continue

        # Precautions
        prec_rows = precautions[precautions["Disease"].str.lower().str.strip() == disease]
        prec_list: List[str] = []
        if not prec_rows.empty:
            for col in ("Precaution_1", "Precaution_2", "Precaution_3", "Precaution_4"):
                val = prec_rows.iloc[0][col]
                if pd.notna(val) and str(val).strip():
                    prec_list.append(str(val).strip())

        # Symptoms + severity
        symptoms = disease_symptoms[disease]
        details: List[Dict[str, Any]] = []
        total_sev = 0
        for sym in symptoms:
            sev = severity_map.get(sym, 3)
            details.append({"symptom": sym, "severity": sev})
            total_sev += sev

        avg_sev = total_sev / len(symptoms) if symptoms else 3.0

        if avg_sev >= 6 or any(d["severity"] >= 7 for d in details):
            urgency = "URGENT - Seek immediate medical attention"
        elif avg_sev >= 4.5:
            urgency = "MODERATE - Consult a doctor soon"
        else:
            urgency = "MILD - Monitor symptoms and consult if persists"

        description_text = str(row["Description"]).strip()
        text_doc = (
            f"Disease: {disease.title()}\n\n"
            f"Description: {description_text}\n\n"
            f"Common Symptoms:\n{', '.join(s.replace(' ', '_') for s in symptoms)}\n\n"
            f"Severity Level: {urgency}\n\n"
            f"Precautions:\n" + "\n".join(f"- {p}" for p in prec_list)
        )

        kb.append(
            {
                "disease": disease,
                "description": description_text,
                "symptoms": symptoms,
                "symptom_details": details,
                "avg_severity": round(avg_sev, 2),
                "urgency": urgency,
                "precautions": prec_list,
                "num_symptoms": len(symptoms),
                "text_document": text_doc.strip(),
            }
        )

    return kb


# ---------------------------------------------------------------------------
# Persistence & stats
# ---------------------------------------------------------------------------

def save_knowledge_base(kb: List[Dict[str, Any]]) -> Path:
    """Write the knowledge base to JSON and log summary statistics."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as fh:
        json.dump(kb, fh, indent=2, ensure_ascii=False)
    logger.info("Saved %d diseases to %s", len(kb), OUTPUT_PATH)

    all_symptoms: Set[str] = set()
    urgency_counts: Dict[str, int] = {}
    for doc in kb:
        all_symptoms.update(doc["symptoms"])
        key = doc["urgency"].split(" -")[0]
        urgency_counts[key] = urgency_counts.get(key, 0) + 1

    logger.info("Unique symptoms: %d", len(all_symptoms))
    for urg, cnt in sorted(urgency_counts.items()):
        logger.info("  %s: %d diseases", urg, cnt)

    return OUTPUT_PATH


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the full preparation pipeline."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
    logger.info("=== Knowledge Base Preparation ===")

    descriptions, precautions, severity, symptoms_df = load_datasets()
    disease_symptoms = build_disease_symptom_map(symptoms_df)
    severity_map = build_severity_map(severity)
    kb = build_knowledge_base(descriptions, precautions, disease_symptoms, severity_map)
    save_knowledge_base(kb)

    logger.info("Done. %d diseases ready.", len(kb))


if __name__ == "__main__":
    main()
