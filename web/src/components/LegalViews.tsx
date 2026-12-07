export type LegalPage = "disclaimer" | "privacy" | "terms";

export function LegalViews({ page }: { page: LegalPage }) {
  return (
    <article className="mx-auto max-w-[72ch] rounded-lg border border-[#E5E7EB] bg-[#FFFFFF] p-6 sm:p-8">
      {page === "disclaimer" && (
        <div className="space-y-4">
          <h1 className="text-xl font-semibold text-[#111827]">
            Medical &amp; Data Disclaimer
          </h1>
          <p className="text-xs text-[#6B7280]">Effective Date: December 7, 2026</p>
          <div className="space-y-3 text-sm leading-relaxed text-[#374151]">
            <p>
              <strong>Informational &amp; Educational Use Only:</strong> MediSense is an educational,
              research, and appointment-preparation reference tool. It is not a medical device,
              does not establish a clinician–patient relationship, and does not provide medical
              advice, diagnosis, prognosis, or treatment recommendations.
            </p>
            <p>
              <strong>No Modification of Prescribed Care:</strong> Always consult a licensed
              physician, pharmacist, or other qualified healthcare provider before starting,
              stopping, or changing any medication, dosage, or treatment plan.
            </p>
            <p>
              <strong>Emergency Notice:</strong> Never rely on MediSense during an acute medical
              emergency. If you believe you or someone else may be experiencing an emergency,
              contact your local emergency number immediately (e.g., 112 in the EU, 911 in North
              America, or 999 in the UK).
            </p>
            <p>
              <strong>FDA FAERS &amp; Literature Limitations:</strong> Post-market adverse event
              counts displayed from the FDA Adverse Event Reporting System (FAERS) represent
              voluntary reports and potential association signals—not incidence rates or proven
              causation. Clinical trials and PubMed abstracts reflect external public registries and
              require clinical interpretation.
            </p>
          </div>
        </div>
      )}

      {page === "privacy" && (
        <div className="space-y-4">
          <h1 className="text-xl font-semibold text-[#111827]">Privacy Policy</h1>
          <p className="text-xs text-[#6B7280]">Effective Date: December 7, 2026</p>
          <div className="space-y-3 text-sm leading-relaxed text-[#374151]">
            <p>
              <strong>No Server Storage of Personal Health Inputs:</strong> MediSense does not
              create user accounts, require login, or persist your entered symptoms, medications,
              or clinical notes on any server database.
            </p>
            <p>
              <strong>Public Reference Data Caching:</strong> To keep lookups fast and avoid
              exceeding public API limits, MediSense temporarily caches responses from public
              reference APIs (NLM RxNorm, OpenFDA, ClinicalTrials.gov, and NCBI PubMed). Those
              cached entries contain public drug labels, trial descriptions, and article metadata—not
              personal user notes.
            </p>
            <p>
              <strong>Browser-Only Recent History:</strong> For convenience, the Evidence Lookup
              page stores up to five recent queries locally inside your browser&apos;s{" "}
              <code className="rounded bg-[#F3F4F6] px-1 py-0.5 text-xs">localStorage</code>. This
              data never leaves your device unless you re-run a lookup, and can be deleted anytime
              using the <em>Clear history</em> button.
            </p>
            <p>
              <strong>No Advertising Trackers:</strong> MediSense uses no third-party advertising
              networks, cross-site tracking pixels, or behavioral analytics cookies.
            </p>
          </div>
        </div>
      )}

      {page === "terms" && (
        <div className="space-y-4">
          <h1 className="text-xl font-semibold text-[#111827]">Terms of Use</h1>
          <p className="text-xs text-[#6B7280]">Effective Date: December 7, 2026</p>
          <div className="space-y-3 text-sm leading-relaxed text-[#374151]">
            <p>
              <strong>Acceptance of Terms:</strong> By accessing or using MediSense, you agree to
              these Terms of Use and acknowledge the Medical &amp; Data Disclaimer. If you do not
              agree, please discontinue use of the service.
            </p>
            <p>
              <strong>Permitted Use:</strong> You may use MediSense for personal educational
              research, appointment preparation, and lawful software evaluation. Automated scraping,
              denial-of-service abuse, or clinical deployment as a standalone diagnostic system is
              prohibited.
            </p>
            <p>
              <strong>Third-Party Public Data Sources:</strong> MediSense retrieves records in real
              time from external government and research APIs (including NLM RxNorm, OpenFDA,
              ClinicalTrials.gov, and NCBI PubMed). Availability, completeness, and timeliness
              depend on those upstream sources, and all content is provided &ldquo;as is&rdquo;
              without warranties of any kind.
            </p>
            <p>
              <strong>Limitation of Liability:</strong> To the maximum extent permitted by law, the
              MediSense authors and contributors shall not be liable for any direct, indirect,
              incidental, or consequential damages arising from reliance on information retrieved
              through this tool.
            </p>
          </div>
        </div>
      )}
    </article>
  );
}
