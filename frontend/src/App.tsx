import { ChangeEvent, FormEvent, useState } from "react";

type Source = { title: string; url: string };
type Answer = { question: string; answer: string; sources: Source[] };
type KnowledgeBase = { id: string; source_urls: string[]; document_count: number };
type ApiResponse<T> = { success: boolean; message: string; data?: T; detail?: string };

const examples = ["What are the key ideas in these documents?", "Summarize the most important concepts.", "What do these sources agree on?"];
const apiUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export default function App() {
  const [links, setLinks] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [knowledgeBase, setKnowledgeBase] = useState<KnowledgeBase | null>(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [error, setError] = useState("");
  const [indexing, setIndexing] = useState(false);
  const [loading, setLoading] = useState(false);

  async function indexLinks(event: FormEvent) {
    event.preventDefault();
    const urls = links.split(/\n|,/).map((link) => link.trim()).filter(Boolean);
    if (!urls.length || indexing) return;
    setIndexing(true); setError(""); setAnswer(null);
    try {
      const response = await fetch(`${apiUrl}/knowledge-bases/from-links`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ urls }) });
      const body = (await response.json()) as ApiResponse<KnowledgeBase>;
      if (!response.ok || !body.success || !body.data) throw new Error(body.detail || body.message || "We couldn't index those links.");
      setKnowledgeBase(body.data);
    } catch (err) { setError(err instanceof Error ? err.message : "Something went wrong while indexing the links."); }
    finally { setIndexing(false); }
  }

  async function indexFiles(event: FormEvent) {
    event.preventDefault();
    if (!files.length || indexing) return;
    setIndexing(true); setError(""); setAnswer(null);
    try {
      const formData = new FormData();
      files.forEach((file) => formData.append("files", file));
      const response = await fetch(`${apiUrl}/knowledge-bases/from-files`, { method: "POST", body: formData });
      const body = (await response.json()) as ApiResponse<KnowledgeBase>;
      if (!response.ok || !body.success || !body.data) throw new Error(body.detail || body.message || "We couldn't index those files.");
      setKnowledgeBase(body.data);
    } catch (err) { setError(err instanceof Error ? err.message : "Something went wrong while indexing the files."); }
    finally { setIndexing(false); }
  }

  function selectFiles(event: ChangeEvent<HTMLInputElement>) {
    const selected = Array.from(event.target.files ?? []).slice(0, 5);
    setFiles(selected); setKnowledgeBase(null); setAnswer(null);
  }

  async function ask(event: FormEvent) {
    event.preventDefault();
    const trimmed = question.trim();
    if (trimmed.length < 2 || loading || !knowledgeBase) return;
    setLoading(true); setError(""); setAnswer(null);
    try {
      const response = await fetch(`${apiUrl}/chat`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: trimmed, knowledge_base_id: knowledgeBase.id }) });
      const body = (await response.json()) as ApiResponse<Answer>;
      if (!response.ok || !body.success || !body.data) throw new Error(body.detail || body.message || "We couldn't generate an answer just now.");
      setAnswer(body.data);
    } catch (err) { setError(err instanceof Error ? err.message : "Something went wrong. Please try again."); }
    finally { setLoading(false); }
  }

  return <main className="shell">
    <nav><a className="brand" href="/"><span>✦</span> atlas</a><div className="status"><i /> Grounded answers</div></nav>
    <section className="hero"><p className="eyebrow">SELF-REFLECTIVE RETRIEVAL</p><h1>Bring your sources.<br /><em>Ask better questions.</em></h1><p className="lede">Atlas turns public web pages into a private, evidence-checked knowledge base—then verifies every answer against them.</p></section>
    <section className="workspace" aria-label="Create a knowledge base and ask a question">
      <form className="link-form" onSubmit={indexLinks}>
        <div className="step-label"><span>01</span> ADD YOUR SOURCES</div>
        <label htmlFor="links">Paste up to five public web links</label>
        <textarea id="links" value={links} onChange={(e) => { setLinks(e.target.value); setKnowledgeBase(null); }} placeholder={"https://example.com/article\nhttps://example.com/report"} rows={3} maxLength={6000} />
        <div className="form-footer"><span>One link per line or separated by commas</span><button disabled={indexing || !links.trim()}>{indexing ? "Indexing sources…" : "Build knowledge base  →"}</button></div>
      </form>
      <div className="source-divider"><span>OR</span></div>
      <form className="upload-form" onSubmit={indexFiles}>
        <label className="upload-label" htmlFor="files"><span className="upload-icon">↑</span><strong>Upload documents</strong><small>PDF, TXT, Markdown, DOCX, PNG, JPG, or WEBP · up to 5 files, 10 MB each</small></label>
        <input id="files" type="file" accept=".pdf,.txt,.md,.docx,.png,.jpg,.jpeg,.webp" multiple onChange={selectFiles} />
        {files.length > 0 && <div className="selected-files">{files.map((file) => <span key={`${file.name}-${file.size}`}>{file.name}</span>)}</div>}
        <div className="form-footer"><span>{files.length ? `${files.length} file${files.length === 1 ? "" : "s"} selected` : "Choose files from your computer"}</span><button disabled={indexing || !files.length}>{indexing ? "Indexing files…" : "Use uploaded files  →"}</button></div>
      </form>
      {knowledgeBase && <div className="kb-ready"><span className="ready-dot">✓</span><div><strong>Knowledge base ready</strong><small>{knowledgeBase.document_count} document chunks indexed from {knowledgeBase.source_urls.length} source{knowledgeBase.source_urls.length === 1 ? "" : "s"}</small></div></div>}
      <form className={`question-form ${knowledgeBase ? "is-ready" : ""}`} onSubmit={ask}>
        <div className="step-label"><span>02</span> ASK YOUR SOURCES</div>
        <label htmlFor="question">What would you like to understand?</label>
        <textarea id="question" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder={knowledgeBase ? "Ask a question about the links you added…" : "Add links above to unlock questions"} rows={3} maxLength={2000} disabled={!knowledgeBase} />
        <div className="form-footer"><span>{question.length}/2000</span><button disabled={loading || question.trim().length < 2 || !knowledgeBase}>{loading ? "Verifying…" : "Ask Atlas  →"}</button></div>
      </form>
      {knowledgeBase && !answer && !loading && !error && <div className="examples"><span>Try an example</span>{examples.map((example) => <button key={example} onClick={() => setQuestion(example)}>{example} <b>↗</b></button>)}</div>}
      {loading && <div className="answer-card loading"><div /><div /><div /></div>}
      {error && <div className="notice error"><strong>Atlas needs a hand.</strong><br />{error}</div>}
      {answer && <article className="answer-card"><header><span className="spark">✦</span><span>VERIFIED RESPONSE</span></header><div className="answer-text">{answer.answer}</div>{answer.sources.length > 0 && <footer><p>Grounded in {answer.sources.length} source{answer.sources.length === 1 ? "" : "s"}</p><div className="sources">{answer.sources.map((source, i) => <a href={source.url} target="_blank" rel="noreferrer" key={`${source.url}-${i}`}>{source.title || "Source"} <span>↗</span></a>)}</div></footer>}</article>}
    </section>
    <footer className="page-footer"><span>ATLAS / SELF-RAG</span><span>Evidence-first AI</span></footer>
  </main>;
}
