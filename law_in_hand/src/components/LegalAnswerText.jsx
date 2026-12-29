import { Fragment } from "react";
import { DOC_LABELS, getTypeStyle } from "../data/corpus";

// Matches inline citations like [LK-IE-ACT-CH351, Section 14] and bold text
const INLINE_RE = /(\[LK-[A-Z0-9-]+[^\]]*\]|\*\*[^*]+\*\*)/g;

function formatCitation(raw) {
  const inner = raw.slice(1, -1).trim();
  const commaIdx = inner.indexOf(",");
  const docId = (commaIdx === -1 ? inner : inner.slice(0, commaIdx)).trim();
  const section = commaIdx === -1 ? "" : inner.slice(commaIdx + 1).trim();
  const info = DOC_LABELS[docId];
  const label = info ? info.short : docId;
  return {
    docId,
    type: info?.type,
    display: section ? `${label}, ${section}` : label,
  };
}

function renderInline(text, onCitationClick, prefix) {
  return text.split(INLINE_RE).map((part, i) => {
    if (!part) return null;
    const key = `${prefix}-${i}`;

    if (part.startsWith("[LK-") && part.endsWith("]")) {
      const { docId, type, display } = formatCitation(part);
      const style = getTypeStyle(type);
      return (
        <button
          key={key}
          type="button"
          onClick={() => onCitationClick?.(docId)}
          className={`mx-0.5 inline-flex items-center rounded-md border px-1.5 py-0.5 align-baseline text-[11px] font-medium leading-tight transition hover:opacity-85 ${style.badge}`}
        >
          {display}
        </button>
      );
    }

    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={key} className="font-semibold text-navy-900">
          {part.slice(2, -2)}
        </strong>
      );
    }

    return <Fragment key={key}>{part}</Fragment>;
  });
}

function parseBlocks(text) {
  const lines = (text || "").split("\n");
  const blocks = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i].trim();
    if (!line) {
      i += 1;
      continue;
    }

    if (/^[-*•]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^[-*•]\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^[-*•]\s+/, ""));
        i += 1;
      }
      blocks.push({ type: "ul", items });
      continue;
    }

    if (/^\d+[.)]\s+/.test(line)) {
      const items = [];
      while (i < lines.length && /^\d+[.)]\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^\d+[.)]\s+/, ""));
        i += 1;
      }
      blocks.push({ type: "ol", items });
      continue;
    }

    const para = [];
    while (
      i < lines.length &&
      lines[i].trim() &&
      !/^[-*•]\s+/.test(lines[i].trim()) &&
      !/^\d+[.)]\s+/.test(lines[i].trim())
    ) {
      para.push(lines[i].trim());
      i += 1;
    }
    blocks.push({ type: "p", text: para.join(" ") });
  }

  return blocks;
}

export default function LegalAnswerText({ content, onCitationClick }) {
  const blocks = parseBlocks(content);

  return (
    <div className="space-y-2.5 text-[14.5px] leading-[1.68] text-ink-700">
      {blocks.map((block, idx) => {
        if (block.type === "ul") {
          return (
            <ul key={idx} className="space-y-1.5 pl-1">
              {block.items.map((item, j) => (
                <li key={j} className="flex gap-2.5">
                  <span className="mt-[10px] h-1.5 w-1.5 shrink-0 rounded-full bg-brass-500" />
                  <span className="flex-1">
                    {renderInline(item, onCitationClick, `ul-${idx}-${j}`)}
                  </span>
                </li>
              ))}
            </ul>
          );
        }

        if (block.type === "ol") {
          return (
            <ol key={idx} className="list-decimal space-y-1.5 pl-5 marker:font-medium marker:text-brass-700">
              {block.items.map((item, j) => (
                <li key={j}>
                  {renderInline(item, onCitationClick, `ol-${idx}-${j}`)}
                </li>
              ))}
            </ol>
          );
        }

        return (
          <p key={idx}>
            {renderInline(block.text, onCitationClick, `p-${idx}`)}
          </p>
        );
      })}
    </div>
  );
}
