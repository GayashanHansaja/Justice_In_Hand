import { useState } from "react";
import SourceCard from "./SourceCard";

export default function MessageBubble({ message }) {
  const [showSources, setShowSources] = useState(false);
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? "bg-zinc-900 text-white"
            : message.error
            ? "border border-red-200 bg-red-50 text-red-700"
            : "border border-zinc-200 bg-white text-zinc-800 shadow-xs"
        }`}
      >
        <p className="whitespace-pre-wrap">{message.content}</p>

        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="mt-3 border-t border-zinc-100 pt-2">
            <button
              type="button"
              onClick={() => setShowSources((prev) => !prev)}
              className="text-xs font-medium text-zinc-500 hover:text-zinc-900"
            >
              {showSources ? "Hide" : "View"} cited sources ({message.sources.length})
            </button>

            {showSources && (
              <div className="mt-2 space-y-2">
                {message.sources.map((src, idx) => (
                  <SourceCard key={`${src.doc_id}-${idx}`} source={src} />
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
