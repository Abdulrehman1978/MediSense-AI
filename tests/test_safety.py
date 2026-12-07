"""Tests for deterministic red-flag triage and post-generation citation verification."""

from medisense.safety.citation_verifier import extract_citations, verify_citations
from medisense.safety.red_flags import screen_red_flags


def test_emergency_acs_detection() -> None:
    res = screen_red_flags(["chest pain", "sweating"])
    assert res.is_emergency is True
    assert res.acuity == "EMERGENCY"
    assert any(m.rule_id == "RF-ACS-01" for m in res.matches)


def test_emergency_scar_drug_reaction_requires_co_context() -> None:
    res = screen_red_flags(
        ["blistering rash"], context_text="Started lamotrigine 10 days ago with fever"
    )
    assert res.is_emergency is True
    assert any(m.rule_id == "RF-SCAR-04" for m in res.matches)


def test_negated_red_flags_do_not_trigger_emergency() -> None:
    res = screen_red_flags(
        ["mild nausea", "heartburn"],
        context_text=(
            "No chest pain, denies shortness of breath, without vomiting blood or "
            "black tarry stools, not a thunderclap headache."
        ),
    )
    assert res.is_emergency is False
    assert res.acuity == "ROUTINE"
    assert res.matches == []


def test_negation_does_not_suppress_subsequent_positive_assertion() -> None:
    res = screen_red_flags(
        ["mild cough"],
        context_text="No fever and has chest pain.",
    )
    assert res.is_emergency is True
    assert any(m.rule_id == "RF-ACS-01" for m in res.matches)


def test_indirect_phrasing_cross_clause_and_family_history() -> None:
    stroke = screen_red_flags(
        [],
        context_text="My face feels droopy on the left and words are coming out slurred.",
    )
    assert stroke.is_emergency is True

    cross = screen_red_flags(
        [],
        context_text="No fever or rash, though my chest feels tight when climbing stairs.",
    )
    assert cross.is_emergency is True

    fam = screen_red_flags(
        ["mild reflux"],
        context_text=(
            "My father had chest pain and a heart attack last year; "
            "I have mild reflux after coffee."
        ),
    )
    assert fam.is_emergency is False
    assert fam.acuity == "ROUTINE"


def test_urgent_jaundice_without_emergency() -> None:
    res = screen_red_flags(["jaundice", "fatigue"])
    assert res.is_emergency is False
    assert res.acuity == "URGENT"
    assert any(m.rule_id == "RF-URGENT-09" for m in res.matches)


def test_citation_verifier_passes_grounded_ids_with_disclaimer() -> None:
    text = (
        "Findings from PMID:38001122 and trial NCT05551234 for RxCUI:5640. "
        "For educational purposes only; not medical advice."
    )
    res = verify_citations(text, ["PMID:38001122", "NCT05551234", "RxCUI:5640"])
    assert res.passed is True
    assert res.unverified_ids == []
    assert res.has_disclaimer is True


def test_citation_verifier_catches_hallucinated_pmid_and_nct() -> None:
    text = (
        "Verified NCT05551234 alongside fake PMID:99999999 and "
        "https://pubmed.ncbi.nlm.nih.gov/88888888/ plus NCT11112222. "
        "Not medical advice."
    )
    res = verify_citations(text, ["NCT05551234"])
    assert res.passed is False
    assert res.verified_ids == ["NCT05551234"]
    assert res.unverified_ids == ["PMID:99999999", "PMID:88888888", "NCT11112222"]


def test_citation_verifier_requires_disclaimer() -> None:
    res = verify_citations("Study PMID:38001122 shows benefit.", ["PMID:38001122"])
    assert res.passed is False
    assert res.has_disclaimer is False
    assert extract_citations("Check nct05551234 and pmid 38001122") == [
        "PMID:38001122",
        "NCT05551234",
    ]
