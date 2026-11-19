"use client";

import { useState } from "react";

import { Badge, Button, Card } from "@shared/ui";

import { api, isDemo } from "../lib/api";
import type { AnswerPayload } from "../lib/types";
import demoData from "../lib/demo-data.json";

const SUGGESTED = isDemo
  ? (demoData.questions as string[])
  : [
      "How do I declare path parameters in a route?",
      "How do I enable CORS so a browser frontend can call the API?",
      "How do I bake bread?",
    ];

export default function AskPage() {
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [current, setCurrent] = useState<AnswerPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function ask(q: string) {
    const text = q.trim();
    if (!text || busy) return;
    setBusy(true);
    setError(null);
    try {
      const res = await api.post<AnswerPayload>("/api/ask", { question: text });
      setCurrent(res);
      setQuestion("");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <h1 className="text-2xl font-semibold">Ask the FastAPI docs</h1>
      <p className="mt-1 text-sm text-muted">
        Answers are composed only from retrieved passages — every claim cites a
        source, and a question without evidence gets a refusal, not a guess.
      </p>

      <form
        className="mt-6 flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          void ask(question);
        }}
      >
        <label htmlFor="question" className="sr-only">
          Question
        </label>
        <input
          id="question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask something the FastAPI tutorial covers…"
          className="min-w-0 flex-1 rounded-md border border-border bg-surface px-3 py-2 text-sm text-text placeholder:text-muted focus:outline-none focus:ring-2 focus:ring-focus"
        />
        <Button type="submit" disabled={busy || question.trim().length < 3}>
          {busy ? "Asking…" : "Ask"}
        </Button>
      </form>

      <div className="mt-3 flex flex-wrap gap-2" aria-label="Suggested questions">
        {SUGGESTED.map((q) => (
          <button
            key={q}
            type="button"
            onClick={() => void ask(q)}
            className="rounded-full border border-border bg-surface px-3 py-1 text-xs text-muted hover:text-text"
          >
            {q}
          </button>
        ))}
      </div>

      {error ? (
        <p role="alert" className="mt-4 rounded-md border border-danger/40 bg-danger/10 px-3 py-2 text-sm text-danger">
          {error}
        </p>
      ) : null}

      {current ? <AnswerView answer={current} /> : null}
    </main>
  );
}

function AnswerView({ answer }: { answer: AnswerPayload }) {
  const [showWhy, setShowWhy] = useState(false);
  return (
    <section className="mt-8" aria-label="Answer">
      <Card>
        <div className="flex items-start justify-between gap-3">
          <h2 className="text-sm font-semibold text-muted">{answer.question}</h2>
          <Badge tone={answer.refusal ? "warning" : "success"}>
            {answer.refusal ? "refused" : "answered"}
          </Badge>
        </div>
        <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-text">
          {answer.text}
        </p>
        {answer.citations.length > 0 ? (
          <ul className="mt-3 space-y-1 text-xs text-muted" aria-label="Citations">
            {answer.citations.map((c) => (
              <li key={`${c.n}-${c.chunk_id}`}>
                <span className="font-mono text-accent">[{c.n}]</span>{" "}
                <code>{c.source}</code> — {c.heading.replace(/\s*\{[^}]*\}\s*$/, "")}
              </li>
            ))}
          </ul>
        ) : null}
        <div className="mt-4">
          <button
            type="button"
            onClick={() => setShowWhy((v) => !v)}
            className="text-xs text-accent hover:underline"
            aria-expanded={showWhy}
          >
            {showWhy ? "Hide why" : "Why this answer?"}
          </button>
        </div>
      </Card>

      {showWhy ? <WhyPanel answer={answer} /> : null}
    </section>
  );
}

function WhyPanel({ answer }: { answer: AnswerPayload }) {
  const check = answer.citation_check;
  return (
    <div className="mt-3 space-y-3" aria-label="Evidence panel">
      <Card>
        <h3 className="text-xs font-semibold uppercase tracking-wide text-muted">
          Citation check
        </h3>
        <p className="mt-2 text-sm text-text">
          {check.checked} citation{check.checked === 1 ? "" : "s"} checked ·{" "}
          {check.supported} resolve to retrieved chunks
          {check.unsupported.length > 0
            ? ` · ${check.unsupported.length} unsupported: [${check.unsupported.join(", ")}]`
            : ""}
          {check.coverage !== undefined
            ? ` · question-term coverage ${check.coverage}`
            : ""}
        </p>
      </Card>
      {answer.retrieved.map((p) => (
        <Card key={p.chunk_id}>
          <div className="flex items-center justify-between gap-3">
            <h3 className="text-xs font-semibold text-text">
              <span className="font-mono text-accent">[{p.n}]</span>{" "}
              <code>{p.source}</code>
            </h3>
            <span className="text-xs text-muted">score {p.score}</span>
          </div>
          <p className="mt-1 text-xs text-muted">
            {p.heading.replace(/\s*\{[^}]*\}\s*$/, "")}
          </p>
          <p className="mt-2 text-sm leading-relaxed text-text">{p.text}</p>
        </Card>
      ))}
      {answer.retrieved.length === 0 ? (
        <p className="text-sm text-muted">
          No passages were retrieved — this is why the answer is a refusal.
        </p>
      ) : null}
    </div>
  );
}
