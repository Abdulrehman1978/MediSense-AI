import { FAERS_CAVEAT } from "./safety";
import type {
  AdverseReactionSignal,
  ClinicalTrialSummary,
  FDADrugSafetyReport,
  NormalizedDrug,
  PubMedArticle,
  ToolTraceEntry,
} from "./types";

const USER_AGENT = "MediSense-AI/2.0 (+https://github.com/RohanRajesh55/MediSense-AI)";
const PUBMED_EMAIL = "medisense-oss@users.noreply.github.com";

async function sha256Hex(input: string): Promise<string> {
  const data = new TextEncoder().encode(input);
  const digest = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function buildUrl(base: string, params?: Record<string, string | number | undefined>): string {
  if (!params) return base;
  const usp = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== "") usp.set(k, String(v));
  }
  const qs = usp.toString();
  return qs ? `${base}?${qs}` : base;
}

async function cachedGetJson<T>(
  db: D1Database,
  namespace: string,
  base: string,
  params: Record<string, string | number | undefined> | undefined,
  ttlSeconds: number,
  toolName: string,
  treat404AsEmpty = true,
): Promise<{ data: T | null; trace: ToolTraceEntry }> {
  const endpoint = buildUrl(base, params);
  const cacheKey = await sha256Hex(JSON.stringify({ namespace, endpoint }));
  const started = performance.now();
  const nowSec = Math.floor(Date.now() / 1000);

  try {
    const cached = await db
      .prepare("SELECT value_json, expires_at FROM api_cache WHERE cache_key = ?")
      .bind(cacheKey)
      .first<{ value_json: string; expires_at: number }>();

    if (cached && cached.expires_at > nowSec) {
      const parsed = JSON.parse(cached.value_json) as { __empty__?: boolean } & T;
      const isEmpty = Boolean((parsed as { __empty__?: boolean }).__empty__);
      return {
        data: isEmpty ? null : parsed,
        trace: {
          tool: toolName,
          endpoint,
          cache_hit: true,
          latency_ms: Math.round((performance.now() - started) * 100) / 100,
          status: isEmpty ? "empty" : "ok",
        },
      };
    }
  } catch (err) {
    console.error(JSON.stringify({ message: "d1 cache read error", error: String(err) }));
  }

  for (let attempt = 0; attempt < 2; attempt++) {
    try {
      const resp = await fetch(endpoint, {
        headers: { "User-Agent": USER_AGENT, Accept: "application/json" },
        signal: AbortSignal.timeout(9500),
      });
      const latency = Math.round((performance.now() - started) * 100) / 100;

      if (resp.status === 200) {
        const json = (await resp.json()) as T;
        await db
          .prepare(
            "INSERT INTO api_cache (cache_key, namespace, value_json, created_at, expires_at) VALUES (?, ?, ?, ?, ?) " +
              "ON CONFLICT(cache_key) DO UPDATE SET value_json=excluded.value_json, created_at=excluded.created_at, expires_at=excluded.expires_at",
          )
          .bind(cacheKey, namespace, JSON.stringify(json), nowSec, nowSec + ttlSeconds)
          .run()
          .catch((e) =>
            console.error(JSON.stringify({ message: "d1 cache write error", error: String(e) })),
          );
        return {
          data: json,
          trace: { tool: toolName, endpoint, cache_hit: false, latency_ms: latency, status: "ok" },
        };
      }

      if (resp.status === 404 && treat404AsEmpty) {
        await db
          .prepare(
            "INSERT INTO api_cache (cache_key, namespace, value_json, created_at, expires_at) VALUES (?, ?, ?, ?, ?) " +
              "ON CONFLICT(cache_key) DO UPDATE SET value_json=excluded.value_json, created_at=excluded.created_at, expires_at=excluded.expires_at",
          )
          .bind(cacheKey, namespace, JSON.stringify({ __empty__: true }), nowSec, nowSec + 3600)
          .run()
          .catch(() => undefined);
        return {
          data: null,
          trace: {
            tool: toolName,
            endpoint,
            cache_hit: false,
            latency_ms: latency,
            status: "empty",
            detail: "No matching records (HTTP 404)",
          },
        };
      }

      if ((resp.status === 429 || resp.status >= 500) && attempt === 0) {
        await new Promise((r) => setTimeout(r, 350));
        continue;
      }

      return {
        data: null,
        trace: {
          tool: toolName,
          endpoint,
          cache_hit: false,
          latency_ms: latency,
          status: "error",
          detail: `HTTP ${resp.status}`,
        },
      };
    } catch (err) {
      if (attempt === 0) {
        await new Promise((r) => setTimeout(r, 250));
        continue;
      }
      return {
        data: null,
        trace: {
          tool: toolName,
          endpoint,
          cache_hit: false,
          latency_ms: Math.round((performance.now() - started) * 100) / 100,
          status: "error",
          detail: err instanceof Error ? err.message : String(err),
        },
      };
    }
  }

  return {
    data: null,
    trace: { tool: toolName, endpoint, cache_hit: false, latency_ms: 0, status: "error" },
  };
}

export async function normalizeDrug(
  db: D1Database,
  drugName: string,
): Promise<{ normalized: NormalizedDrug; traces: ToolTraceEntry[] }> {
  const query = drugName.trim();
  const traces: ToolTraceEntry[] = [];
  if (!query) {
    return {
      normalized: {
        query: drugName,
        rxcui: null,
        canonical_name: "",
        ingredient_name: null,
        term_type: null,
        synonyms: [],
        match_type: "unmapped",
      },
      traces,
    };
  }

  const exact = await cachedGetJson<{ idGroup?: { rxnormId?: string[] } }>(
    db,
    "rxnorm.rxcui",
    "https://rxnav.nlm.nih.gov/REST/rxcui.json",
    { name: query, search: 2 },
    604800,
    "rxnorm_lookup",
  );
  traces.push(exact.trace);

  let rxcui: string | null = exact.data?.idGroup?.rxnormId?.[0] ?? null;
  let matchType: "exact" | "approximate" | "unmapped" = rxcui ? "exact" : "unmapped";

  if (!rxcui) {
    const approx = await cachedGetJson<{
      approximateGroup?: { candidate?: Array<{ rxcui?: string }> };
    }>(
      db,
      "rxnorm.approx",
      "https://rxnav.nlm.nih.gov/REST/approximateTerm.json",
      { term: query, maxEntries: 3 },
      604800,
      "rxnorm_approximate",
    );
    traces.push(approx.trace);
    const cand = approx.data?.approximateGroup?.candidate?.[0]?.rxcui;
    if (cand) {
      rxcui = String(cand);
      matchType = "approximate";
    }
  }

  if (!rxcui) {
    return {
      normalized: {
        query,
        rxcui: null,
        canonical_name: query.toLowerCase(),
        ingredient_name: query.toLowerCase(),
        term_type: null,
        synonyms: [],
        match_type: "unmapped",
      },
      traces,
    };
  }

  const propsResp = await cachedGetJson<{
    properties?: { name?: string; tty?: string; synonym?: string };
  }>(
    db,
    "rxnorm.properties",
    `https://rxnav.nlm.nih.gov/REST/rxcui/${rxcui}/properties.json`,
    undefined,
    604800,
    "rxnorm_properties",
  );
  traces.push(propsResp.trace);

  const props = propsResp.data?.properties ?? {};
  const canonical = String(props.name ?? query).trim();
  const tty = props.tty ?? null;
  const synonyms = props.synonym ? [props.synonym] : [];
  let ingredientName: string | null = tty === "IN" ? canonical.toLowerCase() : null;

  if (!ingredientName) {
    const rel = await cachedGetJson<{
      relatedGroup?: {
        conceptGroup?: Array<{ conceptProperties?: Array<{ name?: string }> }>;
      };
    }>(
      db,
      "rxnorm.related",
      `https://rxnav.nlm.nih.gov/REST/rxcui/${rxcui}/related.json`,
      { tty: "IN" },
      604800,
      "rxnorm_ingredient",
    );
    traces.push(rel.trace);
    const names: string[] = [];
    for (const grp of rel.data?.relatedGroup?.conceptGroup ?? []) {
      for (const cp of grp.conceptProperties ?? []) {
        if (cp.name) names.push(cp.name.toLowerCase());
      }
    }
    if (names.length > 0) {
      ingredientName = [...new Set(names)].join(", ");
    }
  }

  return {
    normalized: {
      query,
      rxcui,
      canonical_name: canonical,
      ingredient_name: ingredientName ?? canonical.toLowerCase(),
      term_type: tty,
      synonyms,
      match_type: matchType,
    },
    traces,
  };
}

function excerpt(values?: string[], maxChars = 650): string | null {
  if (!values || values.length === 0) return null;
  const joined = values.join(" ").replace(/\s+/g, " ").trim();
  if (!joined) return null;
  if (joined.length <= maxChars) return joined;
  const idx = joined.lastIndexOf(" ", maxChars);
  return `${joined.slice(0, idx > 0 ? idx : maxChars)}...`;
}

export async function lookupDrugSafety(
  db: D1Database,
  drug: NormalizedDrug,
  symptoms: string[],
): Promise<{ report: FDADrugSafetyReport; traces: ToolTraceEntry[] }> {
  const traces: ToolTraceEntry[] = [];
  const targetName = (drug.ingredient_name ?? drug.canonical_name ?? drug.query).split(",")[0].trim();

  const queries: string[] = [];
  if (drug.rxcui) queries.push(`openfda.rxcui:"${drug.rxcui}"`);
  if (targetName) queries.push(`openfda.generic_name:"${targetName}"`);
  if (drug.query && drug.query.toLowerCase() !== targetName.toLowerCase()) {
    queries.push(`openfda.brand_name:"${drug.query}"`);
  }
  if (targetName) queries.push(`"${targetName}"`);

  interface OpenFDALabelRecord {
    openfda?: { brand_name?: string[]; generic_name?: string[]; spl_id?: string[] };
    boxed_warning?: string[];
    warnings_and_cautions?: string[];
    warnings?: string[];
    adverse_reactions?: string[];
    drug_interactions?: string[];
    contraindications?: string[];
  }

  let labelRecord: OpenFDALabelRecord | null = null;
  for (const q of queries) {
    const res = await cachedGetJson<{ results?: OpenFDALabelRecord[] }>(
      db,
      "openfda.label",
      "https://api.fda.gov/drug/label.json",
      { search: q, limit: 1 },
      86400,
      "openfda_label",
    );
    traces.push(res.trace);
    if (res.data?.results?.[0]) {
      labelRecord = res.data.results[0];
      break;
    }
  }

  const faersSignals: AdverseReactionSignal[] = [];
  if (targetName || drug.query) {
    const faersResp = await cachedGetJson<{
      results?: Array<{ term?: string; count?: number }>;
    }>(
      db,
      "openfda.faers",
      "https://api.fda.gov/drug/event.json",
      {
        search: `patient.drug.medicinalproduct:"${targetName || drug.query}"`,
        count: "patient.reaction.reactionmeddrapt.exact",
        limit: 8,
      },
      86400,
      "openfda_faers",
    );
    traces.push(faersResp.trace);
    for (const row of faersResp.data?.results ?? []) {
      if (row.term && row.count !== undefined) {
        faersSignals.push({ term: row.term, report_count: Number(row.count) });
      }
    }
  }

  const boxed = excerpt(labelRecord?.boxed_warning, 700);
  const warningsList = [
    excerpt(labelRecord?.warnings_and_cautions, 550),
    excerpt(labelRecord?.warnings, 550),
  ].filter((x): x is string => Boolean(x));
  const adverse = excerpt(labelRecord?.adverse_reactions, 650);
  const interactions = excerpt(labelRecord?.drug_interactions, 550);
  const contraindications = excerpt(labelRecord?.contraindications, 450);

  const combinedLabel = [boxed, ...warningsList, adverse, contraindications]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
  const faersLower = faersSignals.map((f) => f.term.toLowerCase());
  const symptomMatches: string[] = [];
  for (const sym of symptoms) {
    const clean = sym.replace(/_/g, " ").trim().toLowerCase();
    if (!clean) continue;
    const inLabel = combinedLabel.includes(clean);
    const inFaers = faersLower.some((f) => f.includes(clean) || clean.includes(f));
    if (inLabel || inFaers) {
      const tags = [inLabel ? "FDA label" : null, inFaers ? "FAERS" : null].filter(Boolean);
      symptomMatches.push(`${clean} (${tags.join(" & ")})`);
    }
  }

  const meta = labelRecord?.openfda ?? {};
  const splId = meta.spl_id?.[0] ?? null;
  const sourceUrls = ["https://open.fda.gov/apis/drug/label/"];
  if (splId) {
    sourceUrls.push(`https://dailymed.nlm.nih.gov/dailymed/search.cfm?query=${splId}`);
  }

  return {
    report: {
      query: drug.query,
      normalized: drug,
      brand_names: (meta.brand_name ?? []).slice(0, 5),
      generic_names: (meta.generic_name ?? []).slice(0, 5),
      spl_id: splId,
      boxed_warning: boxed,
      warnings: warningsList,
      adverse_reactions_summary: adverse,
      drug_interactions_summary: interactions,
      contraindications_summary: contraindications,
      faers_top_reactions: faersSignals,
      symptom_label_matches: symptomMatches,
      faers_caveat: FAERS_CAVEAT,
      source_urls: sourceUrls,
      notes: labelRecord
        ? null
        : faersSignals.length > 0
          ? "FAERS signals retrieved; structured FDA label was not matched."
          : `No structured FDA SPL label matched '${drug.query}' directly.`,
    },
    traces,
  };
}

export async function searchClinicalTrials(
  db: D1Database,
  condition: string | null,
  intervention: string | null,
  limit = 4,
): Promise<{ trials: ClinicalTrialSummary[]; trace: ToolTraceEntry }> {
  if (!condition && !intervention) {
    return {
      trials: [],
      trace: {
        tool: "clinical_trials",
        endpoint: "https://clinicaltrials.gov/api/v2/studies",
        cache_hit: false,
        latency_ms: 0,
        status: "empty",
        detail: "Skipped: neither condition nor intervention specified",
      },
    };
  }

  interface StudyEntry {
    protocolSection?: {
      identificationModule?: { nctId?: string; briefTitle?: string; officialTitle?: string };
      statusModule?: { overallStatus?: string };
      designModule?: { phases?: string[] };
      conditionsModule?: { conditions?: string[] };
      armsInterventionsModule?: { interventions?: Array<{ name?: string }> };
      eligibilityModule?: { eligibilityCriteria?: string };
      contactsLocationsModule?: {
        locations?: Array<{ facility?: string; city?: string; country?: string }>;
      };
    };
  }

  const resp = await cachedGetJson<{ studies?: StudyEntry[] }>(
    db,
    "ctgov.studies",
    "https://clinicaltrials.gov/api/v2/studies",
    {
      pageSize: limit,
      "query.cond": condition ?? undefined,
      "query.intr": intervention ?? undefined,
      "filter.overallStatus": "RECRUITING",
    },
    43200,
    "clinical_trials",
  );

  const trials: ClinicalTrialSummary[] = [];
  for (const s of resp.data?.studies ?? []) {
    const ps = s.protocolSection;
    const nctId = ps?.identificationModule?.nctId?.trim().toUpperCase();
    if (!nctId) continue;
    const locs = (ps?.contactsLocationsModule?.locations ?? [])
      .slice(0, 3)
      .map((l) => [l.facility, l.city, l.country].filter(Boolean).join(", "))
      .filter(Boolean);
    trials.push({
      nct_id: nctId,
      title: ps?.identificationModule?.briefTitle ?? ps?.identificationModule?.officialTitle ?? nctId,
      status: ps?.statusModule?.overallStatus ?? "UNKNOWN",
      phases: ps?.designModule?.phases ?? [],
      conditions: (ps?.conditionsModule?.conditions ?? []).slice(0, 5),
      interventions: (ps?.armsInterventionsModule?.interventions ?? [])
        .slice(0, 5)
        .map((i) => i.name ?? "")
        .filter(Boolean),
      eligibility_excerpt: excerpt(
        ps?.eligibilityModule?.eligibilityCriteria ? [ps.eligibilityModule.eligibilityCriteria] : undefined,
        360,
      ),
      locations: locs,
      url: `https://clinicaltrials.gov/study/${nctId}`,
    });
  }

  if (trials.length === 0 && resp.trace.status === "ok") resp.trace.status = "empty";
  return { trials, trace: resp.trace };
}

export async function searchPubMed(
  db: D1Database,
  query: string,
  limit = 4,
): Promise<{ articles: PubMedArticle[]; traces: ToolTraceEntry[] }> {
  const clean = query.trim();
  if (!clean) return { articles: [], traces: [] };

  const traces: ToolTraceEntry[] = [];
  const esearch = await cachedGetJson<{ esearchresult?: { idlist?: string[] } }>(
    db,
    "pubmed.esearch",
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
    {
      db: "pubmed",
      term: clean,
      retmax: limit,
      sort: "relevance",
      retmode: "json",
      tool: "medisense-ai",
      email: PUBMED_EMAIL,
    },
    43200,
    "pubmed_esearch",
  );
  traces.push(esearch.trace);

  const pmids = (esearch.data?.esearchresult?.idlist ?? []).map(String);
  if (pmids.length === 0) {
    if (esearch.trace.status === "ok") esearch.trace.status = "empty";
    return { articles: [], traces };
  }

  // Sequential call avoids triggering NCBI 3 req/s rate limit when cache is cold.
  const esummary = await cachedGetJson<{
    result?: Record<
      string,
      {
        title?: string;
        fulljournalname?: string;
        source?: string;
        pubdate?: string;
        pubtype?: string[];
        authors?: Array<{ name?: string }>;
        articleids?: Array<{ idtype?: string; value?: string }>;
      }
    >;
  }>(
    db,
    "pubmed.esummary",
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
    {
      db: "pubmed",
      id: pmids.join(","),
      retmode: "json",
      tool: "medisense-ai",
      email: PUBMED_EMAIL,
    },
    86400,
    "pubmed_esummary",
  );
  traces.push(esummary.trace);

  const articles: PubMedArticle[] = [];
  const resMap = esummary.data?.result ?? {};
  for (const pmid of pmids) {
    const item = resMap[pmid];
    if (!item || typeof item !== "object") continue;
    const doi = item.articleids?.find((a) => a.idtype === "doi")?.value ?? null;
    articles.push({
      pmid,
      title: String(item.title ?? `PubMed Article ${pmid}`).replace(/\.$/, ""),
      journal: String(item.fulljournalname ?? item.source ?? "Unknown"),
      pub_date: String(item.pubdate ?? "Unknown"),
      pub_types: item.pubtype ?? [],
      authors: (item.authors ?? [])
        .slice(0, 3)
        .map((a) => a.name ?? "")
        .filter(Boolean),
      doi,
      url: `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`,
    });
  }
  return { articles, traces };
}
