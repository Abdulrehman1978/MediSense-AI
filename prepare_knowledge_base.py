"""
Disease Knowledge Base Preparation Script
This script loads all disease datasets and creates a structured knowledge base
for the RAG system.
"""

import pandas as pd
import json
from pathlib import Path


def load_datasets():
    """Load all disease-related datasets"""
    print("Loading datasets...")

    # Load all datasets
    descriptions = pd.read_csv('Datasets/symptom_Description.csv')
    precautions = pd.read_csv('Datasets/symptom_precaution.csv')
    severity = pd.read_csv('Datasets/Symptom-severity.csv')
    symptoms_data = pd.read_csv('Datasets/dataset.csv')

    return descriptions, precautions, severity, symptoms_data


def clean_disease_name(name):
    """Standardize disease names"""
    if pd.isna(name):
        return None
    return name.strip().lower()


def clean_symptom_name(symptom):
    """Clean and standardize symptom names"""
    if pd.isna(symptom) or symptom == '':
        return None
    return symptom.strip().replace('_', ' ').lower()


def create_disease_symptom_map(symptoms_data):
    """Create a mapping of diseases to their symptoms"""
    print("Creating disease-symptom mappings...")

    disease_symptoms = {}

    for _, row in symptoms_data.iterrows():
        disease = clean_disease_name(row['Disease'])
        if not disease:
            continue

        if disease not in disease_symptoms:
            disease_symptoms[disease] = set()

        # Extract all symptoms from the row
        for col in row.index:
            if col.startswith('Symptom_'):
                symptom = clean_symptom_name(row[col])
                if symptom:
                    disease_symptoms[disease].add(symptom)

    # Convert sets to sorted lists
    disease_symptoms = {k: sorted(list(v)) for k, v in disease_symptoms.items()}

    return disease_symptoms


def create_symptom_severity_map(severity):
    """Create a mapping of symptoms to their severity weights"""
    print("Creating symptom severity mappings...")

    severity_map = {}
    for _, row in severity.iterrows():
        symptom = clean_symptom_name(row['Symptom'])
        if symptom:
            severity_map[symptom] = int(row['weight'])

    return severity_map


def build_knowledge_base(descriptions, precautions, disease_symptoms, severity_map):
    """Build comprehensive knowledge base for each disease"""
    print("Building knowledge base...")

    knowledge_base = []

    for _, desc_row in descriptions.iterrows():
        disease = clean_disease_name(desc_row['Disease'])
        if not disease or disease not in disease_symptoms:
            continue

        # Get precautions for this disease
        prec_row = precautions[precautions['Disease'].str.lower().str.strip() == disease]
        precautions_list = []

        if not prec_row.empty:
            for col in ['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']:
                prec = prec_row.iloc[0][col]
                if pd.notna(prec) and prec.strip():
                    precautions_list.append(prec.strip())

        # Get symptoms and their severities
        symptoms = disease_symptoms[disease]
        symptom_details = []
        total_severity = 0

        for symptom in symptoms:
            severity_score = severity_map.get(symptom, 3)  # Default severity = 3
            symptom_details.append({
                'symptom': symptom,
                'severity': severity_score
            })
            total_severity += severity_score

        # Calculate average severity for disease classification
        avg_severity = total_severity / len(symptoms) if symptoms else 3

        # Classify disease urgency
        if avg_severity >= 6 or any(s['severity'] >= 7 for s in symptom_details):
            urgency = "URGENT - Seek immediate medical attention"
        elif avg_severity >= 4.5:
            urgency = "MODERATE - Consult a doctor soon"
        else:
            urgency = "MILD - Monitor symptoms and consult if persists"

        # Build comprehensive disease document
        disease_doc = {
            'disease': disease,
            'description': desc_row['Description'].strip(),
            'symptoms': symptoms,
            'symptom_details': symptom_details,
            'avg_severity': round(avg_severity, 2),
            'urgency': urgency,
            'precautions': precautions_list,
            'num_symptoms': len(symptoms)
        }

        # Create a rich text document for embedding
        text_document = f"""
Disease: {disease.title()}

Description: {desc_row['Description'].strip()}

Common Symptoms:
{', '.join([s.replace(' ', '_') for s in symptoms])}

Severity Level: {urgency}

Precautions:
{chr(10).join([f"- {p}" for p in precautions_list])}
"""

        disease_doc['text_document'] = text_document.strip()
        knowledge_base.append(disease_doc)

    return knowledge_base


def save_knowledge_base(knowledge_base):
    """Save knowledge base to JSON file"""
    print(f"\nSaving knowledge base with {len(knowledge_base)} diseases...")

    output_path = Path('data/disease_knowledge_base.json')
    output_path.parent.mkdir(exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(knowledge_base, f, indent=2, ensure_ascii=False)

    print(f"Knowledge base saved to {output_path}")

    # Print statistics
    print("\n=== Knowledge Base Statistics ===")
    print(f"Total diseases: {len(knowledge_base)}")

    all_symptoms = set()
    for doc in knowledge_base:
        all_symptoms.update(doc['symptoms'])
    print(f"Unique symptoms: {len(all_symptoms)}")

    urgency_counts = {}
    for doc in knowledge_base:
        urgency = doc['urgency'].split(' -')[0]
        urgency_counts[urgency] = urgency_counts.get(urgency, 0) + 1

    print(f"\nUrgency Distribution:")
    for urgency, count in sorted(urgency_counts.items()):
        print(f"  {urgency}: {count} diseases")

    return output_path


def main():
    """Main execution function"""
    print("=== Disease Knowledge Base Preparation ===\n")

    # Load datasets
    descriptions, precautions, severity, symptoms_data = load_datasets()

    # Create mappings
    disease_symptoms = create_disease_symptom_map(symptoms_data)
    severity_map = create_symptom_severity_map(severity)

    # Build knowledge base
    knowledge_base = build_knowledge_base(
        descriptions,
        precautions,
        disease_symptoms,
        severity_map
    )

    # Save to file
    output_path = save_knowledge_base(knowledge_base)

    print("\n✓ Knowledge base preparation complete!")
    print(f"\nYou can now use '{output_path}' with the RAG system.")


if __name__ == "__main__":
    main()
