import type { PairResult } from './engine';
import { squash } from './engine';
/** What can be recognised on somebody else's job: slips of the hand, odd sentences, a file signature. Never a price, a name or a phone number. */
export function marksOf(p: PairResult): string[] {
  const out: string[] = [];
  for (const t of p.traces) {
    if (t.kind === 'typo') out.push(`t:${squash(t.written)}>${squash(t.meant)}`);
    if (t.kind === 'phrase' && !/\d{4,}|@/.test(t.text)) out.push(`p:${squash(t.text)}`);
    if (t.kind === 'file' && t.author) out.push(`f:${squash(t.author)}`);
  }
  return out.slice(0, 12);
}
/** SHA-256 in the browser, so the words themselves are never sent. The server scrambles it again with a secret. */
export async function fingerprint(s: string): Promise<string> {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s.normalize('NFKC')));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
}
export const headOf = (letterhead: string) => `h:${squash(letterhead)}`;
