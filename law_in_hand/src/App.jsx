import { useEffect, useRef, useState } from "react";
import { askQuestion, checkHealth } from "./services/api";
import MessageBubble from "./components/MessageBubble";

const SOURCE_TYPES = [
  { value: "", label: "All Sources" },
  { value: "statute", label: "Statutes" },
  { value: "regulation", label: "Regulations" },
  { value: "operational_policy", label: "Operational Policy" },
];

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Ask a question about Sri Lankan immigration laws, regulations, or ETA policies. Answers are grounded solely in indexed statutory provisions.",
      sources: [],
    },
  ]);
  const [input, setInput] = useState("");
  const [sourceType, setSourceType] = useState("");
  const [loading, setLoading] = useState(false);
  const [apiOnline, setApiOnline] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => {
    checkHealth()
      .then(() => setApiOnline(true))
      .catch(() => setApiOnline(false));
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function handleSubmit(e) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: question }]);
    setLoading(true);

    try {
      const data = await askQuestion({
        question,
        source_type: sourceType || null,
      });

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
        },
      ]);
      setApiOnline(true);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Error: ${err.message}`,
          error: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-screen flex-col bg-zinc-50 text-zinc-900">
      {/* Header */}
      <header className="border-b border-zinc-200 bg-white px-6 py-4">
        <div className="mx-auto flex max-w-3xl items-center justify-between">
          <div>
            <h1 className="text-base font-semibold tracking-tight">Justice In Hand</h1>
            <p className="text-xs text-zinc-500">Sri Lankan Immigration Law RAG</p>
          </div>
          <div className="flex items-center gap-2 text-xs text-zinc-500">
            <span
              className={`h-2 w-2 rounded-full ${
                apiOnline === null
                  ? "bg-zinc-300"
                  : apiOnline
                  ? "bg-emerald-500"
                  : "bg-red-500"
              }`}
            />
            {apiOnline === null ? "Checking API" : apiOnline ? "API Online" : "API Offline"}
          </div>
        </div>
      </header>

      {/* Chat Messages */}
      <main className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-3xl space-y-4">
          {messages.map((msg, i) => (
            <MessageBubble key={i} message={msg} />
          ))}
          {loading && (
            <div className="text-xs text-zinc-400">Searching statutes & generating answer…</div>
          )}
          <div ref={bottomRef} />
        </div>
      </main>

      {/* Input Area */}
      <footer className="border-t border-zinc-200 bg-white px-4 py-4">
        <div className="mx-auto max-w-3xl">
          <form onSubmit={handleSubmit} className="flex flex-col gap-2 sm:flex-row">
            <select
              value={sourceType}
              onChange={(e) => setSourceType(e.target.value)}
              className="rounded-xl border border-zinc-200 bg-zinc-50 px-3 py-2.5 text-xs font-medium text-zinc-700 outline-none focus:border-zinc-400"
            >
              {SOURCE_TYPES.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </select>

            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about Sri Lankan immigration law..."
              disabled={loading}
              className="flex-1 rounded-xl border border-zinc-200 px-4 py-2.5 text-sm outline-none focus:border-zinc-400 disabled:bg-zinc-50"
            />

            <button
              type="submit"
              disabled={loading || input.trim().length < 3}
              className="rounded-xl bg-zinc-900 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-zinc-700 disabled:opacity-40"
            >
              Ask
            </button>
          </form>
          <p className="mt-2 text-center text-[11px] text-zinc-400">
            Informational summary of retrieved statutory text — not formal legal advice.
          </p>
        </div>
      </footer>
    </div>
  );
}
