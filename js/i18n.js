// 表示言語（16 言語）。文言は js/lang/<言語>.js にあり、このファイルより先に読み込む。
// 選び方：URL の ?lang= → タイトル画面で選んだ言語（保存）→ 端末の言語 → 英語
const I18N = (() => {
  const dict = window.I18N_LANGS || {};
  // 端末の言語コード（BCP 47）→ このゲームの言語
  function match(tag) {
    if (!tag) return null;
    const t = String(tag).replace('_', '-').toLowerCase();
    for (const code of Object.keys(dict)) if (code.toLowerCase() === t) return code;
    const base = t.split('-')[0];
    if (base === 'zh') return 'zh-TW'; // 中国語は繁体字のみ対応
    if (base === 'in') return 'id'; // 古い Android のインドネシア語
    return dict[base] ? base : null;
  }

  // 言語ごとの Web フォント（端末にフォントがなくても文字が欠けないように）
  const FONTS = {
    ja: 'Noto+Serif+JP:wght@500;900', ko: 'Noto+Serif+KR:wght@500;900', 'zh-TW': 'Noto+Serif+TC:wght@500;900',
    th: 'Noto+Serif+Thai:wght@500;900', ar: 'Noto+Naskh+Arabic:wght@500;700', my: 'Noto+Serif+Myanmar:wght@500;900',
  };
  const LATIN = 'Noto+Serif:wght@500;900';
  function loadFont(l) {
    const fam = FONTS[l] || LATIN;
    const id = 'font-' + fam.split(':')[0];
    if (document.getElementById(id)) return;
    const link = document.createElement('link');
    link.id = id; link.rel = 'stylesheet';
    link.href = `https://fonts.googleapis.com/css2?family=${fam}&display=swap`;
    document.head.appendChild(link);
  }

  const STORE_KEY = 'yamato_lang';
  let saved = null;
  try { saved = localStorage.getItem(STORE_KEY); } catch (e) { /* 保存不可 */ }
  let param = null;
  try { param = new URLSearchParams(location.search).get('lang'); } catch (e) { /* 無視 */ }
  const device = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language]);
  let lang = match(param) || (dict[saved] ? saved : null) || device.map(match).find(Boolean) || 'en';
  const listeners = [];

  // t('hud.toCapsize', { n: 12 }) → '横転まで あと 12°'
  function t(key, vars) {
    let s = dict[lang][key];
    if (s === undefined) s = dict.en[key];
    if (s === undefined) return key;
    return vars ? s.replace(/\{(\w+)\}/g, (m, k) => (vars[k] !== undefined ? vars[k] : m)) : s;
  }

  // data-i18n（文字）/ data-i18n-html（タグを含む）/ data-i18n-href（リンク先）の付いた要素を書き換える
  function apply() {
    const root = document.documentElement;
    root.lang = lang;
    root.dir = dict[lang]._dir || 'ltr';
    loadFont(lang);
    document.title = t('doc.title');
    document.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll('[data-i18n-html]').forEach(el => { el.innerHTML = t(el.dataset.i18nHtml); });
    document.querySelectorAll('[data-i18n-href]').forEach(el => { el.href = t(el.dataset.i18nHref); });
    const sel = document.getElementById('langSelect');
    if (sel) {
      if (!sel.options.length) {
        for (const code of Object.keys(dict)) sel.add(new Option(dict[code]._name, code));
      }
      sel.value = lang;
    }
  }

  function setLang(l) {
    if (!dict[l] || l === lang) return;
    lang = l;
    try { localStorage.setItem(STORE_KEY, l); } catch (e) { /* 保存不可 */ }
    apply();
    listeners.forEach(f => f(l));
  }

  return {
    t, apply, setLang,
    get lang() { return lang; },
    get langs() { return Object.keys(dict); },
    onChange(f) { listeners.push(f); },
  };
})();
