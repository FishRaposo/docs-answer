/** Shared shapes mirroring the backend payloads. */

export interface RetrievedPassage {
  n: number;
  chunk_id: number;
  source: string;
  heading: string;
  text: string;
  score: number;
}

export interface Citation {
  n: number;
  chunk_id: number;
  source: string;
  heading: string;
}

export interface CitationCheck {
  checked: number;
  supported: number;
  unsupported: number[];
  coverage?: number;
}

export interface AnswerPayload {
  question: string;
  refusal: boolean;
  text: string;
  citations: Citation[];
  retrieved: RetrievedPassage[];
  citation_check: CitationCheck;
}

export interface EvalCase {
  id: string;
  category: string;
  expect: string;
  question: string;
  sources?: string[];
}

export interface EvalRun {
  run_id: string;
  date: string;
  model: string;
  n_cases: number;
  summary: {
    total: number;
    correct: number;
    accuracy: number;
    by_category: Record<string, { n: number; correct: number; accuracy: number }>;
    source_hit_rate: number;
    citation_valid_rate: number;
    refusals: number;
  };
  cases: {
    id: string;
    category: string;
    expect: string;
    refused: boolean;
    correct: boolean;
    source_hit: boolean | null;
    citations_valid: boolean;
    top_source: string;
  }[];
}

export interface CorpusPayload {
  stats: { documents: number; chunks: number };
  documents: {
    source_path: string;
    title: string;
    licence: string;
    snapshot_date: string;
  }[];
}
