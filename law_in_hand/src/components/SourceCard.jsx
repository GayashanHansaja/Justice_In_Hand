export default function SourceCard({ source }) {
  const score =
    source.rrf_score ?? source.score ?? source.dense_score ?? null;

  return (
    <div className="rounded-lg border border-zinc-200 bg-zinc-50 p-3 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="font-semibold text-zinc-900">{source.doc_id}</span>
        <div className="flex items-center gap-2">
          <span className="rounded bg-zinc-200 px-2 py-0.5 font-medium text-zinc-700">
            {source.source_type}
          </span>
          {score !== null && (
            <span className="font-mono text-zinc-500">
              score: {Number(score).toFixed(4)}
            </span>
          )}
        </div>
      </div>
      {source.section_title && (
        <p className="mt-1 text-zinc-600">{source.section_title}</p>
      )}
    </div>
  );
}
