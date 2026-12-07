/**
 * Deterministically transform dense FDA SPL label paragraphs into short,
 * readable bullet points without altering clinical facts.
 */

const SECTION_PREFIX = /^(?:\d+(?:\.\d+)?\s+)?(?:WARNING|WARNINGS AND PRECAUTIONS|BOXED WARNING|ADVERSE REACTIONS|DRUG INTERACTIONS|CONTRAINDICATIONS)\s*:?\s*/i;
const BRACKET_REF = /\[(?:see|See)\s+[^\]]+\]/g;

function cleanSentenceCase(text: string): string {
  const cleaned = text.replace(SECTION_PREFIX, "").replace(BRACKET_REF, "").replace(/\s+/g, " ").trim();
  if (!cleaned) return "";
  // Convert SHOUTING ALL-CAPS lead words (>3 words in caps) into normal sentence case.
  const letters = cleaned.replace(/[^a-zA-Z]/g, "");
  const upperCount = (cleaned.match(/[A-Z]/g) ?? []).length;
  if (letters.length > 12 && upperCount / letters.length > 0.65) {
    const lower = cleaned.toLowerCase();
    return lower.charAt(0).toUpperCase() + lower.slice(1);
  }
  return cleaned;
}

export function extractFdaBullets(raw: string | null | undefined, maxBullets = 3): string[] {
  if (!raw) return [];
  const cleaned = cleanSentenceCase(raw);
  if (!cleaned) return [];

  // Split on sentence boundaries or bullet markers.
  const parts = cleaned
    .split(/(?<=[.!?])\s+(?=[A-Z0-9])|(?:\s*[•;]\s+)/)
    .map((p) => p.replace(/\s+/g, " ").trim())
    .filter((p) => p.length > 18);

  const bullets: string[] = [];
  for (const part of parts) {
    if (bullets.length >= maxBullets) break;
    const clipped =
      part.length > 180 ? `${part.slice(0, 177).replace(/\s+\S*$/, "")}...` : part;
    bullets.push(clipped.endsWith(".") || clipped.endsWith("...") ? clipped : `${clipped}.`);
  }

  if (bullets.length === 0 && cleaned) {
    return [cleaned.length > 180 ? `${cleaned.slice(0, 177)}...` : cleaned];
  }
  return bullets;
}
