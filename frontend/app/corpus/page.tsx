import { api } from "../../lib/api";
import type { CorpusPayload } from "../../lib/types";

export default async function CorpusPage() {
  const corpus = await api.get<CorpusPayload>("/api/corpus");

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <h1 className="text-2xl font-semibold">Corpus</h1>
      <p className="mt-1 text-sm text-muted">
        One public documentation corpus, committed to the repo: the FastAPI
        tutorial docs (MIT licence), snapshotted 2026-11-19.{" "}
        {corpus.stats.documents} documents → {corpus.stats.chunks} chunks.
      </p>

      <section aria-label="Documents" className="mt-6">
        <div className="overflow-x-auto rounded-md border border-border">
          <table className="w-full text-left text-sm">
            <thead className="bg-surface text-xs text-muted">
              <tr>
                <th scope="col" className="px-3 py-2">source</th>
                <th scope="col" className="px-3 py-2">title</th>
                <th scope="col" className="px-3 py-2">licence</th>
                <th scope="col" className="px-3 py-2">snapshot</th>
              </tr>
            </thead>
            <tbody>
              {corpus.documents.map((d) => (
                <tr key={d.source_path} className="border-t border-border">
                  <td className="px-3 py-2 font-mono text-xs text-accent">
                    {d.source_path}
                  </td>
                  <td className="px-3 py-2 text-text">
                    {d.title.replace(/\s*\{[^}]*\}\s*$/, "")}
                  </td>
                  <td className="px-3 py-2 text-xs text-muted">{d.licence}</td>
                  <td className="px-3 py-2 text-xs text-muted">{d.snapshot_date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
