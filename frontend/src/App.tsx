import { FormEvent, useState } from "react";

type Source = { title: string; url: string };
type Answer = { question: string; answer: string; sources: Source[] };
type ApiResponse = { success: boolean; message: string; data?: Answer };

const examples = [
  "What is an LLM agent?",
  "Explain prompt engineering in simple terms.",
  "How do reward models work?",
];
const apiUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function ask(event: FormEvent) {
    event.preventDefault();
    const trimmed = question.trim();
    if (trimmed.length < 2 || loading) return;
    setLoading(true);
    setError("");
    setAnswer(null);
    try {
      const response = await fetch(`${apiUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmed }),
      });
      const body = (await response.json()) as ApiResponse;
      if (!response.ok || !body.success || !body.data) {
        throw new Error(body.message || "We couldn't generate an answer just now.");
      }
      setAnswer(body.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <nav><a className="brand" href="/"><span>✦</span> atlas</a><div className="status"><i /> Grounded answers</div></nav>
      <section className="hero">
        <p className="eyebrow">SELF-REFLECTIVE RETRIEVAL</p>
        <h1>Answers that check<br /><em>their own work.</em></h1>
        <p className="lede">Ask the knowledge base. Atlas retrieves evidence, tests relevance, and verifies its response before it reaches you.</p>
      </section>
      <section className="workspace" aria-label="Ask a question">
        <form onSubmit={ask}>
          <label htmlFor="question">What would you like to understand?</label>
          <textarea id="question" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask a question about AI, agents, prompting…" rows={3} maxLength={2000} />
          <div className="form-footer"><span>{question.length}/2000</span><button disabled={loading || question.trim().length < 2}>{loading ? "Verifying…" : "Ask Atlas  →"}</button></div>
        </form>
        {!answer && !loading && !error && <div className="examples"><span>Try an example</span>{examples.map((example) => <button key={example} onClick={() => setQuestion(example)}>{example} <b>↗</b></button>)}</div>}
        {loading && <div className="answer-card loading"><div /><div /><div /></div>}
        {error && <div className="notice error"><strong>Couldn’t reach Atlas.</strong><br />{error}</div>}
        {answer && <article className="answer-card"><header><span className="spark">✦</span><span>VERIFIED RESPONSE</span></header><div className="answer-text">{answer.answer}</div>{answer.sources.length > 0 && <footer><p>Grounded in {answer.sources.length} source{answer.sources.length === 1 ? "" : "s"}</p><div className="sources">{answer.sources.map((source, i) => <a href={source.url} target="_blank" rel="noreferrer" key={`${source.url}-${i}`}>{source.title || "Source"} <span>↗</span></a>)}</div></footer>}</article>}
      </section>
      <footer className="page-footer"><span>ATLAS / SELF-RAG</span><span>Evidence-first AI</span></footer>
    </main>
  );
}
