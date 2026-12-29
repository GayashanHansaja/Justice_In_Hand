import { useState } from "react";
import { NO_CONTEXT_REPLY, splitDisclaimer } from "../data/corpus";
import LegalAnswerText from "./LegalAnswerText";
import SourceCard from "./SourceCard";
import {
  CheckIcon,
  ChevronDownIcon,
  CopyIcon,
  RefreshIcon,
  ScalesIcon,
} from "./LegalIcons";

export default function MessageBubble({ message, onRetry, loading }) {
  const isUser = message.role === "user";
  const [showSources, setShowSources] = useState(false);
  const [highlightDocId, setHighlightDocId] = useState(null);
  const [copied, setCopied] = useState(false);

  // User prompt bubble (clean Gemini-style pill on the right, keeping navy theme)
  if (isUser) {
    return (
      <div className="animate-fade-up flex justify-end">
        <div className="max-w-[82%] rounded-3xl rounded-tr-md bg-navy-900 px-5 py-3 text-[15px] leading-relaxed text-white shadow-xs">
          <p className="whitespace-pre-wrap">{message.content}</p>
        </div>
      </div>
    );
  }

  // Error message (airy beside emblem)
  if (message.error) {
    return (
      <div className="animate-fade-up flex items-start gap-3.5">
        <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-red-200 bg-red-50 text-red-700">
          <ScalesIcon className="h-4 w-4" />
        </span>
        <div className="flex-1 space-y-2 pt-1">
          <p className="text-[14.5px] leading-relaxed text-red-800">
            {message.content}
          </p>
          {message.question && onRetry && (
            <button
              type="button"
              disabled={loading}
              onClick={() => onRetry(message.question)}
              className="inline-flex items-center gap-1.5 rounded-full border border-red-200 bg-white px-3 py-1 text-xs font-medium text-red-700 transition hover:bg-red-50 disabled:opacity-50"
            >
              <RefreshIcon className="h-3.5 w-3.5" />
              Try again
            </button>
          )}
        </div>
      </div>
    );
  }

  const sources = message.sources || [];
  const isRefusal = (message.content || "").includes(NO_CONTEXT_REPLY);
  const { body, disclaimer } = splitDisclaimer(message.content || "");

  function handleCitationClick(docId) {
    if (!sources.length) return;
    setShowSources(true);
    setHighlightDocId(docId);
    setTimeout(() => setHighlightDocId(null), 2000);
  }

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(message.content || "");
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Clipboard unavailable
    }
  }

  // Gemini-style open, borderless assistant answer sitting directly on parchment canvas
  return (
    <div className="animate-fade-up flex items-start gap-3.5">
      <span
        className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-navy-900 text-brass-300 shadow-xs ring-2 ring-brass-200/70"
        aria-hidden="true"
      >
        <ScalesIcon className="h-4 w-4" />
      </span>

      <div className="min-w-0 flex-1 pt-0.5">
        {isRefusal ? (
          <div className="space-y-1.5 text-[15px] leading-[1.7] text-ink-700">
            <p className="font-medium text-navy-900">
              I don&apos;t have information on that in Sri Lanka&apos;s
              immigration laws.
            </p>
            <p className="text-[14.5px] text-ink-500">
              I can help with tourist visas, 2026 ETA rules, airport entry
              requirements, working remotely, and visa extensions.
            </p>
          </div>
        ) : (
          <LegalAnswerText
            content={body}
            onCitationClick={handleCitationClick}
          />
        )}

        {disclaimer && !isRefusal && (
          <p className="mt-3 text-xs italic text-ink-400">{disclaimer}</p>
        )}

        {/* Gemini-style minimal action strip */}
        <div className="mt-3 flex flex-wrap items-center gap-1.5">
          {!isRefusal && (
            <button
              type="button"
              onClick={handleCopy}
              title="Copy answer"
              className="inline-flex h-8 items-center gap-1.5 rounded-full px-2.5 text-xs text-ink-500 transition hover:bg-parchment-150/80 hover:text-navy-900"
            >
              {copied ? (
                <>
                  <CheckIcon className="h-3.5 w-3.5 text-forest-700" />
                  <span className="text-forest-700">Copied</span>
                </>
              ) : (
                <CopyIcon className="h-3.5 w-3.5" />
              )}
            </button>
          )}

          {message.question && onRetry && (
            <button
              type="button"
              disabled={loading}
              onClick={() => onRetry(message.question)}
              title="Ask again"
              className="inline-flex h-8 w-8 items-center justify-center rounded-full text-ink-500 transition hover:bg-parchment-150/80 hover:text-navy-900 disabled:opacity-40"
            >
              <RefreshIcon className="h-3.5 w-3.5" />
            </button>
          )}

          {sources.length > 0 && (
            <button
              type="button"
              onClick={() => setShowSources((prev) => !prev)}
              className={`ml-0.5 inline-flex h-8 items-center gap-1.5 rounded-full border px-3 text-xs font-medium transition ${
                showSources
                  ? "border-brass-300 bg-brass-50 text-navy-900"
                  : "border-parchment-200 bg-white/75 text-navy-800 hover:border-brass-300 hover:bg-white"
              }`}
            >
              <span>
                {sources.length}{" "}
                {sources.length === 1 ? "source" : "sources"}
              </span>
              <ChevronDownIcon
                className={`h-3 w-3 text-brass-600 transition-transform duration-200 ${
                  showSources ? "rotate-180" : ""
                }`}
              />
            </button>
          )}
        </div>

        {/* Smooth expandable sources */}
        {showSources && sources.length > 0 && (
          <div className="animate-fade-up mt-3 grid gap-2 sm:grid-cols-2">
            {sources.map((src, idx) => (
              <SourceCard
                key={`${src.doc_id}-${idx}`}
                source={src}
                highlighted={highlightDocId === src.doc_id}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
