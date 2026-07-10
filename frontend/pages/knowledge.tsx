import { useState } from "react";

export default function Knowledge() {
  const [orgId, setOrgId] = useState("org-demo");
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");

  const backendUrl =
    process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

  async function ask() {
    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    setError("");
    setLoading(true);
    setResult(null);

    try {
      const res = await fetch(`${backendUrl}/api/knowledge/query`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          organization_id: orgId,
          question,
        }),
      });

      if (!res.ok) {
        throw new Error("Unable to query the knowledge base.");
      }

      const data = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-6 py-8">
      <header className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Knowledge Base</h1>
          <p className="mt-1 text-sm text-slate-600">
            Ask questions grounded in your uploaded organizational documents.
          </p>
        </div>
      </header>

      <section className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-[2fr_1fr]">
        <div className="rounded-2xl border bg-white p-6 shadow-sm">
          <div>
            <label className="block text-sm font-medium text-slate-700">
              Organization ID
            </label>
            <input
              value={orgId}
              onChange={(event) => setOrgId(event.target.value)}
              className="mt-2 w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          <div className="mt-5">
            <label className="block text-sm font-medium text-slate-700">
              Question
            </label>
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              className="mt-2 h-44 w-full rounded-xl border border-slate-200 px-4 py-3 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              placeholder="Ask something like: What is our mission? What programs do we run? What documents are missing?"
            />
          </div>

          <div className="mt-5 flex items-center gap-3">
            <button
              onClick={ask}
              disabled={loading}
              className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:bg-slate-300"
            >
              {loading ? "Searching..." : "Ask"}
            </button>

            <button
              onClick={() => {
                setQuestion("");
                setResult(null);
                setError("");
              }}
              className="rounded-xl border px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Clear
            </button>
          </div>

          {error && (
            <div className="mt-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {error}
            </div>
          )}
        </div>

        <aside className="rounded-2xl border bg-white p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-slate-900">Answer</h3>

          <div className="mt-4 min-h-[180px] text-sm text-slate-700">
            {!result && !loading && !error && (
              <div className="rounded-xl border border-dashed p-4 text-slate-500">
                Enter a question to receive an answer grounded in uploaded
                organizational documents.
              </div>
            )}

            {loading && (
              <div className="rounded-xl bg-slate-50 p-4 text-slate-500">
                Searching the organizational knowledge base...
              </div>
            )}

            {result && (
              <div>
                <div className="whitespace-pre-wrap leading-6 text-slate-800">
                  {result.answer}
                </div>

                <div className="mt-6">
                  <h4 className="font-semibold text-slate-900">Sources</h4>

                  <div className="mt-3 space-y-3">
                    {result.citations?.length ? (
                      result.citations.map((citation: any, index: number) => (
                        <div
                          key={index}
                          className="rounded-xl border bg-slate-50 p-3 text-sm text-slate-600"
                        >
                          <div className="font-medium text-slate-900">
                            {citation.filename}
                          </div>
                          <div className="mt-1 text-xs">
                            Page {citation.page_number} · Chunk{" "}
                            {citation.chunk_index}
                          </div>
                        </div>
                      ))
                    ) : (
                      <div className="rounded-xl border border-dashed p-3 text-sm text-slate-500">
                        No source citations returned.
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}
          </div>
        </aside>
      </section>
    </div>
  );
}