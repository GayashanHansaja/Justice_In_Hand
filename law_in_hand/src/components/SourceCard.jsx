import { DOC_LABELS, getTypeStyle } from "../data/corpus";

export default function SourceCard({ source, highlighted = false }) {
  const style = getTypeStyle(source.source_type);
  const info = DOC_LABELS[source.doc_id];

  return (
    <div
      className={`relative overflow-hidden rounded-2xl border bg-white/85 px-4 py-2.5 pl-4.5 transition ${
        highlighted
          ? "border-brass-500 bg-brass-50 ring-1 ring-brass-300"
          : "border-parchment-200 hover:border-brass-300"
      }`}
    >
      <div className={`absolute inset-y-0 left-0 w-1 ${style.bar}`} />
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-xs font-semibold text-navy-900">
          {info ? info.name : source.doc_id}
        </span>
        <span
          className={`rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${style.badge}`}
        >
          {style.label}
        </span>
      </div>
      {source.section_title && (
        <p className="mt-1 font-serif text-[13px] leading-snug text-ink-700">
          {source.section_title}
        </p>
      )}
    </div>
  );
}
