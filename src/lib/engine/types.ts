export type Line = {
  no: number | null;
  name: string;
  qty: number | null;
  unit?: string;
  unitPrice: number | null;
  amount: number | null;
};
export type FileInfo = { author?: string; creator?: string; created?: string };
export type Sheet = {
  id: string;
  letterhead: string;
  date?: string;
  lines: Line[];
  subtotal?: number | null;
  tax?: number | null;
  total?: number | null;
  notes: string[];
  file?: FileInfo;
};
/** A misspelling somebody (the model) proposes. The rules only use it if the exact characters are on the paper. */
export type Oddity = { written: string; meant: string };
/** Lines that are the same piece of work, however each firm words them. Indexes into each sheet's lines. */
export type Group = { item: string; asked: boolean; lines: Record<string, number[]> };
/** The same fact in two or more quotes, with the exact words each paper uses. Checked against the paper before it counts. `in100`: how many of a hundred honest firms would write the same, a guess by the model. */
export type Detail = { what: string; in100?: number; quotes: Record<string, string> };
export type Case = { request: string; sheets: Sheet[]; oddities: Oddity[]; groups?: Group[]; details?: Detail[] };

export type RowPair = { a: number; b: number };
export type Trace =
  | { kind: 'ratio'; points: number; ratio: number; rows: RowPair[]; of: number }
  | { kind: 'same-price'; points: number; rows: RowPair[]; of: number }
  | { kind: 'numbering'; points: number; missing: number[]; doubled: number[] }
  | { kind: 'typo'; points: number; written: string; meant: string; everywhere: boolean }
  | { kind: 'arithmetic'; points: number; where: 'line' | 'subtotal' | 'tax' | 'total'; offA: number; offB: number; row?: RowPair }
  | { kind: 'omission'; points: number; item: string }
  | { kind: 'quantity'; points: number; values: { value: number; unit: string; row: RowPair }[] }
  | { kind: 'unasked'; points: number; items: { name: string; row: RowPair }[] }
  | { kind: 'detail'; points: number; what: string; inA: string; inB: string }
  | { kind: 'reference'; points: number; value: string }
  | { kind: 'wording'; points: number; rows: RowPair[]; of: number }
  | { kind: 'name-leak'; points: number; found: string; on: string }
  | { kind: 'contact'; points: number; value: string }
  | { kind: 'phrase'; points: number; text: string }
  | { kind: 'file'; points: number; author?: string; minutesApart?: number };

/** Things two sheets share that do NOT count, and why. */
export type Explained =
  | { kind: 'typo'; written: string; meant: string; why: 'common' | 'request' }
  | { kind: 'numbering'; why: 'request' }
  | { kind: 'software'; name: string }
  | { kind: 'usual'; text: string }
  | { kind: 'quantities'; why: 'request' | 'job'; count: number }
  | { kind: 'phrase'; text: string; why: 'request' | 'standard' };

export type Verdict = 'one-draft' | 'odd' | 'nothing';
export type PairResult = {
  a: string;
  b: string;
  rows: RowPair[];
  traces: Trace[];
  explained: Explained[];
  points: number;
  verdict: Verdict;
};
export type CaseResult = { pairs: PairResult[]; top: PairResult | null };
