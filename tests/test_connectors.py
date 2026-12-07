"""Tests for async biomedical connectors, retry logic, and SQLite TTL caching."""

import httpx

from medisense.cache import SQLiteTTLCache
from medisense.connectors.base import CachedAPIClient


async def test_rxnorm_brand_to_ingredient_and_cache_hit(mock_service) -> None:
    service, calls, _ = mock_service

    norm1, traces1 = await service.rxnorm.normalize_drug("Advil")
    assert norm1.rxcui == "153010"
    assert norm1.ingredient_name == "ibuprofen"
    assert norm1.match_type == "exact"
    assert all(not t.cache_hit for t in traces1)

    initial_rxcui_calls = calls["/REST/rxcui.json"]
    norm2, traces2 = await service.rxnorm.normalize_drug("Advil")
    assert norm2.ingredient_name == "ibuprofen"
    assert all(t.cache_hit for t in traces2)
    assert calls["/REST/rxcui.json"] == initial_rxcui_calls


async def test_rxnorm_approximate_and_unmapped(mock_service) -> None:
    service, _, _ = mock_service
    approx, _ = await service.rxnorm.normalize_drug("ibuprofn")
    assert approx.rxcui == "5640"
    assert approx.match_type == "approximate"

    unmapped, _ = await service.rxnorm.normalize_drug("zzzunknown")
    assert unmapped.rxcui is None
    assert unmapped.match_type == "unmapped"


async def test_openfda_label_faers_and_symptom_overlap(mock_service) -> None:
    service, _, _ = mock_service
    report, _ = await service.lookup_single_drug_safety(
        "Advil", symptoms=["stomach pain", "nausea"]
    )
    assert report.boxed_warning is not None
    assert "stomach pain (FDA label)" in report.symptom_label_matches
    assert "nausea (FDA label & FAERS)" in report.symptom_label_matches
    assert report.faers_top_reactions[0].term == "NAUSEA"


async def test_clinical_trials_and_pubmed(mock_service) -> None:
    service, _, _ = mock_service
    trials, tr_trace = await service.trials.search_trials(
        condition="Osteoarthritis", intervention="Ibuprofen"
    )
    assert tr_trace.status == "ok"
    assert trials[0].nct_id == "NCT05551234"
    assert trials[0].url == "https://clinicaltrials.gov/study/NCT05551234"

    articles, pm_traces = await service.pubmed.search_articles("ibuprofen bleeding")
    assert len(pm_traces) == 2
    assert articles[0].pmid == "38001122"
    assert articles[0].doi == "10.1136/bmj.test"


async def test_service_pubmed_falls_back_when_conjunction_empty() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        params = dict(request.url.params)
        if path.endswith("/rxcui.json"):
            return httpx.Response(200, json={"idGroup": {"rxnormId": ["5640"]}})
        if path.endswith("/5640/properties.json"):
            return httpx.Response(
                200, json={"properties": {"rxcui": "5640", "name": "ibuprofen", "tty": "IN"}}
            )
        if path.endswith("/drug/label.json") or path.endswith("/drug/event.json"):
            return httpx.Response(404, json={})
        if path.endswith("/api/v2/studies"):
            return httpx.Response(200, json={"studies": []})
        if path.endswith("/esearch.fcgi"):
            term = params.get("term", "")
            if "AND" in term:
                return httpx.Response(200, json={"esearchresult": {"idlist": []}})
            return httpx.Response(200, json={"esearchresult": {"idlist": ["11223344"]}})
        if path.endswith("/esummary.fcgi"):
            return httpx.Response(
                200,
                json={
                    "result": {
                        "uids": ["11223344"],
                        "11223344": {
                            "uid": "11223344",
                            "title": "Osteoarthritis overview",
                            "fulljournalname": "Lancet",
                            "pubdate": "2024",
                            "pubtype": ["Review"],
                            "authors": [],
                            "articleids": [],
                        },
                    }
                },
            )
        return httpx.Response(404, json={})

    from medisense.service import MediSenseService

    cache = SQLiteTTLCache(":memory:")
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as hc:
        svc = MediSenseService(CachedAPIClient(cache=cache, http_client=hc))
        brief = await svc.build_evidence_brief(
            medications=["ibuprofen"], condition="osteoarthritis"
        )
        assert len(brief.pubmed_articles) == 1
        assert brief.pubmed_articles[0].pmid == "11223344"
        assert "PMID:11223344" in brief.verified_citation_registry


async def test_retry_on_503_and_404_empty() -> None:
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if request.url.path == "/flaky":
            if attempts == 1:
                return httpx.Response(503, json={"err": "busy"})
            return httpx.Response(200, json={"ok": True})
        return httpx.Response(404, json={})

    cache = SQLiteTTLCache(":memory:")
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as hc:
        client = CachedAPIClient(cache=cache, http_client=hc)
        data, trace = await client.get_json("test.flaky", "https://example.org/flaky")
        assert data == {"ok": True}
        assert trace.status == "ok"
        assert attempts == 2

        empty_data, empty_trace = await client.get_json("test.missing", "https://example.org/missing")
        assert empty_data is None
        assert empty_trace.status == "empty"
