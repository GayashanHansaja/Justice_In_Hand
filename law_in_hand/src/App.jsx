import { useEffect, useRef, useState } from "react";
import { askQuestion, checkHealth } from "./services/api";
import { SOURCE_FILTERS, TOURIST_SUGGESTIONS } from "./data/corpus";
import MessageBubble from "./components/MessageBubble";
import {
  CloseIcon,
  MenuIcon,
  PlusIcon,
  ScalesIcon,
  SendIcon,
  StopIcon,
  SuggestionIcon,
  TrashIcon,
} from "./components/LegalIcons";

const STORAGE_KEY = "justice_in_hand_chats_v1";
const MAX_CHATS = 15;

function loadChats() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function makeId() {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
}

export default function App() {
  const [chats, setChats] = useState(() => loadChats());
  const [activeChatId, setActiveChatId] = useState(null);
  const [messages, setMessages] = useState([]);

  const [input, setInput] = useState("");
  const [sourceType, setSourceType] = useState("");
  const [loading, setLoading] = useState(false);
  const [apiOnline, setApiOnline] = useState(null);
  const [drawerOpen, setDrawerOpen] = useState(false);

  const bottomRef = useRef(null);
  const textareaRef = useRef(null);
  const abortRef = useRef(null);

  useEffect(() => {
    checkHealth()
      .then(() => setApiOnline(true))
      .catch(() => setApiOnline(false));
  }, []);

  useEffect(() => {
    if (messages.length > 0 || loading) {
      bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, loading]);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 150)}px`;
  }, [input]);

  useEffect(() => {
    if (!drawerOpen) return;
    function onKeyDown(e) {
      if (e.key === "Escape") setDrawerOpen(false);
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [drawerOpen]);

  function saveChats(next) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch {
      // Storage unavailable
    }
  }

  function recordChat(chatId, updatedMessages) {
    const firstUser = updatedMessages.find((m) => m.role === "user");
    if (!firstUser) return;
    const entry = {
      id: chatId,
      title: firstUser.content.slice(0, 48),
      messages: updatedMessages,
      updatedAt: Date.now(),
    };
    setChats((prev) => {
      const next = [entry, ...prev.filter((c) => c.id !== chatId)].slice(
        0,
        MAX_CHATS
      );
      saveChats(next);
      return next;
    });
  }

  function stopRequest() {
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
    setLoading(false);
  }

  function handleNewChat() {
    stopRequest();
    setActiveChatId(null);
    setMessages([]);
    setInput("");
    setDrawerOpen(false);
    setTimeout(() => textareaRef.current?.focus(), 40);
  }

  function handleOpenChat(chat) {
    stopRequest();
    setActiveChatId(chat.id);
    setMessages(chat.messages || []);
    setDrawerOpen(false);
  }

  function handleDeleteChat(id) {
    setChats((prev) => {
      const next = prev.filter((c) => c.id !== id);
      saveChats(next);
      return next;
    });
    if (activeChatId === id) {
      setActiveChatId(null);
      setMessages([]);
    }
  }

  async function sendQuestion(text) {
    const question = text.trim();
    if (question.length < 3 || loading) return;

    const chatId = activeChatId || makeId();
    if (!activeChatId) setActiveChatId(chatId);

    const withUser = [...messages, { role: "user", content: question }];
    setInput("");
    setMessages(withUser);
    setLoading(true);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const data = await askQuestion({
        question,
        source_type: sourceType || null,
        signal: controller.signal,
      });

      const updated = [
        ...withUser,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
          question,
        },
      ];
      setMessages(updated);
      recordChat(chatId, updated);
      setApiOnline(true);
    } catch (err) {
      if (err.name === "AbortError") return;
      setMessages([
        ...withUser,
        {
          role: "assistant",
          content: err.message,
          error: true,
          question,
        },
      ]);
      if (err.message.toLowerCase().includes("reach the server")) {
        setApiOnline(false);
      }
    } finally {
      if (abortRef.current === controller) abortRef.current = null;
      setLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    sendQuestion(input);
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendQuestion(input);
    }
  }

  const isEmpty = messages.length === 0;
  const canSend = input.trim().length >= 3;

  // Shared Gemini-style floating pill composer
  const composer = (
    <form
      onSubmit={handleSubmit}
      className="composer-shadow rounded-3xl border border-parchment-200 bg-white px-4 pb-2.5 pt-3 transition focus-within:border-brass-300"
    >
      <textarea
        ref={textareaRef}
        rows={1}
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Ask about Sri Lankan visas, ETA, or travel law…"
        disabled={loading}
        className="clean-scroll max-h-36 w-full resize-none bg-transparent px-1 text-[15px] leading-relaxed text-ink-900 placeholder:text-ink-400 focus:outline-none disabled:opacity-60"
      />

      <div className="mt-2 flex items-center justify-between gap-2">
        <select
          value={sourceType}
          onChange={(e) => setSourceType(e.target.value)}
          aria-label="Choose topic"
          className="rounded-full border border-parchment-200 bg-parchment-50 px-3 py-1.5 text-xs font-medium text-navy-900 outline-none transition hover:border-brass-300 hover:bg-brass-50"
        >
          {SOURCE_FILTERS.map((f) => (
            <option key={f.value} value={f.value}>
              {f.label}
            </option>
          ))}
        </select>

        {loading ? (
          <button
            type="button"
            onClick={stopRequest}
            aria-label="Stop response"
            className="flex h-9 w-9 items-center justify-center rounded-full bg-navy-900 text-brass-300 transition hover:bg-navy-800"
          >
            <StopIcon className="h-3.5 w-3.5" />
          </button>
        ) : (
          <button
            type="submit"
            disabled={!canSend}
            aria-label="Send message"
            className="flex h-9 w-9 items-center justify-center rounded-full bg-navy-900 text-brass-300 transition hover:bg-navy-800 disabled:bg-parchment-150 disabled:text-ink-400"
          >
            <SendIcon className="h-4 w-4" />
          </button>
        )}
      </div>
    </form>
  );

  return (
    <div className="legal-bg relative flex h-screen flex-col text-ink-900">
      {/* Slide-over Minimal History Drawer (closed by default like Gemini) */}
      {drawerOpen && (
        <div
          className="fixed inset-0 z-40 flex"
          role="dialog"
          aria-modal="true"
          aria-label="Recent chats"
        >
          <div
            className="fixed inset-0 bg-navy-900/30 backdrop-blur-[1px]"
            onClick={() => setDrawerOpen(false)}
          />
          <aside className="animate-fade-up relative z-10 flex h-full w-72 flex-col border-r border-parchment-200 bg-parchment-50 p-4 shadow-xl">
            <div className="flex items-center justify-between pb-3">
              <div className="flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-navy-900 text-brass-300">
                  <ScalesIcon className="h-4 w-4" />
                </span>
                <span className="font-serif text-sm font-semibold text-navy-900">
                  Justice In Hand
                </span>
              </div>
              <button
                type="button"
                onClick={() => setDrawerOpen(false)}
                aria-label="Close menu"
                className="flex h-8 w-8 items-center justify-center rounded-full text-ink-500 transition hover:bg-parchment-150 hover:text-navy-900"
              >
                <CloseIcon className="h-4 w-4" />
              </button>
            </div>

            <button
              type="button"
              onClick={handleNewChat}
              className="mt-1 flex w-full items-center gap-2 rounded-full border border-parchment-200 bg-white px-4 py-2.5 text-sm font-medium text-navy-900 shadow-xs transition hover:border-brass-300 hover:bg-brass-50"
            >
              <PlusIcon className="h-4 w-4 text-brass-700" />
              New chat
            </button>

            <p className="mt-6 px-2 text-[11px] font-semibold uppercase tracking-wider text-ink-400">
              Recent
            </p>

            <div className="clean-scroll mt-2 flex-1 space-y-0.5 overflow-y-auto">
              {chats.length === 0 ? (
                <p className="px-2 py-3 text-xs text-ink-400">
                  Your recent questions will show up here.
                </p>
              ) : (
                chats.map((chat) => (
                  <div
                    key={chat.id}
                    className={`group flex items-center gap-1 rounded-full px-3 py-2 text-sm transition ${
                      chat.id === activeChatId
                        ? "bg-brass-50 font-medium text-navy-900 ring-1 ring-brass-200"
                        : "text-ink-700 hover:bg-parchment-150/80"
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => handleOpenChat(chat)}
                      className="min-w-0 flex-1 truncate text-left"
                    >
                      {chat.title}
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDeleteChat(chat.id)}
                      aria-label="Delete chat"
                      className="shrink-0 rounded-full p-1 text-ink-400 opacity-0 transition hover:text-red-600 group-hover:opacity-100 focus:opacity-100"
                    >
                      <TrashIcon className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))
              )}
            </div>

            <p className="mt-3 border-t border-parchment-200 pt-3 text-[11px] text-ink-400">
              Based on Sri Lankan immigration law &amp; 2026 ETA rules.
            </p>
          </aside>
        </div>
      )}

      {/* Minimal Seamless Top Bar */}
      <header className="shrink-0">
        <div className="flex h-16 items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setDrawerOpen(true)}
              aria-label="Open chat history"
              className="flex h-9 w-9 items-center justify-center rounded-full text-navy-900 transition hover:bg-parchment-150/80"
            >
              <MenuIcon className="h-5 w-5" />
            </button>

            <button
              type="button"
              onClick={handleNewChat}
              className="flex items-center gap-2.5 text-left"
            >
              <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-navy-900 text-brass-300 shadow-xs">
                <ScalesIcon className="h-4 w-4" />
              </span>
              <span className="leading-tight">
                <span className="block font-serif text-[17px] font-semibold tracking-tight text-navy-900">
                  Justice In Hand
                </span>
                <span className="hidden text-[10.5px] text-ink-500 sm:block">
                  Sri Lanka Travel Law
                </span>
              </span>
            </button>
          </div>

          <div className="flex items-center gap-2.5">
            <span
              className="inline-flex items-center gap-1.5 rounded-full border border-parchment-200/80 bg-white/70 px-2.5 py-1 text-[11px] text-ink-500"
              title={
                apiOnline === null
                  ? "Checking connection"
                  : apiOnline
                  ? "Connected"
                  : "Server offline"
              }
            >
              <span
                className={`h-2 w-2 rounded-full ${
                  apiOnline === null
                    ? "animate-pulse bg-brass-300"
                    : apiOnline
                    ? "bg-emerald-500"
                    : "bg-red-500"
                }`}
              />
              <span className="hidden sm:inline">
                {apiOnline === null
                  ? "Connecting"
                  : apiOnline
                  ? "Online"
                  : "Offline"}
              </span>
            </span>

            {!isEmpty && (
              <button
                type="button"
                onClick={handleNewChat}
                className="inline-flex h-9 items-center gap-1.5 rounded-full border border-parchment-200 bg-white/80 px-3.5 text-xs font-medium text-navy-900 transition hover:border-brass-300 hover:bg-brass-50"
              >
                <PlusIcon className="h-3.5 w-3.5 text-brass-700" />
                <span className="hidden sm:inline">New chat</span>
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content: Centered Gemini Welcome OR Airy Scrollable Chat */}
      {isEmpty ? (
        <main className="flex flex-1 flex-col items-center justify-center px-4 pb-12 sm:px-6">
          <div className="animate-fade-up w-full max-w-[720px]">
            <div className="mb-8 flex flex-col items-center text-center sm:mb-9">
              <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-navy-900 text-brass-300 shadow-sm ring-4 ring-brass-200/50">
                <ScalesIcon className="h-6 w-6" />
              </div>

              <h1 className="gemini-law-heading font-serif text-3xl font-semibold tracking-tight sm:text-[42px] sm:leading-[1.14]">
                Hello, traveler
              </h1>
              <p className="mt-2 font-serif text-lg text-ink-500 sm:text-xl">
                How can I help with Sri Lankan travel law today?
              </p>

              {apiOnline === false && (
                <p className="mt-4 rounded-full border border-red-200 bg-red-50 px-4 py-1.5 text-xs text-red-700">
                  Server is offline — please start the backend to ask questions.
                </p>
              )}
            </div>

            {composer}

            {/* Gemini-style Pill Suggestion Chips */}
            <div className="mt-5 flex flex-wrap items-center justify-center gap-2">
              {TOURIST_SUGGESTIONS.map((s) => (
                <button
                  key={s.label}
                  type="button"
                  onClick={() => sendQuestion(s.question)}
                  className="inline-flex items-center gap-2 rounded-full border border-parchment-200 bg-white/85 px-4 py-2 text-[13px] font-medium text-ink-700 shadow-2xs transition hover:-translate-y-0.5 hover:border-brass-300 hover:bg-brass-50/80 hover:text-navy-900"
                >
                  <SuggestionIcon
                    kind={s.kind}
                    className="h-3.5 w-3.5 text-brass-600"
                  />
                  {s.label}
                </button>
              ))}
            </div>

            <p className="mt-8 text-center text-[11px] text-ink-400">
              Answers come from Sri Lankan immigration law &amp; 2026 ETA rules —
              general info, not formal legal advice.
            </p>
          </div>
        </main>
      ) : (
        <>
          <main className="clean-scroll flex-1 overflow-y-auto px-4 pb-6 pt-3 sm:px-6">
            <div className="mx-auto max-w-[740px] space-y-8 pb-6">
              {messages.map((msg, i) => (
                <MessageBubble
                  key={i}
                  message={msg}
                  loading={loading}
                  onRetry={(q) => sendQuestion(q)}
                />
              ))}

              {/* Gemini-style Shimmer Thinking State */}
              {loading && (
                <div className="animate-fade-up flex items-start gap-3.5">
                  <span className="animate-slow-pulse mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-navy-900 text-brass-300 shadow-xs ring-2 ring-brass-200/80">
                    <ScalesIcon className="h-4 w-4" />
                  </span>
                  <div className="flex-1 space-y-2.5 pt-1.5">
                    <p className="text-xs font-medium text-brass-700">
                      Checking Sri Lankan law…
                    </p>
                    <div className="law-shimmer h-3 w-11/12 rounded-full" />
                    <div className="law-shimmer h-3 w-4/5 rounded-full" />
                    <div className="law-shimmer h-3 w-2/5 rounded-full" />
                  </div>
                </div>
              )}

              <div ref={bottomRef} />
            </div>
          </main>

          <footer className="shrink-0 bg-gradient-to-t from-parchment-50 via-parchment-50/95 to-transparent px-4 pb-4 pt-2 sm:px-6">
            <div className="mx-auto max-w-[740px]">
              {composer}
              <p className="mt-2 text-center text-[11px] text-ink-400">
                General info from Sri Lankan immigration law — not formal legal
                advice.
              </p>
            </div>
          </footer>
        </>
      )}
    </div>
  );
}
