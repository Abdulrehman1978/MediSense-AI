"""Core orchestrator combining red-flag triage and fault-isolated biomedical lookups."""

import asyncio

from medisense.connectors.base import CachedAPIClient
from medisense.connectors.clinical_trials import ClinicalTrialsConnector
from medisense.connectors.openfda import OpenFDAConnector
from medisense.connectors.pubmed import PubMedConnector
from medisense.connectors.rxnorm import RxNormConnector
from medisense.safety.red_flags import screen_red_flags
from medisense.schemas import (
    ClinicalTrialSummary,
    EvidenceBrief,
    FDADrugSafetyReport,
    PubMedArticle,
    SourceStatus,
    ToolTraceEntry,
)

DEFAULT_CONNECTOR_TIMEOUT_S = 10.0


def _build_clinician_questions(
    symptoms: list[str],
    drug_reports: list[FDADrugSafetyReport],
    is_emergency: bool,
) -> list[str]:
    """Generate focused appointment-preparation questions grounded in findings."""
    questions: list[str] = []
    if is_emergency:
        questions.append(
            "Emergency red flags were detected: seek immediate emergency care rather than waiting "
            "for a routine appointment."
        )
        return questions

    for report in drug_reports:
        drug_label = report.normalized.ingredient_name or report.query
        if report.boxed_warning:
            questions.append(
                f"Does my current dose or clinical history interact with the FDA boxed warning "
                f"listed for {drug_label}?"
            )
        if report.symptom_label_matches:
            matched = ", ".join(report.symptom_label_matches[:3])
            questions.append(
                f"Could my reported symptom(s) ({matched}) be an adverse effect or interaction "
                f"related to {drug_label}, and should I continue it as prescribed until evaluated?"
            )

    if symptoms:
        questions.append(
            "Given symptom onset, severity, and duration, what differential possibilities or "
            "diagnostic tests would you recommend next?"
        )
    questions.append(
        "Which warning signs should prompt urgent or emergency re-evaluation while monitoring?"
    )
    return questions


class MediSenseService:
    """High-level async orchestrator for MediSense safety, drug, trial, and literature tools."""

    def __init__(
        self,
        client: CachedAPIClient | None = None,
        connector_timeout_seconds: float = DEFAULT_CONNECTOR_TIMEOUT_S,
    ) -> None:
        self.client = client if client is not None else CachedAPIClient()
        self.connector_timeout = connector_timeout_seconds
        self.rxnorm = RxNormConnector(self.client)
        self.openfda = OpenFDAConnector(self.client)
        self.trials = ClinicalTrialsConnector(self.client)
        self.pubmed = PubMedConnector(self.client)

    async def close(self) -> None:
        await self.client.close()

    async def lookup_single_drug_safety(
        self,
        medication: str,
        symptoms: list[str] | None = None,
    ) -> tuple[FDADrugSafetyReport, list[ToolTraceEntry]]:
        """Normalize a medication via RxNorm and retrieve OpenFDA label + FAERS signals."""
        norm, rx_traces = await self.rxnorm.normalize_drug(medication)
        report, fda_traces = await self.openfda.lookup_drug_safety(norm, symptoms=symptoms)
        return report, [*rx_traces, *fda_traces]

    async def build_evidence_brief(
        self,
        *,
        symptoms: list[str] | None = None,
        medications: list[str] | None = None,
        condition: str | None = None,
        context_text: str = "",
        max_trials: int = 4,
        max_pubmed: int = 4,
    ) -> EvidenceBrief:
        """Execute deterministic red-flag screening + fault-isolated live biomedical lookups."""
        clean_symptoms = [s.strip() for s in (symptoms or []) if s and s.strip()]
        clean_meds = [m.strip() for m in (medications or []) if m and m.strip()]
        clean_condition = condition.strip() if condition and condition.strip() else None

        # 1. Deterministic red-flag gate runs unconditionally first.
        red_flags = screen_red_flags(clean_symptoms, context_text=context_text)

        traces: list[ToolTraceEntry] = []
        source_statuses: list[SourceStatus] = []

        # 2. Fault-isolated RxNorm + OpenFDA safety lookups so one failure does not abort others.
        reports: list[FDADrugSafetyReport] = []
        if clean_meds:
            raw_drug_results = await asyncio.gather(
                *(
                    asyncio.wait_for(
                        self.lookup_single_drug_safety(med, symptoms=clean_symptoms),
                        timeout=self.connector_timeout,
                    )
                    for med in clean_meds
                ),
                return_exceptions=True,
            )
            drug_errors: list[str] = []
            for med, item in zip(clean_meds, raw_drug_results):
                if isinstance(item, BaseException):
                    msg = f"{med}: {type(item).__name__}"
                    drug_errors.append(msg)
                    traces.append(
                        ToolTraceEntry(
                            tool="rxnorm_openfda",
                            endpoint="https://api.fda.gov/drug/label.json",
                            status="error",
                            detail=msg,
                        )
                    )
                else:
                    report, d_traces = item
                    reports.append(report)
                    traces.extend(d_traces)

            if drug_errors and not reports:
                source_statuses.append(
                    SourceStatus(
                        source="rxnorm_openfda",
                        status="error",
                        message=f"Drug safety lookup unavailable ({'; '.join(drug_errors)}).",
                    )
                )
            elif drug_errors:
                source_statuses.append(
                    SourceStatus(
                        source="rxnorm_openfda",
                        status="partial",
                        message=f"Partial drug lookup error ({'; '.join(drug_errors)}).",
                    )
                )
            else:
                has_upstream_err = any(
                    t.tool.startswith(("rxnorm", "openfda")) and t.status == "error"
                    for t in traces
                )
                source_statuses.append(
                    SourceStatus(
                        source="rxnorm_openfda",
                        status="partial" if has_upstream_err else "ok",
                        message=(
                            "One or more FDA/RxNorm endpoints returned an error."
                            if has_upstream_err
                            else None
                        ),
                    )
                )
        else:
            source_statuses.append(SourceStatus(source="rxnorm_openfda", status="skipped"))

        normalized_meds = [
            (r.normalized.ingredient_name or r.query).split(",")[0].strip() for r in reports
        ] or clean_meds

        trial_cond = clean_condition or (", ".join(clean_symptoms[:3]) if clean_symptoms else None)
        trial_intr = normalized_meds[0] if normalized_meds else None
        pubmed_terms = [
            p for p in [clean_condition, *normalized_meds[:1], *clean_symptoms[:1]] if p
        ]
        pubmed_query = " AND ".join(f'"{t}"' for t in pubmed_terms[:2]) if pubmed_terms else ""

        async def _run_trials() -> tuple[list[ClinicalTrialSummary], ToolTraceEntry]:
            if not (trial_cond or trial_intr):
                return [], ToolTraceEntry(
                    tool="clinical_trials",
                    endpoint="https://clinicaltrials.gov/api/v2/studies",
                    status="empty",
                    detail="Skipped: no condition or medication provided",
                )
            return await asyncio.wait_for(
                self.trials.search_trials(
                    condition=trial_cond, intervention=trial_intr, limit=max_trials
                ),
                timeout=self.connector_timeout,
            )

        async def _run_pubmed() -> tuple[list[PubMedArticle], list[ToolTraceEntry]]:
            if not pubmed_query:
                return [], []
            articles, p_traces = await asyncio.wait_for(
                self.pubmed.search_articles(pubmed_query, limit=max_pubmed),
                timeout=self.connector_timeout,
            )
            if not articles and len(pubmed_terms) > 1:
                fb_articles, fb_traces = await asyncio.wait_for(
                    self.pubmed.search_articles(f'"{pubmed_terms[0]}"', limit=max_pubmed),
                    timeout=self.connector_timeout,
                )
                return fb_articles, [*p_traces, *fb_traces]
            return articles, p_traces

        trials_outcome, pubmed_outcome = await asyncio.gather(
            _run_trials(),
            _run_pubmed(),
            return_exceptions=True,
        )

        # 3. Collect ClinicalTrials outcome safely
        trial_list: list[ClinicalTrialSummary] = []
        if isinstance(trials_outcome, BaseException):
            msg = f"ClinicalTrials.gov lookup failed ({type(trials_outcome).__name__})."
            traces.append(
                ToolTraceEntry(
                    tool="clinical_trials",
                    endpoint="https://clinicaltrials.gov/api/v2/studies",
                    status="error",
                    detail=msg,
                )
            )
            source_statuses.append(
                SourceStatus(source="clinical_trials", status="error", message=msg)
            )
        else:
            trial_list, trial_trace = trials_outcome
            traces.append(trial_trace)
            if not (trial_cond or trial_intr):
                source_statuses.append(SourceStatus(source="clinical_trials", status="skipped"))
            elif trial_trace.status == "error":
                source_statuses.append(
                    SourceStatus(
                        source="clinical_trials",
                        status="error",
                        message=f"ClinicalTrials.gov error ({trial_trace.detail}).",
                    )
                )
            else:
                source_statuses.append(
                    SourceStatus(
                        source="clinical_trials",
                        status="ok" if trial_list else "empty",
                    )
                )

        # 4. Collect PubMed outcome safely
        article_list: list[PubMedArticle] = []
        if isinstance(pubmed_outcome, BaseException):
            msg = f"PubMed lookup failed ({type(pubmed_outcome).__name__})."
            traces.append(
                ToolTraceEntry(
                    tool="pubmed",
                    endpoint="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                    status="error",
                    detail=msg,
                )
            )
            source_statuses.append(SourceStatus(source="pubmed", status="error", message=msg))
        else:
            article_list, pubmed_traces = pubmed_outcome
            traces.extend(pubmed_traces)
            if not pubmed_query:
                source_statuses.append(SourceStatus(source="pubmed", status="skipped"))
            elif any(t.status == "error" for t in pubmed_traces) and not article_list:
                err_detail = next(
                    (t.detail for t in pubmed_traces if t.status == "error" and t.detail),
                    "Upstream error",
                )
                source_statuses.append(
                    SourceStatus(
                        source="pubmed",
                        status="error",
                        message=f"PubMed lookup error ({err_detail}).",
                    )
                )
            else:
                source_statuses.append(
                    SourceStatus(
                        source="pubmed",
                        status="ok" if article_list else "empty",
                    )
                )

        # 5. Construct verified citation registry for downstream grounding checks.
        registry: list[str] = []
        for r in reports:
            if r.normalized.rxcui:
                registry.append(f"RxCUI:{r.normalized.rxcui}")
        for t in trial_list:
            registry.append(t.nct_id)
        for a in article_list:
            registry.append(f"PMID:{a.pmid}")
        registry = list(dict.fromkeys(registry))

        summary_parts: list[str] = []
        if clean_condition:
            summary_parts.append(f"Condition: {clean_condition}")
        if clean_meds:
            summary_parts.append(f"Medications: {', '.join(clean_meds)}")
        if clean_symptoms:
            summary_parts.append(f"Symptoms: {', '.join(clean_symptoms)}")

        return EvidenceBrief(
            query_summary=" | ".join(summary_parts) or "Empty query",
            symptoms=clean_symptoms,
            medications=clean_meds,
            condition=clean_condition,
            red_flag_screening=red_flags,
            drug_safety_reports=reports,
            clinical_trials=trial_list,
            pubmed_articles=article_list,
            source_statuses=source_statuses,
            verified_citation_registry=registry,
            clinician_questions=_build_clinician_questions(
                clean_symptoms, reports, red_flags.is_emergency
            ),
            tool_trace=traces,
        )
