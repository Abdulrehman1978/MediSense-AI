"""OpenFDA Drug Labeling and FAERS Adverse Event API connector."""

import re

from medisense.connectors.base import CachedAPIClient
from medisense.schemas import (
    AdverseReactionSignal,
    FDADrugSafetyReport,
    NormalizedDrug,
    ToolTraceEntry,
)

OPENFDA_BASE = "https://api.fda.gov/drug"


def _excerpt(values: list[str] | None, max_chars: int = 650) -> str | None:
    """Clean and truncate FDA label narrative arrays safely."""
    if not values:
        return None
    joined = re.sub(r"\s+", " ", " ".join(str(v) for v in values)).strip()
    if not joined:
        return None
    if len(joined) <= max_chars:
        return joined
    clipped = joined[:max_chars].rsplit(" ", 1)[0]
    return f"{clipped}..."


def _match_symptoms_against_text(
    symptoms: list[str],
    narrative_parts: list[str | None],
    faers_terms: list[AdverseReactionSignal],
) -> list[str]:
    """Identify reported symptoms mentioned in FDA label text or top FAERS reactions."""
    if not symptoms:
        return []
    combined_label = " ".join(p.lower() for p in narrative_parts if p)
    faers_names = [sig.term.lower() for sig in faers_terms]
    matched: list[str] = []

    for sym in symptoms:
        clean = sym.replace("_", " ").strip().lower()
        if not clean:
            continue
        in_label = clean in combined_label
        in_faers = any(clean in f or f in clean for f in faers_names)
        if in_label or in_faers:
            sources: list[str] = []
            if in_label:
                sources.append("FDA label")
            if in_faers:
                sources.append("FAERS")
            matched.append(f"{clean} ({' & '.join(sources)})")
    return matched


class OpenFDAConnector:
    """Query OpenFDA structured drug labels and post-market FAERS event aggregations."""

    def __init__(self, client: CachedAPIClient) -> None:
        self._client = client

    async def lookup_drug_safety(
        self,
        drug: NormalizedDrug,
        symptoms: list[str] | None = None,
        faers_limit: int = 8,
    ) -> tuple[FDADrugSafetyReport, list[ToolTraceEntry]]:
        """Retrieve FDA label warnings and top FAERS adverse reaction counts."""
        traces: list[ToolTraceEntry] = []
        target_name = (
            (drug.ingredient_name or drug.canonical_name or drug.query).split(",")[0].strip()
        )

        # 1. Try label queries in specificity order:
        #    rxcui -> generic_name -> brand_name -> general search
        search_queries: list[str] = []
        if drug.rxcui:
            search_queries.append(f'openfda.rxcui:"{drug.rxcui}"')
        if target_name:
            search_queries.append(f'openfda.generic_name:"{target_name}"')
        if drug.query and drug.query.lower() != target_name.lower():
            search_queries.append(f'openfda.brand_name:"{drug.query}"')
        if target_name:
            search_queries.append(f'"{target_name}"')

        label_record: dict | None = None
        for q in search_queries:
            data, trace = await self._client.get_json(
                "openfda.label",
                f"{OPENFDA_BASE}/label.json",
                params={"search": q, "limit": 1},
                ttl_seconds=86400,
                tool_name="openfda_label",
            )
            traces.append(trace)
            results = (data or {}).get("results") or []
            if results:
                label_record = results[0]
                break

        # 2. Query FAERS adverse reaction counts for the normalized substance
        faers_target = target_name or drug.query
        faers_signals: list[AdverseReactionSignal] = []
        if faers_target:
            faers_data, faers_trace = await self._client.get_json(
                "openfda.faers",
                f"{OPENFDA_BASE}/event.json",
                params={
                    "search": f'patient.drug.medicinalproduct:"{faers_target}"',
                    "count": "patient.reaction.reactionmeddrapt.exact",
                    "limit": faers_limit,
                },
                ttl_seconds=86400,
                tool_name="openfda_faers",
            )
            traces.append(faers_trace)
            for row in (faers_data or {}).get("results") or []:
                term = row.get("term")
                count = row.get("count")
                if term and count is not None:
                    faers_signals.append(
                        AdverseReactionSignal(term=str(term), report_count=int(count))
                    )

        if label_record is None:
            symptom_hits = _match_symptoms_against_text(symptoms or [], [], faers_signals)
            return (
                FDADrugSafetyReport(
                    query=drug.query,
                    normalized=drug,
                    faers_top_reactions=faers_signals,
                    symptom_label_matches=symptom_hits,
                    source_urls=["https://open.fda.gov/apis/drug/"],
                    notes=(
                        f"No structured FDA SPL label matched '{drug.query}' directly."
                        if not faers_signals
                        else "FAERS signals retrieved; structured FDA label was not matched."
                    ),
                ),
                traces,
            )

        meta = label_record.get("openfda") or {}
        brand_names = [str(x) for x in (meta.get("brand_name") or [])[:5]]
        generic_names = [str(x) for x in (meta.get("generic_name") or [])[:5]]
        spl_ids = meta.get("spl_id") or []
        spl_id = str(spl_ids[0]) if spl_ids else None

        boxed = _excerpt(label_record.get("boxed_warning"), max_chars=700)
        warnings_list: list[str] = []
        for field in ("warnings_and_cautions", "warnings"):
            text = _excerpt(label_record.get(field), max_chars=550)
            if text:
                warnings_list.append(text)
        adverse = _excerpt(label_record.get("adverse_reactions"), max_chars=650)
        interactions = _excerpt(label_record.get("drug_interactions"), max_chars=550)
        contraindications = _excerpt(label_record.get("contraindications"), max_chars=450)

        symptom_hits = _match_symptoms_against_text(
            symptoms or [],
            [boxed, *warnings_list, adverse, contraindications],
            faers_signals,
        )

        source_urls = ["https://open.fda.gov/apis/drug/label/"]
        if spl_id:
            source_urls.append(f"https://dailymed.nlm.nih.gov/dailymed/search.cfm?query={spl_id}")

        return (
            FDADrugSafetyReport(
                query=drug.query,
                normalized=drug,
                brand_names=brand_names,
                generic_names=generic_names,
                spl_id=spl_id,
                boxed_warning=boxed,
                warnings=warnings_list,
                adverse_reactions_summary=adverse,
                drug_interactions_summary=interactions,
                contraindications_summary=contraindications,
                faers_top_reactions=faers_signals,
                symptom_label_matches=symptom_hits,
                source_urls=source_urls,
            ),
            traces,
        )
