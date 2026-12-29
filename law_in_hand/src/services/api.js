const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export { API_URL };

export async function checkHealth({ signal } = {}) {
  const res = await fetch(`${API_URL}/`, { signal });
  if (!res.ok) throw new Error("Backend unavailable");
  return res.json();
}

export async function askQuestion({
  question,
  top_k = 4,
  min_score = 0.4,
  source_type = null,
  signal,
}) {
  let res;
  try {
    res = await fetch(`${API_URL}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        top_k,
        min_score,
        source_type: source_type || null,
      }),
      signal,
    });
  } catch (err) {
    if (err.name === "AbortError") throw err;
    throw new Error(
      "Couldn't reach the server right now. Please make sure the backend is running and try again.",
      { cause: err }
    );
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed (${res.status})`);
  }
  return res.json();
}
