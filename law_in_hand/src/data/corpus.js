export const NO_CONTEXT_REPLY =
  "The provided statutory provisions do not contain enough information to answer this.";

const DISCLAIMER_RE =
  /\n*\s*Note:\s*This is an informational summary of retrieved statutory text,\s*not formal legal advice\.?\s*$/i;

export function splitDisclaimer(text = "") {
  const match = text.match(DISCLAIMER_RE);
  if (!match) return { body: text.trim(), disclaimer: null };
  return {
    body: text.slice(0, match.index).trim(),
    disclaimer: match[0].trim(),
  };
}

export const SOURCE_FILTERS = [
  { value: "", label: "All topics" },
  { value: "statute", label: "Immigration Act" },
  { value: "regulation", label: "Visa rules" },
  { value: "operational_policy", label: "ETA 2026" },
];

export const DOC_LABELS = {
  "LK-IE-ACT-CH351": {
    name: "Immigrants & Emigrants Act (Ch. 351)",
    short: "Immigration Act",
    type: "statute",
  },
  "LK-IE-REG-1956": {
    name: "Immigrants & Emigrants Regulations",
    short: "Visa Regulations",
    type: "regulation",
  },
  "LK-ETA-POLICY-2026": {
    name: "Sri Lanka Tourist ETA Rules (2026)",
    short: "ETA Rules 2026",
    type: "operational_policy",
  },
};

export const TYPE_STYLES = {
  statute: {
    label: "Law",
    badge: "border-burgundy-200 bg-burgundy-50 text-burgundy-700",
    bar: "bg-burgundy-700",
  },
  regulation: {
    label: "Regulation",
    badge: "border-navy-100 bg-navy-50 text-navy-800",
    bar: "bg-navy-800",
  },
  operational_policy: {
    label: "ETA Rule",
    badge: "border-forest-200 bg-forest-50 text-forest-700",
    bar: "bg-forest-700",
  },
};

export const DEFAULT_TYPE_STYLE = {
  label: "Source",
  badge: "border-parchment-200 bg-parchment-100 text-ink-700",
  bar: "bg-brass-500",
};

export function getTypeStyle(sourceType) {
  return TYPE_STYLES[sourceType] || DEFAULT_TYPE_STYLE;
}

export const TOURIST_SUGGESTIONS = [
  {
    kind: "eta",
    label: "Free 2026 ETA?",
    question:
      "Is the 30-day tourist ETA free in 2026, and do I still need to apply online?",
  },
  {
    kind: "work",
    label: "Remote work rules",
    question:
      "Can I do remote work or freelance while visiting on a tourist visa?",
  },
  {
    kind: "docs",
    label: "Airport documents",
    question:
      "What documents do I need to bring when arriving at the airport?",
  },
  {
    kind: "extend",
    label: "Extend my stay",
    question:
      "How long can I stay on a tourist visa, and can I extend it?",
  },
];
