import { api } from "../../lib/api";
import type { EvalCase, EvalRun } from "../../lib/types";

interface EvalsPayload {
  cases: EvalCase[];
  runs: EvalRun[];
}

export default async function EvalsPage() {
  const { cases, runs } = await api.get<EvalsPayload>("/api/evals");
  const latest = runs[0] ?? null;
  const results = new Map(latest?.cases.map((c) => [c.id, c]) ?? []);

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <h1 className="text-2xl font-semibold">Evaluation</h1>
      <p className="mt-1 text-sm text-muted">
        {cases.length} published cases over the bundled corpus: answerable,
        refusal-required and citation-sensitive. The table shows the latest
        dated run — the deterministic mock, no model, no key.
      </p>

      {latest ? (
        <section aria-label="Latest run" className="mt-6">
          <div className="rounded-md border border-border bg-surface p-4">
            <h2 className="text-sm font-semibold text-text">
              Latest run — {latest.model}
            </h2>
            <p className="mt-1 text-xs text-muted">
              {latest.date} · {latest.n_cases} cases
            </p>
            <dl className="mt-3 grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
              <div>
                <dt className="text-xs text-muted">Correct</dt>
                <dd className="text-lg font-semibold text-text">
                  {latest.summary.correct}/{latest.summary.total}
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Source hit rate</dt>
                <dd className="text-lg font-semibold text-text">
                  {Math.round(latest.summary.source_hit_rate * 100)}%
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Citations valid</dt>
                <dd className="text-lg font-semibold text-text">
                  {Math.round(latest.summary.citation_valid_rate * 100)}%
                </dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Refusals</dt>
                <dd className="text-lg font-semibold text-text">
                  {latest.summary.refusals}
                </dd>
              </div>
            </dl>
            <div className="mt-3 flex flex-wrap gap-3 text-xs">
              {Object.entries(latest.summary.by_category).map(([cat, s]) => (
                <span key={cat} className="rounded border border-border px-2 py-1 text-muted">
                  {cat}: {s.correct}/{s.n}
                </span>
              ))}
            </div>
          </div>
        </section>
      ) : null}

      <section aria-label="Cases" className="mt-8">
        <h2 className="mb-3 text-sm font-semibold text-text">Cases</h2>
        <div className="overflow-x-auto rounded-md border border-border">
          <table className="w-full text-left text-sm">
            <thead className="bg-surface text-xs text-muted">
              <tr>
                <th scope="col" className="px-3 py-2">id</th>
                <th scope="col" className="px-3 py-2">category</th>
                <th scope="col" className="px-3 py-2">expected</th>
                <th scope="col" className="px-3 py-2">question</th>
                <th scope="col" className="px-3 py-2">result</th>
              </tr>
            </thead>
            <tbody>
              {cases.map((c) => {
                const r = results.get(c.id);
                return (
                  <tr key={c.id} className="border-t border-border">
                    <td className="px-3 py-2 font-mono text-xs text-muted">{c.id}</td>
                    <td className="px-3 py-2 text-xs text-muted">{c.category}</td>
                    <td className="px-3 py-2 text-xs">{c.expect}</td>
                    <td className="px-3 py-2 text-text">{c.question}</td>
                    <td className="px-3 py-2">
                      {r ? (
                        <span
                          className={`rounded px-2 py-0.5 text-xs ${
                            r.correct
                              ? "bg-success/15 text-success"
                              : "bg-danger/15 text-danger"
                          }`}
                        >
                          {r.correct ? "pass" : "fail"}
                        </span>
                      ) : (
                        <span className="text-xs text-muted">—</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-xs text-muted">
          Source-hit rate measures whether the expected document appears in the
          retrieved set — a case can still answer correctly from an adjacent
          doc. No accuracy claim is made beyond this dated table.
        </p>
      </section>
    </main>
  );
}
