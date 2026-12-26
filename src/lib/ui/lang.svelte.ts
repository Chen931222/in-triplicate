import type { Lang } from '../samples';
export const say = $state<{ lang: Lang }>({ lang: 'en' });
export function setLang(l: Lang, remember = true) {
  say.lang = l;
  if (typeof document === 'undefined') return;
  document.documentElement.lang = l === 'zh' ? 'zh-Hant' : 'en';
  if (remember) try { localStorage.setItem('lang', l); } catch { /* private window */ }
}
export function startLang() {
  const q = new URLSearchParams(location.search).get('lang');
  let saved: string | null = null; try { saved = localStorage.getItem('lang'); } catch { /* private window */ }
  const l = q ?? saved ?? 'en'; // English for everyone until they press the switch
  setLang(l === 'zh' ? 'zh' : 'en', false);
}
